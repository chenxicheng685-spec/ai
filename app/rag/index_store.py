"""
模块说明：
- 职责：RAG 检索增强模块，负责分块、索引、召回、混合排序。
- 数据结构：
  - ChunkIndexStore，以方法行为为主。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _tokenize
  - _cosine_similarity
  - ChunkIndexStore
"""


import math
from collections import Counter

from app.schemas.generate import DocumentChunk
from app.tools.search_utils import expand_query


def _tokenize(text: str) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/rag/index_store.py".'
      2. 变量赋值：lowered <- text.lower()
      3. AnnAssign 语句
      4. 变量赋值：current <- []
      5. 循环处理：for char in lowered
      6. 条件判断：if current
    """


    lowered = text.lower()
    tokens: list[str] = []
    current = []
    for char in lowered:
        if char.isalnum() or "\u4e00" <= char <= "\u9fff":
            current.append(char)
        else:
            if current:
                token = "".join(current)
                if len(token) >= 2:
                    tokens.append(token)
                current = []
    if current:
        token = "".join(current)
        if len(token) >= 2:
            tokens.append(token)
    return tokens


def _cosine_similarity(lhs: Counter[str], rhs: Counter[str]) -> float:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - lhs: Counter[str]，默认=无默认值，说明：由调用方提供的业务参数。
      - rhs: Counter[str]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：float
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/rag/index_store.py".'
      2. 条件判断：if not lhs or not rhs
      3. 变量赋值：dot <- sum((lhs[token] * rhs[token] for token in lhs.keys() & rhs.keys()))
      4. 条件判断：if dot == 0
      5. 变量赋值：lhs_norm <- math.sqrt(sum((value * value for value in lhs.values())))
      6. 变量赋值：rhs_norm <- math.sqrt(sum((value * value for value in rhs.values())))
    """


    if not lhs or not rhs:
        return 0.0
    dot = sum(lhs[token] * rhs[token] for token in lhs.keys() & rhs.keys())
    if dot == 0:
        return 0.0
    lhs_norm = math.sqrt(sum(value * value for value in lhs.values()))
    rhs_norm = math.sqrt(sum(value * value for value in rhs.values()))
    if lhs_norm == 0 or rhs_norm == 0:
        return 0.0
    return dot / (lhs_norm * rhs_norm)


class ChunkIndexStore:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self, chunks: list[DocumentChunk]) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - chunks: list[DocumentChunk]，默认=无默认值，说明：文档分块结果集合。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/index_store.py".'
          2. 变量赋值：self.chunks <- chunks
          3. 变量赋值：self.chunk_vectors <- [Counter(_tokenize(chunk.text)) for chunk in chunks]
        """


        self.chunks = chunks
        self.chunk_vectors = [Counter(_tokenize(chunk.text)) for chunk in chunks]

    def search(self, query: str, top_k: int) -> list[tuple[DocumentChunk, float]]:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - query: str，默认=无默认值，说明：单条查询语句。
          - top_k: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[tuple[DocumentChunk, float]]
        - 执行步骤：
          1. 表达式执行：'Method "search" of class "ChunkIndexStore".'
          2. 变量赋值：expanded_query <- expand_query(query)
          3. 变量赋值：query_vector <- Counter(_tokenize(f'{query} {expanded_query}'))
          4. AnnAssign 语句
          5. 循环处理：for (chunk, vector) in zip(self.chunks, self.chunk_vectors, strict=False)
          6. 表达式执行：scored.sort(key=lambda item: item[1], reverse=True)
        """


        expanded_query = expand_query(query)
        query_vector = Counter(_tokenize(f"{query} {expanded_query}"))
        scored: list[tuple[DocumentChunk, float]] = []
        for chunk, vector in zip(self.chunks, self.chunk_vectors, strict=False):
            score = _cosine_similarity(query_vector, vector)
            if score <= 0:
                continue
            # Small title bonus when query tokens overlap paper title.
            title_vector = Counter(_tokenize(chunk.title))
            score += _cosine_similarity(query_vector, title_vector) * 0.15
            scored.append((chunk, score))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[: max(1, top_k)]
