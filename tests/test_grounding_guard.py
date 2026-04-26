"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _evidence
  - test_grounding_hard_gate_pass
  - test_grounding_hard_gate_detects_ungrounded_and_invalid_links
  - test_grounding_hard_gate_detects_claim_lines_without_evidence_tags
"""


from app.schemas.generate import EvidenceItem
from app.services.grounding_guard import run_grounding_hard_gate


def _evidence(chunk_id: str, title: str) -> EvidenceItem:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - chunk_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：EvidenceItem
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_grounding_guard.py".'
      2. 结果返回：return EvidenceItem(chunkId=chunk_id, paperId=f'paper-{chunk_id}', title=title, url=f'https://example.org/{chunk_id}', query='medical llm diagnosis', score=0.8, snippet=f'snippet-{chunk_id}', retrievalMethod='hybrid')
    """


    return EvidenceItem(
        chunkId=chunk_id,
        paperId=f"paper-{chunk_id}",
        title=title,
        url=f"https://example.org/{chunk_id}",
        query="medical llm diagnosis",
        score=0.8,
        snippet=f"snippet-{chunk_id}",
        retrievalMethod="hybrid",
    )


def test_grounding_hard_gate_pass() -> None:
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
      2. 变量赋值：report <- '# Literature Review\n## 2. Current Research Landscape\n- [1] Claim A [E1]\n- [2] Claim B [E2]\n'
      3. 变量赋值：evidence <- [_evidence('chunk-1', 'Paper A'), _evidence('chunk-2', 'Paper B')]
      4. 变量赋值：claim_map <- [{'claimId': 'C001', 'claimText': 'Claim A', 'evidenceIds': ['chunk-1']}, {'claimId': 'C002', 'claimText': 'Claim B', 'evidenceIds': ['chunk-2']}]
      5. 变量赋值：result <- run_grounding_hard_gate(report=report, claim_evidence_map=claim_map, evidence=evidence)
      6. Assert 语句
    """


    report = (
        "# Literature Review\n"
        "## 2. Current Research Landscape\n"
        "- [1] Claim A [E1]\n"
        "- [2] Claim B [E2]\n"
    )
    evidence = [_evidence("chunk-1", "Paper A"), _evidence("chunk-2", "Paper B")]
    claim_map = [
        {"claimId": "C001", "claimText": "Claim A", "evidenceIds": ["chunk-1"]},
        {"claimId": "C002", "claimText": "Claim B", "evidenceIds": ["chunk-2"]},
    ]

    result = run_grounding_hard_gate(
        report=report,
        claim_evidence_map=claim_map,
        evidence=evidence,
    )
    assert result.hard_pass is True
    assert result.ungrounded_claims == 0
    assert result.invalid_evidence_links == 0
    assert result.evidence_coverage_ratio == 1.0


def test_grounding_hard_gate_detects_ungrounded_and_invalid_links() -> None:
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
      2. 变量赋值：report <- '# Literature Review\n## 2. Current Research Landscape\n- [1] Claim A [E1]\n- [2] Claim B [E2]\n'
      3. 变量赋值：evidence <- [_evidence('chunk-1', 'Paper A')]
      4. 变量赋值：claim_map <- [{'claimId': 'C001', 'claimText': 'Claim A', 'evidenceIds': ['chunk-1']}, {'claimId': 'C002', 'claimText': 'Claim B', 'evidenceIds': ['chunk-2']}, {'claimId': 'C003', 'claimText': 'Claim C', 'evidenceIds': []}]
      5. 变量赋值：result <- run_grounding_hard_gate(report=report, claim_evidence_map=claim_map, evidence=evidence, min_evidence_coverage_ratio=0.95)
      6. Assert 语句
    """


    report = (
        "# Literature Review\n"
        "## 2. Current Research Landscape\n"
        "- [1] Claim A [E1]\n"
        "- [2] Claim B [E2]\n"
    )
    evidence = [_evidence("chunk-1", "Paper A")]
    claim_map = [
        {"claimId": "C001", "claimText": "Claim A", "evidenceIds": ["chunk-1"]},
        {"claimId": "C002", "claimText": "Claim B", "evidenceIds": ["chunk-2"]},
        {"claimId": "C003", "claimText": "Claim C", "evidenceIds": []},
    ]

    result = run_grounding_hard_gate(
        report=report,
        claim_evidence_map=claim_map,
        evidence=evidence,
        min_evidence_coverage_ratio=0.95,
    )
    assert result.hard_pass is False
    assert result.invalid_evidence_links >= 1
    assert result.ungrounded_claims >= 2
    assert any("invalid_evidence_links" in item for item in result.violations)


def test_grounding_hard_gate_detects_claim_lines_without_evidence_tags() -> None:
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
      2. 变量赋值：report <- '# Literature Review\n## 2. Current Research Landscape\n- [1] Claim A\n'
      3. 变量赋值：evidence <- [_evidence('chunk-1', 'Paper A')]
      4. 变量赋值：claim_map <- [{'claimId': 'C001', 'claimText': 'Claim A', 'evidenceIds': ['chunk-1']}]
      5. 变量赋值：result <- run_grounding_hard_gate(report=report, claim_evidence_map=claim_map, evidence=evidence, require_evidence_tag=True)
      6. Assert 语句
    """


    report = (
        "# Literature Review\n"
        "## 2. Current Research Landscape\n"
        "- [1] Claim A\n"
    )
    evidence = [_evidence("chunk-1", "Paper A")]
    claim_map = [{"claimId": "C001", "claimText": "Claim A", "evidenceIds": ["chunk-1"]}]

    result = run_grounding_hard_gate(
        report=report,
        claim_evidence_map=claim_map,
        evidence=evidence,
        require_evidence_tag=True,
    )
    assert result.hard_pass is False
    assert result.report_claim_lines_without_evidence_tag == 1

