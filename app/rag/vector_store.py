from __future__ import annotations

import hashlib

import httpx

from app.core.config import get_settings
from app.schemas.generate import DocumentChunk, EvidenceItem


def _point_id_from_chunk_id(chunk_id: str) -> int:
    digest = hashlib.sha1(chunk_id.encode("utf-8", errors="ignore")).hexdigest()
    # Keep it within 64-bit positive integer range.
    return int(digest[:15], 16)


def _short_snippet(text: str, max_len: int = 260) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= max_len:
        return normalized
    return normalized[: max_len - 3].rstrip() + "..."


class QdrantVectorStore:
    """HTTP-based minimal Qdrant client for upsert and vector search."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def is_enabled(self) -> bool:
        return bool(self.settings.vector_retrieval_enabled and self.settings.qdrant_url.strip())

    def ensure_collection(self, vector_size: int) -> None:
        if vector_size <= 0:
            raise ValueError("vector_size must be > 0.")
        if not self.is_enabled():
            raise RuntimeError("Qdrant store is not enabled.")

        collection_url = self._collection_url
        response = httpx.get(
            collection_url,
            headers=self._headers,
            timeout=self.settings.qdrant_timeout_seconds,
            trust_env=False,
        )
        if response.status_code == 200:
            return
        if response.status_code != 404:
            response.raise_for_status()

        payload = {
            "vectors": {
                "size": vector_size,
                "distance": self.settings.qdrant_distance,
            }
        }
        create_response = httpx.put(
            collection_url,
            headers=self._headers,
            json=payload,
            timeout=self.settings.qdrant_timeout_seconds,
            trust_env=False,
        )
        create_response.raise_for_status()

    def upsert_chunk_vectors(
        self,
        *,
        chunks: list[DocumentChunk],
        vectors: list[list[float]],
    ) -> int:
        if not chunks:
            return 0
        if len(chunks) != len(vectors):
            raise ValueError("chunks and vectors length mismatch.")
        if not vectors or not vectors[0]:
            return 0

        self.ensure_collection(vector_size=len(vectors[0]))
        points = []
        for chunk, vector in zip(chunks, vectors, strict=False):
            points.append(
                {
                    "id": _point_id_from_chunk_id(chunk.chunkId),
                    "vector": vector,
                    "payload": {
                        "chunkId": chunk.chunkId,
                        "paperId": chunk.paperId,
                        "title": chunk.title,
                        "url": chunk.url,
                        "doi": chunk.doi,
                        "year": chunk.year,
                        "source": chunk.source,
                        "text": chunk.text,
                        "order": chunk.order,
                    },
                }
            )

        upsert_url = f"{self._collection_url}/points?wait=true"
        response = httpx.put(
            upsert_url,
            headers=self._headers,
            json={"points": points},
            timeout=self.settings.qdrant_timeout_seconds,
            trust_env=False,
        )
        response.raise_for_status()
        return len(points)

    def search(
        self,
        *,
        query: str,
        query_vector: list[float],
        limit: int,
    ) -> list[EvidenceItem]:
        if not query_vector:
            return []
        if limit <= 0:
            return []

        payload = {
            "vector": query_vector,
            "limit": limit,
            "with_payload": True,
        }
        search_url = f"{self._collection_url}/points/search"
        response = httpx.post(
            search_url,
            headers=self._headers,
            json=payload,
            timeout=self.settings.qdrant_timeout_seconds,
            trust_env=False,
        )
        if response.status_code == 404:
            # Newer Qdrant versions prefer /points/query.
            query_url = f"{self._collection_url}/points/query"
            query_payload = {
                "query": query_vector,
                "limit": limit,
                "with_payload": True,
            }
            response = httpx.post(
                query_url,
                headers=self._headers,
                json=query_payload,
                timeout=self.settings.qdrant_timeout_seconds,
                trust_env=False,
            )
        response.raise_for_status()
        body = response.json()
        hits = body.get("result", [])
        if not isinstance(hits, list):
            return []

        evidence: list[EvidenceItem] = []
        for item in hits:
            if not isinstance(item, dict):
                continue
            payload_data = item.get("payload", {})
            if not isinstance(payload_data, dict):
                continue
            chunk_id = str(payload_data.get("chunkId", "")).strip()
            paper_id = str(payload_data.get("paperId", "")).strip()
            title = str(payload_data.get("title", "")).strip()
            url = str(payload_data.get("url", "")).strip()
            if not chunk_id or not paper_id or not title or not url:
                continue
            text = str(payload_data.get("text", "")).strip()
            score = float(item.get("score", 0.0))
            evidence.append(
                EvidenceItem(
                    chunkId=chunk_id,
                    paperId=paper_id,
                    title=title,
                    url=url,
                    doi=payload_data.get("doi"),
                    year=payload_data.get("year"),
                    source=str(payload_data.get("source", "qdrant")),
                    query=query,
                    score=round(score, 4),
                    snippet=_short_snippet(text),
                    retrievalMethod="vector",
                )
            )
        return evidence

    @property
    def _collection_url(self) -> str:
        return (
            f"{self.settings.qdrant_url.rstrip('/')}/collections/"
            f"{self.settings.qdrant_collection}"
        )

    @property
    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.settings.qdrant_api_key.strip():
            headers["api-key"] = self.settings.qdrant_api_key
        return headers
