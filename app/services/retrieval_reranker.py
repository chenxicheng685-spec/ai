"""
模块说明：
- 职责：服务策略模块，承载校验、重排、质量门禁等业务规则。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _source_reliability_score
  - _recency_score
  - rerank_candidates
"""


from __future__ import annotations

from datetime import datetime, timezone

from app.schemas.generate import ReferenceCandidate
from app.tools.search_utils import matches_domain_constraint, matches_topic_anchors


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
      1. 表达式执行：'Internal helper for "app/services/retrieval_reranker.py".'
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
      1. 表达式执行：'Internal helper for "app/services/retrieval_reranker.py".'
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


def rerank_candidates(
    *,
    topic: str,
    candidates: list[ReferenceCandidate],
    limit: int,
) -> list[ReferenceCandidate]:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
      - candidates: list[ReferenceCandidate]，默认=无默认值，说明：候选文献集合，待过滤和排序。
      - limit: int，默认=无默认值，说明：数量上限控制参数。
    - 输出数据结构：list[ReferenceCandidate]
    - 执行步骤：
      1. 表达式执行：'Business function "rerank_candidates".'
      2. 条件判断：if not candidates
      3. 变量赋值：max_raw_score <- max((item.score for item in candidates))
      4. 变量赋值：normalized_denominator <- max(max_raw_score, 1e-06)
      5. AnnAssign 语句
      6. 循环处理：for item in candidates
    """


    if not candidates:
        return []

    max_raw_score = max(item.score for item in candidates)
    normalized_denominator = max(max_raw_score, 1e-6)

    reranked: list[ReferenceCandidate] = []
    for item in candidates:
        base_score = max(0.0, item.score) / normalized_denominator
        topical = 1.0 if matches_topic_anchors(topic, item.title, item.abstract) else 0.0
        domain = 1.0 if matches_domain_constraint(topic, item.title, item.abstract) else 0.0
        source = _source_reliability_score(item.source)
        recency = _recency_score(item.year)

        final_score = (
            0.58 * base_score
            + 0.20 * topical
            + 0.12 * domain
            + 0.07 * source
            + 0.03 * recency
        )

        if topical > 0 and domain > 0:
            final_score += 0.03

        reranked.append(item.model_copy(update={"score": round(final_score, 4)}))

    reranked.sort(
        key=lambda entry: (entry.score, entry.year or 0, entry.title.lower()),
        reverse=True,
    )
    return reranked[: max(1, limit)]
