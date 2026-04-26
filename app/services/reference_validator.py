"""
模块说明：
- 职责：服务策略模块，承载校验、重排、质量门禁等业务规则。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _is_valid_url
  - _is_valid_doi
  - validate_references
"""


import re
from urllib.parse import urlparse

from app.schemas.generate import InvalidReference, ReferenceItem, ReferenceValidation

DOI_PATTERN = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Z0-9]+$", re.IGNORECASE)


def _is_valid_url(url: str) -> bool:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - url: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：bool
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/reference_validator.py".'
      2. 异常处理：try/except 分支控制
      3. 结果返回：return parsed.scheme in {'http', 'https'} and bool(parsed.netloc)
    """


    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _is_valid_doi(doi: str | None) -> bool:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - doi: str | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：bool
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/reference_validator.py".'
      2. 条件判断：if not doi
      3. 结果返回：return DOI_PATTERN.match(doi.strip()) is not None
    """


    if not doi:
        return False
    return DOI_PATTERN.match(doi.strip()) is not None


def validate_references(references: list[ReferenceItem]) -> ReferenceValidation:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - references: list[ReferenceItem]，默认=无默认值，说明：参考文献条目集合。
    - 输出数据结构：ReferenceValidation
    - 执行步骤：
      1. 表达式执行：'Business function "validate_references".'
      2. AnnAssign 语句
      3. 变量赋值：valid_doi_count <- 0
      4. 变量赋值：valid_url_count <- 0
      5. 循环处理：for (idx, reference) in enumerate(references, start=1)
      6. 结果返回：return ReferenceValidation(totalReferences=len(references), validDoiCount=valid_doi_count, validUrlCount=valid_url_count, invalidReferenceCount=len(invalid_refs), invalidReferences=invalid_refs)
    """


    invalid_refs: list[InvalidReference] = []
    valid_doi_count = 0
    valid_url_count = 0

    for idx, reference in enumerate(references, start=1):
        has_valid_doi = _is_valid_doi(reference.doi)
        has_valid_url = _is_valid_url(reference.url)

        if has_valid_doi:
            valid_doi_count += 1
        if has_valid_url:
            valid_url_count += 1

        if not has_valid_doi and not has_valid_url:
            invalid_refs.append(
                InvalidReference(
                    index=idx,
                    title=reference.title,
                    reason="Neither DOI nor URL is valid.",
                )
            )

    return ReferenceValidation(
        totalReferences=len(references),
        validDoiCount=valid_doi_count,
        validUrlCount=valid_url_count,
        invalidReferenceCount=len(invalid_refs),
        invalidReferences=invalid_refs,
    )

