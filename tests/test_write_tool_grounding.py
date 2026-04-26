"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _clear_settings_cache
  - test_write_tool_binds_claims_to_evidence
  - test_write_tool_strict_binding_drops_unmatched_summary_claims
  - test_write_tool_exact_paper_match_ignores_low_score_threshold
"""


import pytest

from app.core.config import get_settings
from app.schemas.generate import EvidenceItem, ReferenceSummary
from app.tools.write_tool import WriteTool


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
      1. 表达式执行：'Internal helper for "tests/test_write_tool_grounding.py".'
      2. 表达式执行：get_settings.cache_clear()
      3. 表达式执行：(yield)
      4. 表达式执行：get_settings.cache_clear()
    """


    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_write_tool_binds_claims_to_evidence() -> None:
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
      2. 变量赋值：summaries <- [ReferenceSummary(title='Large Language Models for Clinical Decision Support: A Review', method='This survey reviews clinical decision support workflows.', contribution='This work contributes evidence for medical diagnosis support.', conclusion='Useful in clinical settings.', limitation='Abstract-level summary only.', citation='Large Language Models for Clinical Decision Support: A Review (2024)', url='https://example.org/paper/clinical-llm-review', doi=None, year=2024, source='mock')]
      3. 变量赋值：evidence <- [EvidenceItem(chunkId='chunk-001', paperId='paper-001', title='Large Language Models for Clinical Decision Support: A Review', url='https://example.org/paper/clinical-llm-review', doi=None, year=2024, source='mock', query='大语言模型在医疗诊断中的应用', score=0.88, snippet='This survey reviews large language model applications in clinical decision support.')]
      4. 变量赋值：payload <- WriteTool().write(topic='大语言模型在医疗诊断中的应用', language='zh', summaries=summaries, evidence=evidence)
      5. 变量赋值：report <- str(payload['report'])
      6. 变量赋值：claim_map <- payload['claimEvidenceMap']
    """


    summaries = [
        ReferenceSummary(
            title="Large Language Models for Clinical Decision Support: A Review",
            method="This survey reviews clinical decision support workflows.",
            contribution="This work contributes evidence for medical diagnosis support.",
            conclusion="Useful in clinical settings.",
            limitation="Abstract-level summary only.",
            citation="Large Language Models for Clinical Decision Support: A Review (2024)",
            url="https://example.org/paper/clinical-llm-review",
            doi=None,
            year=2024,
            source="mock",
        )
    ]
    evidence = [
        EvidenceItem(
            chunkId="chunk-001",
            paperId="paper-001",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/paper/clinical-llm-review",
            doi=None,
            year=2024,
            source="mock",
            query="大语言模型在医疗诊断中的应用",
            score=0.88,
            snippet="This survey reviews large language model applications in clinical decision support.",
        )
    ]

    payload = WriteTool().write(
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        summaries=summaries,
        evidence=evidence,
    )
    report = str(payload["report"])
    claim_map = payload["claimEvidenceMap"]

    assert "[E1]" in report
    assert isinstance(claim_map, list)
    assert len(claim_map) >= 1
    assert claim_map[0]["evidenceIds"] == ["chunk-001"]
    assert claim_map[0]["lineNumber"] >= 1
    assert claim_map[0]["spanStart"] is not None
    assert claim_map[0]["spanEnd"] is not None
    assert report[claim_map[0]["spanStart"] : claim_map[0]["spanEnd"]] == claim_map[0]["claimText"]
    assert payload["claimsTotal"] == payload["groundedClaims"]


def test_write_tool_strict_binding_drops_unmatched_summary_claims() -> None:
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
      2. 变量赋值：summaries <- [ReferenceSummary(title='Large Language Models for Clinical Decision Support: A Review', method='Clinical decision support workflows.', contribution='Evidence for medical diagnosis support.', conclusion='Useful in clinical settings.', limitation='Abstract-level summary only.', citation='Large Language Models for Clinical Decision Support: A Review (2024)', url='https://example.org/paper/clinical-llm-review', doi=None, year=2024, source='mock'), ReferenceSummary(title='Reinforcement Learning Meets Large Language Models', method='RL alignment for generic agent tasks.', contribution='Improves alignment in broad tasks.', conclusion='General progress in RLHF.', limitation='Limited to non-medical evaluations.', citation='Reinforcement Learning Meets Large Language Models (2025)', url='https://example.org/paper/rl-llm-survey', doi=None, year=2025, source='mock')]
      3. 变量赋值：evidence <- [EvidenceItem(chunkId='chunk-001', paperId='paper-001', title='Large Language Models for Clinical Decision Support: A Review', url='https://example.org/paper/clinical-llm-review', doi=None, year=2024, source='mock', query='large language model medical diagnosis', score=0.88, snippet='This survey reviews large language model applications in clinical decision support.')]
      4. 变量赋值：payload <- WriteTool().write(topic='large language model medical diagnosis', language='en', summaries=summaries, evidence=evidence)
      5. 变量赋值：report <- str(payload['report'])
      6. 变量赋值：claim_map <- payload['claimEvidenceMap']
    """


    summaries = [
        ReferenceSummary(
            title="Large Language Models for Clinical Decision Support: A Review",
            method="Clinical decision support workflows.",
            contribution="Evidence for medical diagnosis support.",
            conclusion="Useful in clinical settings.",
            limitation="Abstract-level summary only.",
            citation="Large Language Models for Clinical Decision Support: A Review (2024)",
            url="https://example.org/paper/clinical-llm-review",
            doi=None,
            year=2024,
            source="mock",
        ),
        ReferenceSummary(
            title="Reinforcement Learning Meets Large Language Models",
            method="RL alignment for generic agent tasks.",
            contribution="Improves alignment in broad tasks.",
            conclusion="General progress in RLHF.",
            limitation="Limited to non-medical evaluations.",
            citation="Reinforcement Learning Meets Large Language Models (2025)",
            url="https://example.org/paper/rl-llm-survey",
            doi=None,
            year=2025,
            source="mock",
        ),
    ]
    evidence = [
        EvidenceItem(
            chunkId="chunk-001",
            paperId="paper-001",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/paper/clinical-llm-review",
            doi=None,
            year=2024,
            source="mock",
            query="large language model medical diagnosis",
            score=0.88,
            snippet="This survey reviews large language model applications in clinical decision support.",
        )
    ]

    payload = WriteTool().write(
        topic="large language model medical diagnosis",
        language="en",
        summaries=summaries,
        evidence=evidence,
    )

    report = str(payload["report"])
    claim_map = payload["claimEvidenceMap"]
    claim_texts = [item["claimText"] for item in claim_map]

    assert len(claim_map) == 2
    assert all("Reinforcement Learning Meets Large Language Models" not in text for text in claim_texts)
    assert "- [2] Reinforcement Learning Meets Large Language Models: " not in report
    assert payload["claimsTotal"] == 2
    assert payload["groundedClaims"] == 2


def test_write_tool_exact_paper_match_ignores_low_score_threshold() -> None:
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
      2. 变量赋值：summaries <- [ReferenceSummary(title='Evaluating Hallucination Risks of Medical LLM Assistants', method='Evaluate factual consistency and mitigation strategies.', contribution='Evidence for hallucination risk control in medical assistants.', conclusion='Risk can be reduced with retrieval and verification.', limitation='Limited to selected datasets.', citation='Evaluating Hallucination Risks of Medical LLM Assistants (2025)', url='https://example.org/paper/medical-hallucination-risk', doi=None, year=2025, source='mock')]
      3. 变量赋值：evidence <- [EvidenceItem(chunkId='chunk-low-score', paperId='paper-001', title='Evaluating Hallucination Risks of Medical LLM Assistants', url='https://example.org/paper/medical-hallucination-risk', doi=None, year=2025, source='mock', query='medical llm hallucination', score=0.1, snippet='The paper studies factual consistency and hallucination mitigation strategies.')]
      4. 变量赋值：payload <- WriteTool().write(topic='medical llm hallucination mitigation', language='en', summaries=summaries, evidence=evidence)
      5. 变量赋值：claim_map <- payload['claimEvidenceMap']
      6. Assert 语句
    """


    summaries = [
        ReferenceSummary(
            title="Evaluating Hallucination Risks of Medical LLM Assistants",
            method="Evaluate factual consistency and mitigation strategies.",
            contribution="Evidence for hallucination risk control in medical assistants.",
            conclusion="Risk can be reduced with retrieval and verification.",
            limitation="Limited to selected datasets.",
            citation="Evaluating Hallucination Risks of Medical LLM Assistants (2025)",
            url="https://example.org/paper/medical-hallucination-risk",
            doi=None,
            year=2025,
            source="mock",
        )
    ]
    evidence = [
        EvidenceItem(
            chunkId="chunk-low-score",
            paperId="paper-001",
            title="Evaluating Hallucination Risks of Medical LLM Assistants",
            url="https://example.org/paper/medical-hallucination-risk",
            doi=None,
            year=2025,
            source="mock",
            query="medical llm hallucination",
            score=0.10,
            snippet="The paper studies factual consistency and hallucination mitigation strategies.",
        )
    ]

    payload = WriteTool().write(
        topic="medical llm hallucination mitigation",
        language="en",
        summaries=summaries,
        evidence=evidence,
    )

    claim_map = payload["claimEvidenceMap"]
    assert len(claim_map) >= 1
    assert claim_map[0]["evidenceIds"] == ["chunk-low-score"]
