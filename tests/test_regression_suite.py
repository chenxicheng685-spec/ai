"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _mock_response
  - test_load_regression_cases
  - test_evaluate_case_response_passes
  - test_run_regression_suite_writes_report
"""


import json
from pathlib import Path

from app.eval.regression_suite import (
    RegressionCase,
    evaluate_case_response,
    load_regression_cases,
    run_regression_suite,
)
from app.schemas.generate import (
    ClaimEvidenceLink,
    EvidenceItem,
    GenerateResponse,
    GroundingValidation,
    ReferenceItem,
    ReferenceValidation,
    RunTrace,
    RunTraceStep,
)


def _mock_response() -> GenerateResponse:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：GenerateResponse
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_regression_suite.py".'
      2. 变量赋值：tools <- ['plan_queries', 'search_literature', 'rank_and_dedup', 'rerank_candidates', 'topic_filter', 'summarize_papers', 'fetch_content', 'chunk_documents', 'merge_chunks', 'retrieve_evidence', 'hybrid_rank', 'react_decide_evidence_strategy', 'rerank_evidence', 'quality_gate', 'write_report', 'align_outputs_by_claims', 'grounding_hard_gate', 'validate_grounding', 'validate_references']
      3. 变量赋值：trace <- RunTrace(mode='react-lite', totalDurationMs=123, steps=[RunTraceStep(step=f'step-{name}', tool=name, status='success') for name in tools])
      4. 结果返回：return GenerateResponse(taskId='reg-case', status='success', report='report text', references=[ReferenceItem(title='Large Language Models for Clinical Decision Support: A Review', url='https://example.org/paper/clinical-llm-review', year=2024, source='mock')], referenceCount=1, tokenUsage=100, message=None, referenceValidation=ReferenceValidation(totalReferences=1, validDoiCount=0, validUrlCount=1, invalidReferenceCount=0, invalidReferences=[]), evidence=[EvidenceItem(chunkId='chunk-001', paperId='paper-001', title='Large Language Models for Clinical Decision Support: A Review', url='https://example.org/paper/clinical-llm-review', query='medical llm diagnosis', score=0.88, snippet='clinical decision support', retrievalMethod='hybrid')], claimEvidenceMap=[ClaimEvidenceLink(claimId='C001', section='Current Research Landscape', claimText='Large Language Models for Clinical Decision Support: A Review: ...', evidenceIds=['chunk-001'], lineNumber=10, spanStart=0, spanEnd=10)], groundingValidation=GroundingValidation(claimsTotal=1, groundedClaims=1, ungroundedClaims=0, groundedRatio=1.0), runTrace=trace)
    """


    tools = [
        "plan_queries",
        "search_literature",
        "rank_and_dedup",
        "rerank_candidates",
        "topic_filter",
        "summarize_papers",
        "fetch_content",
        "chunk_documents",
        "merge_chunks",
        "retrieve_evidence",
        "hybrid_rank",
        "react_decide_evidence_strategy",
        "rerank_evidence",
        "quality_gate",
        "write_report",
        "align_outputs_by_claims",
        "grounding_hard_gate",
        "validate_grounding",
        "validate_references",
    ]
    trace = RunTrace(
        mode="react-lite",
        totalDurationMs=123,
        steps=[
            RunTraceStep(step=f"step-{name}", tool=name, status="success")
            for name in tools
        ],
    )
    return GenerateResponse(
        taskId="reg-case",
        status="success",
        report="report text",
        references=[
            ReferenceItem(
                title="Large Language Models for Clinical Decision Support: A Review",
                url="https://example.org/paper/clinical-llm-review",
                year=2024,
                source="mock",
            )
        ],
        referenceCount=1,
        tokenUsage=100,
        message=None,
        referenceValidation=ReferenceValidation(
            totalReferences=1,
            validDoiCount=0,
            validUrlCount=1,
            invalidReferenceCount=0,
            invalidReferences=[],
        ),
        evidence=[
            EvidenceItem(
                chunkId="chunk-001",
                paperId="paper-001",
                title="Large Language Models for Clinical Decision Support: A Review",
                url="https://example.org/paper/clinical-llm-review",
                query="medical llm diagnosis",
                score=0.88,
                snippet="clinical decision support",
                retrievalMethod="hybrid",
            )
        ],
        claimEvidenceMap=[
            ClaimEvidenceLink(
                claimId="C001",
                section="Current Research Landscape",
                claimText="Large Language Models for Clinical Decision Support: A Review: ...",
                evidenceIds=["chunk-001"],
                lineNumber=10,
                spanStart=0,
                spanEnd=10,
            )
        ],
        groundingValidation=GroundingValidation(
            claimsTotal=1,
            groundedClaims=1,
            ungroundedClaims=0,
            groundedRatio=1.0,
        ),
        runTrace=trace,
    )


def test_load_regression_cases() -> None:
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
      2. 变量赋值：dataset <- load_regression_cases('data/eval/regression_cases.json')
      3. Assert 语句
      4. Assert 语句
      5. Assert 语句
    """


    dataset = load_regression_cases("data/eval/regression_cases.json")
    assert dataset.version
    assert len(dataset.cases) >= 20
    assert dataset.cases[0].id


def test_evaluate_case_response_passes() -> None:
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
      2. 变量赋值：case <- RegressionCase(id='case-001', topic='clinical decision support llm review', language='en', minReferenceCount=1, minGroundedRatio=0.9, minRelevanceRatio=0.3)
      3. 变量赋值：result <- evaluate_case_response(case, _mock_response())
      4. Assert 语句
      5. Assert 语句
      6. Assert 语句
    """


    case = RegressionCase(
        id="case-001",
        topic="clinical decision support llm review",
        language="en",
        minReferenceCount=1,
        minGroundedRatio=0.9,
        minRelevanceRatio=0.3,
    )
    result = evaluate_case_response(case, _mock_response())
    assert result.passed is True
    assert result.metrics is not None
    assert result.metrics.aligned_references is True
    assert len(result.required_tools_missing) == 0


def test_run_regression_suite_writes_report(tmp_path: Path) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - tmp_path: Path，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：dataset_path <- tmp_path / 'dataset.json'
      3. 表达式执行：dataset_path.write_text(json.dumps({'version': 'test', 'description': 'single-case', 'cases': [{'id': 'smoke-001', 'topic': '大语言模型在医疗诊断中的应用', 'language': 'zh', 'useExternalKnowledge': False, 'minReferenceCount': 1, 'minGroundedRatio': 0.5, 'minRelevanceRatio': 0.2}]}, ensure_ascii=False), encoding='utf-8')
      4. 变量赋值：output_path <- tmp_path / 'report.json'
      5. 变量赋值：report <- run_regression_suite(dataset_path=dataset_path, output_path=output_path, deterministic=True, max_cases=1)
      6. Assert 语句
    """


    dataset_path = tmp_path / "dataset.json"
    dataset_path.write_text(
        json.dumps(
            {
                "version": "test",
                "description": "single-case",
                "cases": [
                    {
                        "id": "smoke-001",
                        "topic": "大语言模型在医疗诊断中的应用",
                        "language": "zh",
                        "useExternalKnowledge": False,
                        "minReferenceCount": 1,
                        "minGroundedRatio": 0.5,
                        "minRelevanceRatio": 0.2,
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    output_path = tmp_path / "report.json"

    report = run_regression_suite(
        dataset_path=dataset_path,
        output_path=output_path,
        deterministic=True,
        max_cases=1,
    )
    assert output_path.exists()
    assert report["summary"]["totalCases"] == 1
    assert "results" in report
    assert len(report["results"]) == 1
