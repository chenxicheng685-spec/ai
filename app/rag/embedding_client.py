from __future__ import annotations

import time

import httpx

from app.core.config import get_settings


class EmbeddingClient:
    """DashScope/OpenAI-compatible embedding client."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def is_enabled(self) -> bool:
        return bool(
            self.settings.vector_retrieval_enabled
            and self.settings.qwen_api_key.strip()
            and self.settings.embedding_model.strip()
        )

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if not self.is_enabled():
            raise RuntimeError("Embedding client is not enabled. Check API key and config.")

        results: list[list[float]] = []
        # DashScope text-embedding-v4 supports up to 10 input lines per request.
        batch_size = max(1, min(self.settings.embedding_batch_size, 10))
        url = f"{self.settings.qwen_base_url.rstrip('/')}/embeddings"
        headers = {"Authorization": f"Bearer {self.settings.qwen_api_key}"}

        for start in range(0, len(texts), batch_size):
            batch = [self._normalize_text(item) for item in texts[start : start + batch_size]]
            payload = {
                "model": self.settings.embedding_model,
                "input": batch,
            }
            vectors = self._embed_batch(
                url=url,
                headers=headers,
                payload=payload,
                expected=len(batch),
            )
            results.extend(vectors)

        if len(results) != len(texts):
            raise RuntimeError(
                f"Embedding size mismatch: expected {len(texts)}, got {len(results)}."
            )
        return results

    def embed_query(self, query: str) -> list[float]:
        vectors = self.embed_texts([query])
        if not vectors or not vectors[0]:
            raise RuntimeError("Empty embedding vector returned for query.")
        return vectors[0]

    @staticmethod
    def _normalize_text(text: str) -> str:
        normalized = " ".join(str(text).split()).strip()
        return normalized if normalized else " "

    def _embed_batch(
        self,
        *,
        url: str,
        headers: dict[str, str],
        payload: dict,
        expected: int,
    ) -> list[list[float]]:
        attempts = 3
        last_error: Exception | None = None
        for attempt in range(1, attempts + 1):
            try:
                response = httpx.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=self.settings.request_timeout_seconds,
                    trust_env=False,
                )
                response.raise_for_status()
                body = response.json()
                return self._parse_embeddings(body=body, expected=expected)
            except Exception as exc:  # pragma: no cover - network dependent
                last_error = exc
                if attempt < attempts:
                    time.sleep(0.5 * attempt)
                    continue
                break
        if last_error is None:  # pragma: no cover - defensive
            raise RuntimeError("Unknown embedding request error.")
        raise last_error

    @staticmethod
    def _parse_embeddings(body: dict, expected: int) -> list[list[float]]:
        data = body.get("data", [])
        if not isinstance(data, list) or not data:
            raise RuntimeError("Embedding API returned empty data.")

        indexed_vectors: dict[int, list[float]] = {}
        fallback_vectors: list[list[float]] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            embedding = item.get("embedding")
            if not isinstance(embedding, list) or not embedding:
                continue
            try:
                vector = [float(value) for value in embedding]
            except Exception as exc:  # pragma: no cover - defensive
                raise RuntimeError(f"Invalid embedding vector values: {exc}") from exc
            index = item.get("index")
            if isinstance(index, int):
                indexed_vectors[index] = vector
            else:
                fallback_vectors.append(vector)

        if indexed_vectors:
            vectors: list[list[float]] = []
            for idx in range(expected):
                if idx in indexed_vectors:
                    vectors.append(indexed_vectors[idx])
                elif fallback_vectors:
                    vectors.append(fallback_vectors.pop(0))
                else:
                    raise RuntimeError(f"Missing embedding for index {idx}.")
            return vectors

        if len(fallback_vectors) != expected:
            raise RuntimeError(
                f"Unexpected embedding count: expected {expected}, got {len(fallback_vectors)}."
            )
        return fallback_vectors
