"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_validate_references_with_valid_urls
  - test_validate_references_invalid_doi_and_url
"""


from app.schemas.generate import ReferenceItem
from app.services.reference_validator import validate_references


def test_validate_references_with_valid_urls() -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：refs <- [ReferenceItem(title='Paper A', url='https://example.org/paper-a', doi=None, year=2025, source='mock'), ReferenceItem(title='Paper B', url='http://example.org/paper-b', doi=None, year=2024, source='mock')]
      3. 变量赋值：result <- validate_references(refs)
      4. Assert 语句
      5. Assert 语句
      6. Assert 语句
    """


    refs = [
        ReferenceItem(
            title="Paper A",
            url="https://example.org/paper-a",
            doi=None,
            year=2025,
            source="mock",
        ),
        ReferenceItem(
            title="Paper B",
            url="http://example.org/paper-b",
            doi=None,
            year=2024,
            source="mock",
        ),
    ]

    result = validate_references(refs)
    assert result.totalReferences == 2
    assert result.validUrlCount == 2
    assert result.validDoiCount == 0
    assert result.invalidReferenceCount == 0


def test_validate_references_invalid_doi_and_url() -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：refs <- [ReferenceItem(title='Bad Ref', url='not-a-url', doi='bad-doi', year=2022, source='mock')]
      3. 变量赋值：result <- validate_references(refs)
      4. Assert 语句
      5. Assert 语句
      6. Assert 语句
    """


    refs = [
        ReferenceItem(
            title="Bad Ref",
            url="not-a-url",
            doi="bad-doi",
            year=2022,
            source="mock",
        )
    ]

    result = validate_references(refs)
    assert result.totalReferences == 1
    assert result.validUrlCount == 0
    assert result.validDoiCount == 0
    assert result.invalidReferenceCount == 1
    assert result.invalidReferences[0].title == "Bad Ref"

