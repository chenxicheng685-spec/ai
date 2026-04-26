"""
模块说明：
- 职责：RAG 检索增强模块，负责分块、索引、召回、混合排序。
- 数据结构：
  - EmbeddingClient，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - EmbeddingClient
"""


from __future__ import annotations

import time

import httpx

from app.core.config import get_settings


class EmbeddingClient:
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
          1. 表达式执行：'Internal helper for "app/rag/embedding_client.py".'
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
          1. 表达式执行：'Method "is_enabled" of class "EmbeddingClient".'
          2. 结果返回：return bool(self.settings.vector_retrieval_enabled and self.settings.qwen_api_key.strip() and self.settings.embedding_model.strip())
        """


        return bool(
            self.settings.vector_retrieval_enabled
            and self.settings.qwen_api_key.strip()
            and self.settings.embedding_model.strip()
        )

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - texts: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[list[float]]
        - 执行步骤：
          1. 表达式执行：'Method "embed_texts" of class "EmbeddingClient".'
          2. 条件判断：if not texts
          3. 条件判断：if not self.is_enabled()
          4. AnnAssign 语句
          5. 变量赋值：batch_size <- max(1, min(self.settings.embedding_batch_size, 10))
          6. 变量赋值：url <- f"{self.settings.qwen_base_url.rstrip('/')}/embeddings"
        """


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
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - query: str，默认=无默认值，说明：单条查询语句。
        - 输出数据结构：list[float]
        - 执行步骤：
          1. 表达式执行：'Method "embed_query" of class "EmbeddingClient".'
          2. 变量赋值：vectors <- self.embed_texts([query])
          3. 条件判断：if not vectors or not vectors[0]
          4. 结果返回：return vectors[0]
        """


        vectors = self.embed_texts([query])
        if not vectors or not vectors[0]:
            raise RuntimeError("Empty embedding vector returned for query.")
        return vectors[0]

    @staticmethod
    def _normalize_text(text: str) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - text: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/embedding_client.py".'
          2. 变量赋值：normalized <- ' '.join(str(text).split()).strip()
          3. 结果返回：return normalized if normalized else ' '
        """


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
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - url: str，默认=无默认值，说明：由调用方提供的业务参数。
          - headers: dict[str, str]，默认=无默认值，说明：由调用方提供的业务参数。
          - payload: dict，默认=无默认值，说明：请求体或业务载荷对象，通常来自 API 层输入。
          - expected: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[list[float]]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/embedding_client.py".'
          2. 变量赋值：attempts <- 3
          3. AnnAssign 语句
          4. 循环处理：for attempt in range(1, attempts + 1)
          5. 条件判断：if last_error is None
          6. Raise 语句
        """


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
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - body: dict，默认=无默认值，说明：由调用方提供的业务参数。
          - expected: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[list[float]]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/embedding_client.py".'
          2. 变量赋值：data <- body.get('data', [])
          3. 条件判断：if not isinstance(data, list) or not data
          4. AnnAssign 语句
          5. AnnAssign 语句
          6. 循环处理：for item in data
        """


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
