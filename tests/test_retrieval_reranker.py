"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _candidate
  - test_rerank_candidates_boosts_topic_and_domain_match
  - test_rerank_candidates_prefers_real_source_over_mock_when_otherwise_equal
  - test_rerank_candidates_respects_limit_and_desc_order
"""


from app.schemas.generate import ReferenceCandidate
from app.services.retrieval_reranker import rerank_candidates


def _candidate(
    *,
    title: str,
    abstract: str,
    source: str,
    score: float,
    year: int | None,
) -> ReferenceCandidate:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
      - abstract: str，默认=无默认值，说明：由调用方提供的业务参数。
      - source: str，默认=无默认值，说明：由调用方提供的业务参数。
      - score: float，默认=无默认值，说明：由调用方提供的业务参数。
      - year: int | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：ReferenceCandidate
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_retrieval_reranker.py".'
      2. 变量赋值：slug <- title.lower().replace(' ', '-')
      3. 结果返回：return ReferenceCandidate(title=title, url=f'https://example.org/paper/{slug}', source=source, abstract=abstract, score=score, year=year, matchedQuery='q')
    """


    slug = title.lower().replace(" ", "-")
    return ReferenceCandidate(
        title=title,
        url=f"https://example.org/paper/{slug}",
        source=source,
        abstract=abstract,
        score=score,
        year=year,
        matchedQuery="q",
    )


def test_rerank_candidates_boosts_topic_and_domain_match() -> None:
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
      2. 变量赋值：topic <- '大语言模型在医疗诊断中的应用'
      3. 变量赋值：related <- _candidate(title='Large Language Models for Clinical Decision Support', abstract='medical diagnosis and clinical workflows', source='arxiv', score=3.2, year=2024)
      4. 变量赋值：unrelated <- _candidate(title='Carbon Neutral Policy Impact on New Energy Industry', abstract='investment and policy in new energy', source='arxiv', score=3.8, year=2024)
      5. 变量赋值：ranked <- rerank_candidates(topic=topic, candidates=[unrelated, related], limit=2)
      6. Assert 语句
    """


    topic = "大语言模型在医疗诊断中的应用"
    related = _candidate(
        title="Large Language Models for Clinical Decision Support",
        abstract="medical diagnosis and clinical workflows",
        source="arxiv",
        score=3.2,
        year=2024,
    )
    unrelated = _candidate(
        title="Carbon Neutral Policy Impact on New Energy Industry",
        abstract="investment and policy in new energy",
        source="arxiv",
        score=3.8,
        year=2024,
    )

    ranked = rerank_candidates(topic=topic, candidates=[unrelated, related], limit=2)

    assert ranked[0].title == related.title
    assert ranked[0].score > ranked[1].score


def test_rerank_candidates_prefers_real_source_over_mock_when_otherwise_equal() -> None:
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
      2. 变量赋值：topic <- 'medical llm diagnosis'
      3. 变量赋值：arxiv_item <- _candidate(title='Medical LLM Diagnosis Study', abstract='medical diagnosis study', source='arxiv', score=2.5, year=2024)
      4. 变量赋值：mock_item <- _candidate(title='Medical LLM Diagnosis Study', abstract='medical diagnosis study', source='mock', score=2.5, year=2024)
      5. 变量赋值：ranked <- rerank_candidates(topic=topic, candidates=[mock_item, arxiv_item], limit=2)
      6. Assert 语句
    """


    topic = "medical llm diagnosis"
    arxiv_item = _candidate(
        title="Medical LLM Diagnosis Study",
        abstract="medical diagnosis study",
        source="arxiv",
        score=2.5,
        year=2024,
    )
    mock_item = _candidate(
        title="Medical LLM Diagnosis Study",
        abstract="medical diagnosis study",
        source="mock",
        score=2.5,
        year=2024,
    )

    ranked = rerank_candidates(topic=topic, candidates=[mock_item, arxiv_item], limit=2)

    assert ranked[0].source == "arxiv"
    assert ranked[0].score >= ranked[1].score


def test_rerank_candidates_respects_limit_and_desc_order() -> None:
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
      2. 变量赋值：topic <- 'medical llm diagnosis'
      3. 变量赋值：candidates <- [_candidate(title=f'Paper {idx}', abstract='medical diagnosis', source='arxiv', score=float(10 - idx), year=2025 - idx) for idx in range(6)]
      4. 变量赋值：ranked <- rerank_candidates(topic=topic, candidates=candidates, limit=3)
      5. Assert 语句
      6. Assert 语句
    """


    topic = "medical llm diagnosis"
    candidates = [
        _candidate(
            title=f"Paper {idx}",
            abstract="medical diagnosis",
            source="arxiv",
            score=float(10 - idx),
            year=2025 - idx,
        )
        for idx in range(6)
    ]

    ranked = rerank_candidates(topic=topic, candidates=candidates, limit=3)

    assert len(ranked) == 3
    assert ranked[0].score >= ranked[1].score >= ranked[2].score
