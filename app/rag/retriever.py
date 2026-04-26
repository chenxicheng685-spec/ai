"""
模块说明：
- 职责：RAG 检索增强模块，负责分块、索引、召回、混合排序。
- 数据结构：
  - EvidenceRetriever，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - _short_snippet
  - EvidenceRetriever
"""


from collections import defaultdict

from app.core.config import get_settings
from app.rag.index_store import ChunkIndexStore
from app.schemas.generate import DocumentChunk, EvidenceItem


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
      1. 表达式执行：'Internal helper for "app/rag/retriever.py".'
      2. 变量赋值：normalized <- ' '.join(text.split())
      3. 条件判断：if len(normalized) <= max_len
      4. 结果返回：return normalized[:max_len - 3].rstrip() + '...'
    """


    normalized = " ".join(text.split())
    if len(normalized) <= max_len:
        return normalized
    return normalized[: max_len - 3].rstrip() + "..."


class EvidenceRetriever:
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
          1. 表达式执行：'Internal helper for "app/rag/retriever.py".'
          2. 变量赋值：self.settings <- get_settings()
        """


        self.settings = get_settings()

    def retrieve(
        self,
        *,
        query: str,
        chunks: list[DocumentChunk],
        queries: list[str] | None = None,
    ) -> list[EvidenceItem]:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - query: str，默认=无默认值，说明：单条查询语句。
          - chunks: list[DocumentChunk]，默认=无默认值，说明：文档分块结果集合。
          - queries: list[str] | None，默认=无默认值，说明：查询语句集合，用于批量检索。
        - 输出数据结构：list[EvidenceItem]
        - 执行步骤：
          1. 表达式执行：'Method "retrieve" of class "EvidenceRetriever".'
          2. 条件判断：if not chunks
          3. 变量赋值：index <- ChunkIndexStore(chunks)
          4. 变量赋值：active_queries <- self._build_active_queries(base_query=query, queries=queries)
          5. 变量赋值：per_query_top_k <- max(self.settings.rag_top_k * 3, 12)
          6. AnnAssign 语句
        """


        if not chunks:
            return []
        index = ChunkIndexStore(chunks)
        active_queries = self._build_active_queries(base_query=query, queries=queries)
        per_query_top_k = max(self.settings.rag_top_k * 3, 12)
        fused: dict[str, dict[str, object]] = {}

        for q in active_queries:
            scored = index.search(query=q, top_k=per_query_top_k)
            for rank, (chunk, score) in enumerate(scored, start=1):
                if score <= 0:
                    continue
                entry = fused.get(chunk.chunkId)
                if entry is None:
                    entry = {
                        "chunk": chunk,
                        "score_sum": 0.0,
                        "max_score": 0.0,
                        "rrf": 0.0,
                        "hits": 0,
                        "best_query": q,
                        "best_query_score": score,
                    }
                    fused[chunk.chunkId] = entry
                entry["score_sum"] = float(entry["score_sum"]) + score
                entry["max_score"] = max(float(entry["max_score"]), score)
                entry["rrf"] = float(entry["rrf"]) + (1.0 / (self.settings.rag_rrf_k + rank))
                entry["hits"] = int(entry["hits"]) + 1
                if score > float(entry["best_query_score"]):
                    entry["best_query_score"] = score
                    entry["best_query"] = q

        if not fused:
            return []

        max_sum = max(float(item["score_sum"]) for item in fused.values())
        max_peak = max(float(item["max_score"]) for item in fused.values())
        max_rrf = max(float(item["rrf"]) for item in fused.values())
        max_sum = max(max_sum, 1e-9)
        max_peak = max(max_peak, 1e-9)
        max_rrf = max(max_rrf, 1e-9)

        candidates: list[tuple[DocumentChunk, float, str]] = []
        for item in fused.values():
            chunk = item["chunk"]
            avg_score = float(item["score_sum"]) / max(1, int(item["hits"]))
            norm_peak = float(item["max_score"]) / max_peak
            norm_avg = avg_score / max_sum
            norm_rrf = float(item["rrf"]) / max_rrf
            fused_score = 0.55 * norm_peak + 0.3 * norm_avg + 0.15 * norm_rrf
            candidates.append((chunk, fused_score, str(item["best_query"])))

        candidates.sort(key=lambda row: row[1], reverse=True)
        per_paper_limit = max(1, self.settings.rag_per_paper_limit)
        counts_by_paper: dict[str, int] = defaultdict(int)
        evidence: list[EvidenceItem] = []
        method = "lexical_multi" if len(active_queries) > 1 else "lexical"

        for chunk, score, matched_query in candidates:
            if score < self.settings.rag_min_score:
                continue
            if counts_by_paper[chunk.paperId] >= per_paper_limit:
                continue
            counts_by_paper[chunk.paperId] += 1
            evidence.append(
                EvidenceItem(
                    chunkId=chunk.chunkId,
                    paperId=chunk.paperId,
                    title=chunk.title,
                    url=chunk.url,
                    doi=chunk.doi,
                    year=chunk.year,
                    source=chunk.source,
                    query=matched_query,
                    score=round(score, 4),
                    snippet=_short_snippet(chunk.text),
                    retrievalMethod=method,
                )
            )
            if len(evidence) >= self.settings.rag_top_k:
                break
        return evidence

    def _build_active_queries(self, *, base_query: str, queries: list[str] | None) -> list[str]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - base_query: str，默认=无默认值，说明：由调用方提供的业务参数。
          - queries: list[str] | None，默认=无默认值，说明：查询语句集合，用于批量检索。
        - 输出数据结构：list[str]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/retriever.py".'
          2. AnnAssign 语句
          3. AnnAssign 语句
          4. FunctionDef 语句
          5. 表达式执行：_push(base_query)
          6. 条件判断：if self.settings.rag_multi_query_enabled and queries
        """


        ordered: list[str] = []
        seen: set[str] = set()

        def _push(value: str) -> None:
            text = value.strip()
            if not text:
                return
            key = text.lower()
            if key in seen:
                return
            seen.add(key)
            ordered.append(text)

        _push(base_query)
        if self.settings.rag_multi_query_enabled and queries:
            for value in queries[: max(1, self.settings.rag_multi_query_max_queries)]:
                _push(value)
        return ordered
