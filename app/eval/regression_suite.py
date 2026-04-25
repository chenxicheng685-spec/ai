from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any

from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.orchestrator.pipeline import AgentOrchestrator
from app.schemas.generate import GenerateRequest, GenerateResponse
from app.tools.search_utils import matches_domain_constraint, matches_topic_anchors

DEFAULT_REQUIRED_TOOLS = [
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


class RegressionCase(BaseModel):
    id: str = Field(..., min_length=1)
    topic: str = Field(..., min_length=3)
    language: str = Field(default="zh")
    maxReferences: int = Field(default=10, ge=5, le=50)
    searchDepth: int = Field(default=8, ge=1, le=30)
    useExternalKnowledge: bool = False
    minReferenceCount: int = Field(default=2, ge=1, le=50)
    minGroundedRatio: float = Field(default=0.95, ge=0.0, le=1.0)
    minRelevanceRatio: float = Field(default=0.5, ge=0.0, le=1.0)
    requireAlignedReferences: bool = True
    requiredTools: list[str] = Field(default_factory=lambda: list(DEFAULT_REQUIRED_TOOLS))


class RegressionSuiteDataset(BaseModel):
    version: str = "v1"
    description: str = ""
    cases: list[RegressionCase] = Field(default_factory=list, min_length=1)


@dataclass
class CaseMetrics:
    reference_count: int
    grounded_ratio: float
    relevance_ratio: float
    domain_ratio: float
    aligned_references: bool
    claims_total: int
    evidence_count: int


@dataclass
class CaseResult:
    case_id: str
    topic: str
    status: str
    passed: bool
    failures: list[str] = field(default_factory=list)
    checks: dict[str, bool] = field(default_factory=dict)
    metrics: CaseMetrics | None = None
    required_tools_missing: list[str] = field(default_factory=list)
    tool_names: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        if self.metrics is not None:
            payload["metrics"] = asdict(self.metrics)
        return payload


def load_regression_cases(path: str | Path) -> RegressionSuiteDataset:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return RegressionSuiteDataset.model_validate(raw)


def _extract_tool_names(response: GenerateResponse) -> list[str]:
    if response.runTrace is None:
        return []
    return [step.tool for step in response.runTrace.steps]


def _calc_relevance_ratio(topic: str, references: list[dict[str, Any]]) -> float:
    if not references:
        return 0.0
    hits = 0
    for ref in references:
        title = str(ref.get("title", ""))
        if matches_topic_anchors(topic, title, ""):
            hits += 1
    return round(hits / len(references), 4)


def _calc_domain_ratio(topic: str, references: list[dict[str, Any]]) -> float:
    if not references:
        return 0.0
    hits = 0
    for ref in references:
        title = str(ref.get("title", ""))
        if matches_domain_constraint(topic, title, ""):
            hits += 1
    return round(hits / len(references), 4)


def _check_alignment(
    references: list[dict[str, Any]],
    evidence: list[dict[str, Any]],
    claim_map: list[dict[str, Any]],
) -> bool:
    used_evidence_ids = {
        evidence_id
        for item in claim_map
        for evidence_id in item.get("evidenceIds", [])
        if isinstance(evidence_id, str)
    }
    used_titles = {
        item.get("title", "")
        for item in evidence
        if item.get("chunkId", "") in used_evidence_ids
    }
    ref_titles = {item.get("title", "") for item in references}
    return ref_titles == used_titles


def evaluate_case_response(case: RegressionCase, response: GenerateResponse) -> CaseResult:
    payload = response.model_dump()
    references = payload.get("references", [])
    evidence = payload.get("evidence", [])
    claim_map = payload.get("claimEvidenceMap", [])
    grounding = payload.get("groundingValidation", {}) or {}
    tool_names = _extract_tool_names(response)
    missing_tools = [tool for tool in case.requiredTools if tool not in tool_names]

    reference_count = int(payload.get("referenceCount", len(references)))
    grounded_ratio = float(grounding.get("groundedRatio", 0.0))
    relevance_ratio = _calc_relevance_ratio(case.topic, references)
    domain_ratio = _calc_domain_ratio(case.topic, references)
    aligned_references = _check_alignment(references, evidence, claim_map)
    claims_total = int(grounding.get("claimsTotal", 0))
    evidence_count = len(evidence)

    checks = {
        "status_success": payload.get("status") == "success",
        "reference_count_ok": reference_count >= case.minReferenceCount,
        "grounded_ratio_ok": grounded_ratio >= case.minGroundedRatio,
        "relevance_ratio_ok": relevance_ratio >= case.minRelevanceRatio,
        "required_tools_ok": len(missing_tools) == 0,
        "aligned_references_ok": (
            aligned_references if case.requireAlignedReferences else True
        ),
    }

    failures: list[str] = []
    if not checks["status_success"]:
        failures.append("status!=success")
    if not checks["reference_count_ok"]:
        failures.append(
            f"reference_count<{case.minReferenceCount} (actual={reference_count})"
        )
    if not checks["grounded_ratio_ok"]:
        failures.append(
            f"grounded_ratio<{case.minGroundedRatio} (actual={grounded_ratio})"
        )
    if not checks["relevance_ratio_ok"]:
        failures.append(
            f"relevance_ratio<{case.minRelevanceRatio} (actual={relevance_ratio})"
        )
    if not checks["required_tools_ok"]:
        failures.append(f"missing_tools={','.join(missing_tools)}")
    if not checks["aligned_references_ok"]:
        failures.append("references_not_aligned_with_claims")

    return CaseResult(
        case_id=case.id,
        topic=case.topic,
        status=str(payload.get("status", "")),
        passed=all(checks.values()),
        failures=failures,
        checks=checks,
        metrics=CaseMetrics(
            reference_count=reference_count,
            grounded_ratio=grounded_ratio,
            relevance_ratio=relevance_ratio,
            domain_ratio=domain_ratio,
            aligned_references=aligned_references,
            claims_total=claims_total,
            evidence_count=evidence_count,
        ),
        required_tools_missing=missing_tools,
        tool_names=tool_names,
    )


def _build_summary(results: list[CaseResult]) -> dict[str, Any]:
    total = len(results)
    passed_results = [item for item in results if item.passed]
    metrics = [item.metrics for item in results if item.metrics is not None]
    reference_counts = [metric.reference_count for metric in metrics]
    grounded_ratios = [metric.grounded_ratio for metric in metrics]
    relevance_ratios = [metric.relevance_ratio for metric in metrics]
    domain_ratios = [metric.domain_ratio for metric in metrics]
    evidence_counts = [metric.evidence_count for metric in metrics]
    aligned_count = sum(1 for metric in metrics if metric.aligned_references)

    return {
        "totalCases": total,
        "passedCases": len(passed_results),
        "failedCases": total - len(passed_results),
        "passRate": round((len(passed_results) / total), 4) if total else 0.0,
        "avgReferenceCount": round(mean(reference_counts), 4) if reference_counts else 0.0,
        "avgGroundedRatio": round(mean(grounded_ratios), 4) if grounded_ratios else 0.0,
        "avgRelevanceRatio": round(mean(relevance_ratios), 4) if relevance_ratios else 0.0,
        "avgDomainRatio": round(mean(domain_ratios), 4) if domain_ratios else 0.0,
        "avgEvidenceCount": round(mean(evidence_counts), 4) if evidence_counts else 0.0,
        "alignedReferenceRate": round((aligned_count / total), 4) if total else 0.0,
    }


def _apply_deterministic_overrides() -> None:
    os.environ["VECTOR_RETRIEVAL_ENABLED"] = "false"
    os.environ["RETRIEVAL_MODE"] = "lexical"
    os.environ["SEARCH_MODE"] = "mock"
    os.environ["SEARCH_FALLBACK_TO_MOCK"] = "true"
    os.environ["REACT_DECIDER_MODE"] = "rule"
    os.environ["REACT_FORCE_DECIDER"] = "false"
    os.environ["KB_ENABLED"] = "false"
    get_settings.cache_clear()


def run_regression_suite(
    *,
    dataset_path: str | Path,
    output_path: str | Path,
    deterministic: bool = True,
    max_cases: int | None = None,
) -> dict[str, Any]:
    if deterministic:
        _apply_deterministic_overrides()

    dataset = load_regression_cases(dataset_path)
    cases = dataset.cases[:max_cases] if max_cases else dataset.cases
    orchestrator = AgentOrchestrator()
    results: list[CaseResult] = []

    for case in cases:
        payload = GenerateRequest(
            taskId=f"regression-{case.id}",
            topic=case.topic,
            language=case.language,
            maxReferences=case.maxReferences,
            searchDepth=case.searchDepth,
            useExternalKnowledge=case.useExternalKnowledge,
        )
        response = orchestrator.run(payload)
        results.append(evaluate_case_response(case, response))

    summary = _build_summary(results)
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "datasetVersion": dataset.version,
        "datasetDescription": dataset.description,
        "deterministic": deterministic,
        "summary": summary,
        "results": [item.to_dict() for item in results],
    }

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report

