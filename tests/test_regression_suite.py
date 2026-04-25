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
    tools = [
        "plan_queries",
        "search_literature",
        "rank_and_dedup",
        "topic_filter",
        "summarize_papers",
        "fetch_content",
        "chunk_documents",
        "merge_chunks",
        "retrieve_evidence",
        "hybrid_rank",
        "quality_gate",
        "write_report",
        "align_outputs_by_claims",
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
    dataset = load_regression_cases("data/eval/regression_cases.json")
    assert dataset.version
    assert len(dataset.cases) >= 20
    assert dataset.cases[0].id


def test_evaluate_case_response_passes() -> None:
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
