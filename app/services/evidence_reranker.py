"""
模块说明：
- 职责：服务策略模块，承载校验、重排、质量门禁等业务规则。
- 数据结构：
  - EvidenceReranker，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - _tokenize
  - _source_reliability_score
  - _recency_score
  - _overlap_score
  - EvidenceReranker
"""


from __future__ import annotations

import re
from datetime import datetime, timezone

from app.core.config import get_settings
from app.schemas.generate import EvidenceItem
from app.tools.search_utils import expand_query


def _tokenize(text: str) -> set[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：set[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/evidence_reranker.py".'
      2. 变量赋值：tokens <- re.findall('[a-zA-Z][a-zA-Z0-9\\-]{2,}|[\\u4e00-\\u9fff]{2,}', text.lower())
      3. 结果返回：return set(tokens)
    """


    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9\-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())
    return set(tokens)


def _source_reliability_score(source: str) -> float:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - source: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：float
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/evidence_reranker.py".'
      2. 变量赋值：normalized <- source.strip().lower()
      3. 条件判断：if not normalized
      4. 条件判断：if normalized in {'arxiv', 'pubmed', 'crossref', 'openalex'}
      5. 条件判断：if normalized in {'semantic_scholar'}
      6. 条件判断：if normalized == 'mock'
    """


    normalized = source.strip().lower()
    if not normalized:
        return 0.5
    if normalized in {"arxiv", "pubmed", "crossref", "openalex"}:
        return 1.0
    if normalized in {"semantic_scholar"}:
        return 0.9
    if normalized == "mock":
        return 0.2
    return 0.6


def _recency_score(year: int | None) -> float:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - year: int | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：float
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/evidence_reranker.py".'
      2. 条件判断：if year is None
      3. 变量赋值：current_year <- datetime.now(timezone.utc).year
      4. 变量赋值：age <- current_year - year
      5. 条件判断：if age <= 1
      6. 条件判断：if age <= 3
    """


    if year is None:
        return 0.0
    current_year = datetime.now(timezone.utc).year
    age = current_year - year
    if age <= 1:
        return 1.0
    if age <= 3:
        return 0.75
    if age <= 5:
        return 0.5
    if age <= 8:
        return 0.25
    return 0.1


def _overlap_score(query_tokens: set[str], text_tokens: set[str]) -> float:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - query_tokens: set[str]，默认=无默认值，说明：由调用方提供的业务参数。
      - text_tokens: set[str]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：float
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/evidence_reranker.py".'
      2. 条件判断：if not query_tokens or not text_tokens
      3. 变量赋值：overlap <- len(query_tokens & text_tokens)
      4. 结果返回：return overlap / max(1, len(query_tokens))
    """


    if not query_tokens or not text_tokens:
        return 0.0
    overlap = len(query_tokens & text_tokens)
    return overlap / max(1, len(query_tokens))


class EvidenceReranker:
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
          1. 表达式执行：'Internal helper for "app/services/evidence_reranker.py".'
          2. 变量赋值：self.settings <- get_settings()
        """


        self.settings = get_settings()

    def rerank(
        self,
        *,
        topic: str,
        query: str,
        evidence: list[EvidenceItem],
    ) -> list[EvidenceItem]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - query: str，默认=无默认值，说明：单条查询语句。
          - evidence: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[EvidenceItem]
        - 执行步骤：
          1. 表达式执行：'Method "rerank" of class "EvidenceReranker".'
          2. 条件判断：if not evidence
          3. 条件判断：if not self.settings.evidence_rerank_enabled
          4. 变量赋值：max_raw_score <- max((item.score for item in evidence))
          5. 变量赋值：denominator <- max(max_raw_score, 1e-06)
          6. 变量赋值：query_tokens <- _tokenize(expand_query(query))
        """


        if not evidence:
            return []
        if not self.settings.evidence_rerank_enabled:
            return evidence[: max(1, self.settings.rag_top_k)]

        max_raw_score = max(item.score for item in evidence)
        denominator = max(max_raw_score, 1e-6)

        query_tokens = _tokenize(expand_query(query))
        topic_tokens = _tokenize(expand_query(topic))

        reranked: list[EvidenceItem] = []
        for item in evidence:
            base = max(0.0, item.score) / denominator
            blob_tokens = _tokenize(f"{item.title} {item.snippet}")
            query_overlap = _overlap_score(query_tokens, blob_tokens)
            topic_overlap = _overlap_score(topic_tokens, blob_tokens)
            source_score = _source_reliability_score(item.source)
            recency = _recency_score(item.year)

            final_score = (
                0.52 * base
                + 0.22 * query_overlap
                + 0.16 * topic_overlap
                + 0.07 * source_score
                + 0.03 * recency
            )
            if query_overlap > 0 and topic_overlap > 0:
                final_score += 0.03

            reranked.append(
                item.model_copy(
                    update={
                        "score": round(final_score, 4),
                        "retrievalMethod": "hybrid-rerank",
                    }
                )
            )

        reranked.sort(key=lambda item: item.score, reverse=True)

        per_paper_limit = max(1, self.settings.rag_per_paper_limit)
        top_k = max(1, self.settings.rag_top_k)
        counts: dict[str, int] = {}
        selected: list[EvidenceItem] = []
        for item in reranked:
            current = counts.get(item.paperId, 0)
            if current >= per_paper_limit:
                continue
            counts[item.paperId] = current + 1
            selected.append(item)
            if len(selected) >= top_k:
                break
        return selected
