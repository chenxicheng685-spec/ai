"""
模块说明：
- 职责：服务策略模块，承载校验、重排、质量门禁等业务规则。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _normalize_text
  - _build_key
  - rank_and_dedup
"""


import re

from app.schemas.generate import ReferenceCandidate


def _normalize_text(value: str) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - value: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/dedup.py".'
      2. 变量赋值：lowered <- value.lower().strip()
      3. 结果返回：return re.sub('[^a-z0-9\\u4e00-\\u9fff]+', '', lowered)
    """


    lowered = value.lower().strip()
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", lowered)


def _build_key(candidate: ReferenceCandidate) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - candidate: ReferenceCandidate，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/dedup.py".'
      2. 条件判断：if candidate.doi
      3. 条件判断：if candidate.url
      4. 结果返回：return f'title:{_normalize_text(candidate.title)}'
    """


    if candidate.doi:
        return f"doi:{candidate.doi.lower().strip()}"
    if candidate.url:
        return f"url:{candidate.url.lower().strip()}"
    return f"title:{_normalize_text(candidate.title)}"


def rank_and_dedup(candidates: list[ReferenceCandidate], limit: int) -> list[ReferenceCandidate]:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - candidates: list[ReferenceCandidate]，默认=无默认值，说明：候选文献集合，待过滤和排序。
      - limit: int，默认=无默认值，说明：数量上限控制参数。
    - 输出数据结构：list[ReferenceCandidate]
    - 执行步骤：
      1. 表达式执行：'Business function "rank_and_dedup".'
      2. AnnAssign 语句
      3. 循环处理：for candidate in candidates
      4. 变量赋值：ranked <- sorted(best_by_key.values(), key=lambda item: (item.score, item.year or 0, item.title.lower()), reverse=True)
      5. 结果返回：return ranked[:limit]
    """


    best_by_key: dict[str, ReferenceCandidate] = {}

    for candidate in candidates:
        key = _build_key(candidate)
        existing = best_by_key.get(key)
        if existing is None:
            best_by_key[key] = candidate
            continue
        if (candidate.score, candidate.year or 0) > (existing.score, existing.year or 0):
            best_by_key[key] = candidate

    ranked = sorted(
        best_by_key.values(),
        key=lambda item: (item.score, item.year or 0, item.title.lower()),
        reverse=True,
    )
    return ranked[:limit]

