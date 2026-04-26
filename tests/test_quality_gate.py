"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _clear_settings_cache
  - _summary
  - test_quality_gate_filters_unrelated_medical_evidence
  - test_quality_gate_fallback_keeps_minimum_counts
"""


import pytest

from app.core.config import get_settings
from app.schemas.generate import EvidenceItem, ReferenceCandidate, ReferenceSummary
from app.services.quality_gate import QualityGate


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> None:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_quality_gate.py".'
      2. 表达式执行：get_settings.cache_clear()
      3. 表达式执行：(yield)
      4. 表达式执行：get_settings.cache_clear()
    """


    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _summary(title: str, url: str) -> ReferenceSummary:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
      - url: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：ReferenceSummary
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_quality_gate.py".'
      2. 结果返回：return ReferenceSummary(title=title, method='method', contribution='contribution', conclusion='conclusion', limitation='limitation', citation=f'{title} (2024)', url=url, doi=None, year=2024, source='mock')
    """


    return ReferenceSummary(
        title=title,
        method="method",
        contribution="contribution",
        conclusion="conclusion",
        limitation="limitation",
        citation=f"{title} (2024)",
        url=url,
        doi=None,
        year=2024,
        source="mock",
    )


def test_quality_gate_filters_unrelated_medical_evidence(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('QUALITY_MIN_REFERENCES_KEEP', '1')
      3. 表达式执行：monkeypatch.setenv('QUALITY_MIN_EVIDENCE_KEEP', '1')
      4. 表达式执行：monkeypatch.setenv('QUALITY_MIN_EVIDENCE_SCORE', '0.1')
      5. 变量赋值：ranked <- [ReferenceCandidate(title='Large Language Models for Clinical Decision Support: A Review', url='https://example.org/medical-1', abstract='Clinical diagnosis and healthcare workflows.', score=3.1), ReferenceCandidate(title='A Survey of AIOps in the Era of Large Language Models', url='https://example.org/aiops-1', abstract='IT operations automation with LLM.', score=2.9)]
      6. 变量赋值：summaries <- [_summary(item.title, item.url) for item in ranked]
    """


    monkeypatch.setenv("QUALITY_MIN_REFERENCES_KEEP", "1")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_KEEP", "1")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_SCORE", "0.1")

    ranked = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            abstract="Clinical diagnosis and healthcare workflows.",
            score=3.1,
        ),
        ReferenceCandidate(
            title="A Survey of AIOps in the Era of Large Language Models",
            url="https://example.org/aiops-1",
            abstract="IT operations automation with LLM.",
            score=2.9,
        ),
    ]
    summaries = [_summary(item.title, item.url) for item in ranked]
    evidence = [
        EvidenceItem(
            chunkId="c-med",
            paperId="p-med",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            query="large language model medical diagnosis",
            score=0.81,
            snippet="Clinical diagnosis support in healthcare and hospital triage.",
        ),
        EvidenceItem(
            chunkId="c-aiops",
            paperId="p-aiops",
            title="A Survey of AIOps in the Era of Large Language Models",
            url="https://example.org/aiops-1",
            query="large language model medical diagnosis",
            score=0.9,
            snippet="AIOps automation for incident routing and observability.",
        ),
    ]

    result = QualityGate().apply(
        topic="large language model medical diagnosis",
        ranked=ranked,
        summaries=summaries,
        evidence=evidence,
    )

    ranked_titles = [item.title for item in result["ranked"]]
    evidence_titles = [item.title for item in result["evidence"]]
    assert "Large Language Models for Clinical Decision Support: A Review" in ranked_titles
    assert "A Survey of AIOps in the Era of Large Language Models" not in evidence_titles


def test_quality_gate_fallback_keeps_minimum_counts(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('QUALITY_MIN_REFERENCES_KEEP', '2')
      3. 表达式执行：monkeypatch.setenv('QUALITY_MIN_EVIDENCE_KEEP', '1')
      4. 表达式执行：monkeypatch.setenv('QUALITY_MIN_EVIDENCE_SCORE', '0.95')
      5. 变量赋值：ranked <- [ReferenceCandidate(title='Large Language Models for Clinical Decision Support: A Review', url='https://example.org/medical-1', abstract='Clinical diagnosis and healthcare workflows.', score=3.1), ReferenceCandidate(title='Clinical NLP with Foundation Models: Benchmarks and Trends', url='https://example.org/medical-2', abstract='Clinical NLP for diagnosis tasks.', score=2.7)]
      6. 变量赋值：summaries <- [_summary(item.title, item.url) for item in ranked]
    """


    monkeypatch.setenv("QUALITY_MIN_REFERENCES_KEEP", "2")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_KEEP", "1")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_SCORE", "0.95")

    ranked = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            abstract="Clinical diagnosis and healthcare workflows.",
            score=3.1,
        ),
        ReferenceCandidate(
            title="Clinical NLP with Foundation Models: Benchmarks and Trends",
            url="https://example.org/medical-2",
            abstract="Clinical NLP for diagnosis tasks.",
            score=2.7,
        ),
    ]
    summaries = [_summary(item.title, item.url) for item in ranked]
    evidence = [
        EvidenceItem(
            chunkId="c-low",
            paperId="p-low",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            query="large language model medical diagnosis",
            score=0.2,
            snippet="Clinical diagnosis support in healthcare and hospital triage.",
        )
    ]

    result = QualityGate().apply(
        topic="large language model medical diagnosis",
        ranked=ranked,
        summaries=summaries,
        evidence=evidence,
    )
    stats = result["stats"]

    assert len(result["ranked"]) >= 2
    assert len(result["summaries"]) >= 1
    assert len(result["evidence"]) >= 1
    assert stats["fallbackUsed"] is True
