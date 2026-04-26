"""
模块说明：
- 职责：RAG 检索增强模块，负责分块、索引、召回、混合排序。
- 数据结构：
  - HybridRanker，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - _normalize_scores
  - HybridRanker
"""


from __future__ import annotations

from collections import defaultdict

from app.core.config import get_settings
from app.schemas.generate import EvidenceItem


def _normalize_scores(items: list[EvidenceItem]) -> dict[str, float]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - items: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：dict[str, float]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/rag/hybrid_ranker.py".'
      2. 条件判断：if not items
      3. 变量赋值：max_score <- max((item.score for item in items))
      4. 条件判断：if max_score <= 0
      5. 结果返回：return {item.chunkId: item.score / max_score for item in items}
    """


    if not items:
        return {}
    max_score = max(item.score for item in items)
    if max_score <= 0:
        return {item.chunkId: 0.0 for item in items}
    return {item.chunkId: item.score / max_score for item in items}


class HybridRanker:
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
          1. 表达式执行：'Internal helper for "app/rag/hybrid_ranker.py".'
          2. 变量赋值：self.settings <- get_settings()
        """


        self.settings = get_settings()

    def merge(
        self,
        *,
        lexical: list[EvidenceItem],
        vector: list[EvidenceItem],
    ) -> list[EvidenceItem]:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - lexical: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
          - vector: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[EvidenceItem]
        - 执行步骤：
          1. 表达式执行：'Method "merge" of class "HybridRanker".'
          2. 变量赋值：mode <- self.settings.retrieval_mode.strip().lower()
          3. 条件判断：if mode == 'lexical'
          4. 条件判断：if mode == 'vector'
          5. 变量赋值：alpha <- min(1.0, max(0.0, self.settings.hybrid_alpha))
          6. 变量赋值：lexical_norm <- _normalize_scores(lexical)
        """


        mode = self.settings.retrieval_mode.strip().lower()
        if mode == "lexical":
            return self._limit_per_paper(lexical, top_k=self.settings.rag_top_k)
        if mode == "vector":
            if not vector and lexical:
                return self._limit_per_paper(lexical, top_k=self.settings.rag_top_k)
            return self._limit_per_paper(vector, top_k=self.settings.rag_top_k)

        alpha = min(1.0, max(0.0, self.settings.hybrid_alpha))
        lexical_norm = _normalize_scores(lexical)
        vector_norm = _normalize_scores(vector)
        by_chunk: dict[str, EvidenceItem] = {}
        blended_scores: dict[str, float] = {}

        for item in lexical:
            by_chunk[item.chunkId] = item
            blended_scores[item.chunkId] = (1 - alpha) * lexical_norm.get(item.chunkId, 0.0)

        for item in vector:
            if item.chunkId not in by_chunk:
                by_chunk[item.chunkId] = item
                blended_scores[item.chunkId] = 0.0
            blended_scores[item.chunkId] += alpha * vector_norm.get(item.chunkId, 0.0)

        merged = []
        for chunk_id, item in by_chunk.items():
            merged.append(
                item.model_copy(
                    update={
                        "score": round(blended_scores.get(chunk_id, 0.0), 4),
                        "retrievalMethod": "hybrid",
                    }
                )
            )
        merged.sort(key=lambda item: item.score, reverse=True)
        return self._limit_per_paper(merged, top_k=self.settings.rag_top_k)

    def _limit_per_paper(self, items: list[EvidenceItem], top_k: int) -> list[EvidenceItem]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - items: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
          - top_k: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[EvidenceItem]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/hybrid_ranker.py".'
          2. 变量赋值：per_paper_limit <- max(1, self.settings.rag_per_paper_limit)
          3. AnnAssign 语句
          4. AnnAssign 语句
          5. 循环处理：for item in items
          6. 结果返回：return selected
        """


        per_paper_limit = max(1, self.settings.rag_per_paper_limit)
        counts: dict[str, int] = defaultdict(int)
        selected: list[EvidenceItem] = []
        for item in items:
            if counts[item.paperId] >= per_paper_limit:
                continue
            counts[item.paperId] += 1
            selected.append(item)
            if len(selected) >= max(1, top_k):
                break
        return selected
