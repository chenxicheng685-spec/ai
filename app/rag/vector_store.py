"""
模块说明：
- 职责：RAG 检索增强模块，负责分块、索引、召回、混合排序。
- 数据结构：
  - QdrantVectorStore，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - _point_id_from_chunk_id
  - _short_snippet
  - QdrantVectorStore
"""


from __future__ import annotations

import hashlib

import httpx

from app.core.config import get_settings
from app.schemas.generate import DocumentChunk, EvidenceItem


def _point_id_from_chunk_id(chunk_id: str) -> int:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - chunk_id: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：int
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/rag/vector_store.py".'
      2. 变量赋值：digest <- hashlib.sha1(chunk_id.encode('utf-8', errors='ignore')).hexdigest()
      3. 结果返回：return int(digest[:15], 16)
    """


    digest = hashlib.sha1(chunk_id.encode("utf-8", errors="ignore")).hexdigest()
    # Keep it within 64-bit positive integer range.
    return int(digest[:15], 16)


def _short_snippet(text: str, max_len: int = 260) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
      - max_len: int，默认=260，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/rag/vector_store.py".'
      2. 变量赋值：normalized <- ' '.join(text.split())
      3. 条件判断：if len(normalized) <= max_len
      4. 结果返回：return normalized[:max_len - 3].rstrip() + '...'
    """


    normalized = " ".join(text.split())
    if len(normalized) <= max_len:
        return normalized
    return normalized[: max_len - 3].rstrip() + "..."


class QdrantVectorStore:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/vector_store.py".'
          2. 变量赋值：self.settings <- get_settings()
        """


        self.settings = get_settings()

    def is_enabled(self) -> bool:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：bool
        - 执行步骤：
          1. 表达式执行：'Method "is_enabled" of class "QdrantVectorStore".'
          2. 结果返回：return bool(self.settings.vector_retrieval_enabled and self.settings.qdrant_url.strip())
        """


        return bool(self.settings.vector_retrieval_enabled and self.settings.qdrant_url.strip())

    def ensure_collection(self, vector_size: int) -> None:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - vector_size: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Method "ensure_collection" of class "QdrantVectorStore".'
          2. 条件判断：if vector_size <= 0
          3. 条件判断：if not self.is_enabled()
          4. 变量赋值：collection_url <- self._collection_url
          5. 变量赋值：response <- httpx.get(collection_url, headers=self._headers, timeout=self.settings.qdrant_timeout_seconds, trust_env=False)
          6. 条件判断：if response.status_code == 200
        """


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
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - chunks: list[DocumentChunk]，默认=无默认值，说明：文档分块结果集合。
          - vectors: list[list[float]]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：int
        - 执行步骤：
          1. 表达式执行：'Method "upsert_chunk_vectors" of class "QdrantVectorStore".'
          2. 条件判断：if not chunks
          3. 条件判断：if len(chunks) != len(vectors)
          4. 条件判断：if not vectors or not vectors[0]
          5. 表达式执行：self.ensure_collection(vector_size=len(vectors[0]))
          6. 变量赋值：points <- []
        """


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
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - query: str，默认=无默认值，说明：单条查询语句。
          - query_vector: list[float]，默认=无默认值，说明：由调用方提供的业务参数。
          - limit: int，默认=无默认值，说明：数量上限控制参数。
        - 输出数据结构：list[EvidenceItem]
        - 执行步骤：
          1. 表达式执行：'Method "search" of class "QdrantVectorStore".'
          2. 条件判断：if not query_vector
          3. 条件判断：if limit <= 0
          4. 变量赋值：payload <- {'vector': query_vector, 'limit': limit, 'with_payload': True}
          5. 变量赋值：search_url <- f'{self._collection_url}/points/search'
          6. 变量赋值：response <- httpx.post(search_url, headers=self._headers, json=payload, timeout=self.settings.qdrant_timeout_seconds, trust_env=False)
        """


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
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/vector_store.py".'
          2. 结果返回：return f"{self.settings.qdrant_url.rstrip('/')}/collections/{self.settings.qdrant_collection}"
        """


        return (
            f"{self.settings.qdrant_url.rstrip('/')}/collections/"
            f"{self.settings.qdrant_collection}"
        )

    @property
    def _headers(self) -> dict[str, str]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：dict[str, str]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/vector_store.py".'
          2. 变量赋值：headers <- {'Content-Type': 'application/json'}
          3. 条件判断：if self.settings.qdrant_api_key.strip()
          4. 结果返回：return headers
        """


        headers = {"Content-Type": "application/json"}
        if self.settings.qdrant_api_key.strip():
            headers["api-key"] = self.settings.qdrant_api_key
        return headers
