"""
模块说明：
- 职责：评测模块，负责回归测试与检索指标计算。
- 数据结构：
  - RetrievalEvalDocument (继承 BaseModel)，字段示例：paperId: str, title: str, content: str, url: str
  - RetrievalEvalCase (继承 BaseModel)，字段示例：id: str, query: str, queries: list[str], relevantPaperIds: list[str]
  - RetrievalEvalDataset (继承 BaseModel)，字段示例：version: str, description: str, documents: list[RetrievalEvalDocument], cases: list[RetrievalEvalCase]
  - CaseMetrics，字段示例：evidence_count: int, unique_papers_count: int, metrics_at_k: dict[str, dict[str, float | int | bool]]
  - RetrievalCaseResult，字段示例：case_id: str, query: str, passed: bool, failures: list[str]
- 参数注入：通过 Pydantic `Field` 注入字段约束与默认值。
- 主要入口：
  - RetrievalEvalDocument
  - RetrievalEvalCase
  - RetrievalEvalDataset
  - CaseMetrics
  - RetrievalCaseResult
  - load_retrieval_dataset
  - _apply_deterministic_overrides
  - _unique_preserve_order
"""


from __future__ import annotations

import json
import math
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any

from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.rag.chunker import Chunker
from app.rag.retriever import EvidenceRetriever
from app.schemas.generate import FetchedDocument


class RetrievalEvalDocument(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - paperId: str
      - title: str
      - content: str
      - url: str
      - doi: str | None
      - year: int | None
      - source: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    paperId: str = Field(..., min_length=1, max_length=120)
    title: str = Field(..., min_length=3, max_length=500)
    content: str = Field(..., min_length=30)
    url: str = ""
    doi: str | None = None
    year: int | None = None
    source: str = "benchmark"


class RetrievalEvalCase(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - id: str
      - query: str
      - queries: list[str]
      - relevantPaperIds: list[str]
      - kValues: list[int]
      - minRecallAtMaxK: float
      - minMrrAtMaxK: float
      - minNdcgAtMaxK: float
    - 参数注入：实例化参数由调用方构造并传入。
    """


    id: str = Field(..., min_length=1, max_length=120)
    query: str = Field(..., min_length=2, max_length=500)
    queries: list[str] = Field(default_factory=list, max_length=20)
    relevantPaperIds: list[str] = Field(..., min_length=1, max_length=40)
    kValues: list[int] = Field(default_factory=lambda: [1, 3, 5], min_length=1)
    minRecallAtMaxK: float = Field(default=0.6, ge=0.0, le=1.0)
    minMrrAtMaxK: float = Field(default=0.35, ge=0.0, le=1.0)
    minNdcgAtMaxK: float = Field(default=0.45, ge=0.0, le=1.0)


class RetrievalEvalDataset(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - version: str
      - description: str
      - documents: list[RetrievalEvalDocument]
      - cases: list[RetrievalEvalCase]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    version: str = "v1"
    description: str = ""
    documents: list[RetrievalEvalDocument] = Field(default_factory=list, min_length=1)
    cases: list[RetrievalEvalCase] = Field(default_factory=list, min_length=1)


@dataclass
class CaseMetrics:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - evidence_count: int
      - unique_papers_count: int
      - metrics_at_k: dict[str, dict[str, float | int | bool]]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    evidence_count: int
    unique_papers_count: int
    metrics_at_k: dict[str, dict[str, float | int | bool]]


@dataclass
class RetrievalCaseResult:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - case_id: str
      - query: str
      - passed: bool
      - failures: list[str]
      - checks: dict[str, bool]
      - metrics: CaseMetrics | None
      - relevant_paper_ids: list[str]
      - predicted_paper_ids: list[str]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    case_id: str
    query: str
    passed: bool
    failures: list[str] = field(default_factory=list)
    checks: dict[str, bool] = field(default_factory=dict)
    metrics: CaseMetrics | None = None
    relevant_paper_ids: list[str] = field(default_factory=list)
    predicted_paper_ids: list[str] = field(default_factory=list)
    missing_relevant_paper_ids: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：dict[str, Any]
        - 执行步骤：
          1. 表达式执行：'Method "to_dict" of class "RetrievalCaseResult".'
          2. 变量赋值：payload <- asdict(self)
          3. 条件判断：if self.metrics is not None
          4. 结果返回：return payload
        """


        payload = asdict(self)
        if self.metrics is not None:
            payload["metrics"] = asdict(self.metrics)
        return payload


def load_retrieval_dataset(path: str | Path) -> RetrievalEvalDataset:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - path: str | Path，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：RetrievalEvalDataset
    - 执行步骤：
      1. 表达式执行：'Business function "load_retrieval_dataset".'
      2. 变量赋值：raw <- json.loads(Path(path).read_text(encoding='utf-8'))
      3. 结果返回：return RetrievalEvalDataset.model_validate(raw)
    """


    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return RetrievalEvalDataset.model_validate(raw)


def _apply_deterministic_overrides() -> None:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/eval/retrieval_eval_suite.py".'
      2. 变量赋值：os.environ['RAG_MIN_SCORE'] <- '0.0'
      3. 变量赋值：os.environ['RAG_TOP_K'] <- '12'
      4. 变量赋值：os.environ['RAG_PER_PAPER_LIMIT'] <- '4'
      5. 变量赋值：os.environ['RAG_MULTI_QUERY_ENABLED'] <- 'true'
      6. 变量赋值：os.environ['RAG_MULTI_QUERY_MAX_QUERIES'] <- '5'
    """


    os.environ["RAG_MIN_SCORE"] = "0.0"
    os.environ["RAG_TOP_K"] = "12"
    os.environ["RAG_PER_PAPER_LIMIT"] = "4"
    os.environ["RAG_MULTI_QUERY_ENABLED"] = "true"
    os.environ["RAG_MULTI_QUERY_MAX_QUERIES"] = "5"
    get_settings.cache_clear()


def _unique_preserve_order(items: list[str]) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - items: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/eval/retrieval_eval_suite.py".'
      2. AnnAssign 语句
      3. AnnAssign 语句
      4. 循环处理：for item in items
      5. 结果返回：return ordered
    """


    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        ordered.append(item)
    return ordered


def _dcg(binary_hits: list[int]) -> float:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - binary_hits: list[int]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：float
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/eval/retrieval_eval_suite.py".'
      2. 变量赋值：total <- 0.0
      3. 循环处理：for (idx, hit) in enumerate(binary_hits, start=1)
      4. 结果返回：return total
    """


    total = 0.0
    for idx, hit in enumerate(binary_hits, start=1):
        if hit:
            total += 1.0 / math.log2(idx + 1)
    return total


def _compute_metrics_at_k(
    *,
    ranked_papers: list[str],
    relevant_set: set[str],
    k: int,
) -> dict[str, float | int | bool]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - ranked_papers: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
      - relevant_set: set[str]，默认=无默认值，说明：由调用方提供的业务参数。
      - k: int，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：dict[str, float | int | bool]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/eval/retrieval_eval_suite.py".'
      2. 条件判断：if k <= 0
      3. 变量赋值：top_k <- ranked_papers[:k]
      4. 变量赋值：hit_count <- sum((1 for pid in top_k if pid in relevant_set))
      5. 变量赋值：recall <- hit_count / max(1, len(relevant_set))
      6. 变量赋值：precision <- hit_count / k
    """


    if k <= 0:
        raise ValueError("k must be positive")

    top_k = ranked_papers[:k]
    hit_count = sum(1 for pid in top_k if pid in relevant_set)
    recall = hit_count / max(1, len(relevant_set))
    precision = hit_count / k
    hit = hit_count > 0

    reciprocal_rank = 0.0
    for idx, pid in enumerate(top_k, start=1):
        if pid in relevant_set:
            reciprocal_rank = 1.0 / idx
            break

    gains = [1 if pid in relevant_set else 0 for pid in top_k]
    dcg = _dcg(gains)
    ideal_hits = min(len(relevant_set), k)
    idcg = _dcg([1] * ideal_hits) if ideal_hits > 0 else 1.0
    ndcg = dcg / idcg if idcg > 0 else 0.0

    return {
        "hit": hit,
        "hitCount": hit_count,
        "recall": round(recall, 4),
        "precision": round(precision, 4),
        "mrr": round(reciprocal_rank, 4),
        "ndcg": round(ndcg, 4),
    }


def evaluate_retrieval_case(
    *,
    case: RetrievalEvalCase,
    ranked_papers: list[str],
    evidence_count: int,
) -> RetrievalCaseResult:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - case: RetrievalEvalCase，默认=无默认值，说明：由调用方提供的业务参数。
      - ranked_papers: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
      - evidence_count: int，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：RetrievalCaseResult
    - 执行步骤：
      1. 表达式执行：'Business function "evaluate_retrieval_case".'
      2. 变量赋值：relevant <- _unique_preserve_order(case.relevantPaperIds)
      3. 变量赋值：relevant_set <- set(relevant)
      4. 变量赋值：predicted <- _unique_preserve_order(ranked_papers)
      5. 变量赋值：k_values <- sorted({max(1, int(k)) for k in case.kValues})
      6. 变量赋值：max_k <- k_values[-1]
    """


    relevant = _unique_preserve_order(case.relevantPaperIds)
    relevant_set = set(relevant)
    predicted = _unique_preserve_order(ranked_papers)
    k_values = sorted({max(1, int(k)) for k in case.kValues})
    max_k = k_values[-1]

    metrics_at_k = {
        str(k): _compute_metrics_at_k(ranked_papers=predicted, relevant_set=relevant_set, k=k)
        for k in k_values
    }
    max_k_metrics = metrics_at_k[str(max_k)]

    checks = {
        "non_empty_evidence": evidence_count > 0,
        "recall_at_max_k_ok": float(max_k_metrics["recall"]) >= case.minRecallAtMaxK,
        "mrr_at_max_k_ok": float(max_k_metrics["mrr"]) >= case.minMrrAtMaxK,
        "ndcg_at_max_k_ok": float(max_k_metrics["ndcg"]) >= case.minNdcgAtMaxK,
    }

    failures: list[str] = []
    if not checks["non_empty_evidence"]:
        failures.append("empty_evidence")
    if not checks["recall_at_max_k_ok"]:
        failures.append(
            f"recall@{max_k}<{case.minRecallAtMaxK} (actual={max_k_metrics['recall']})"
        )
    if not checks["mrr_at_max_k_ok"]:
        failures.append(f"mrr@{max_k}<{case.minMrrAtMaxK} (actual={max_k_metrics['mrr']})")
    if not checks["ndcg_at_max_k_ok"]:
        failures.append(
            f"ndcg@{max_k}<{case.minNdcgAtMaxK} (actual={max_k_metrics['ndcg']})"
        )

    missing_relevant = [pid for pid in relevant if pid not in predicted[:max_k]]
    return RetrievalCaseResult(
        case_id=case.id,
        query=case.query,
        passed=all(checks.values()),
        failures=failures,
        checks=checks,
        metrics=CaseMetrics(
            evidence_count=evidence_count,
            unique_papers_count=len(predicted),
            metrics_at_k=metrics_at_k,
        ),
        relevant_paper_ids=relevant,
        predicted_paper_ids=predicted,
        missing_relevant_paper_ids=missing_relevant,
    )


def _build_summary(results: list[RetrievalCaseResult]) -> dict[str, Any]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - results: list[RetrievalCaseResult]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：dict[str, Any]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/eval/retrieval_eval_suite.py".'
      2. 变量赋值：total <- len(results)
      3. 变量赋值：passed <- [item for item in results if item.passed]
      4. 变量赋值：metrics <- [item.metrics for item in results if item.metrics is not None]
      5. AnnAssign 语句
      6. AnnAssign 语句
    """


    total = len(results)
    passed = [item for item in results if item.passed]
    metrics = [item.metrics for item in results if item.metrics is not None]

    recall_values_by_k: dict[str, list[float]] = {}
    mrr_values_by_k: dict[str, list[float]] = {}
    ndcg_values_by_k: dict[str, list[float]] = {}
    precision_values_by_k: dict[str, list[float]] = {}
    hit_values_by_k: dict[str, list[float]] = {}

    for metric in metrics:
        for k, item in metric.metrics_at_k.items():
            recall_values_by_k.setdefault(k, []).append(float(item["recall"]))
            mrr_values_by_k.setdefault(k, []).append(float(item["mrr"]))
            ndcg_values_by_k.setdefault(k, []).append(float(item["ndcg"]))
            precision_values_by_k.setdefault(k, []).append(float(item["precision"]))
            hit_values_by_k.setdefault(k, []).append(1.0 if bool(item["hit"]) else 0.0)

    def _avg(values_by_k: dict[str, list[float]]) -> dict[str, float]:
        return {
            k: round(mean(values), 4) if values else 0.0
            for k, values in sorted(values_by_k.items(), key=lambda row: int(row[0]))
        }

    evidence_counts = [metric.evidence_count for metric in metrics]
    unique_papers_counts = [metric.unique_papers_count for metric in metrics]

    return {
        "totalCases": total,
        "passedCases": len(passed),
        "failedCases": total - len(passed),
        "passRate": round((len(passed) / total), 4) if total else 0.0,
        "avgRecallAtK": _avg(recall_values_by_k),
        "avgMRRAtK": _avg(mrr_values_by_k),
        "avgNDCGAtK": _avg(ndcg_values_by_k),
        "avgPrecisionAtK": _avg(precision_values_by_k),
        "hitRateAtK": _avg(hit_values_by_k),
        "avgEvidenceCount": round(mean(evidence_counts), 4) if evidence_counts else 0.0,
        "avgUniquePapersCount": (
            round(mean(unique_papers_counts), 4) if unique_papers_counts else 0.0
        ),
    }


def run_retrieval_eval_suite(
    *,
    dataset_path: str | Path,
    output_path: str | Path,
    deterministic: bool = True,
    max_cases: int | None = None,
) -> dict[str, Any]:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - dataset_path: str | Path，默认=无默认值，说明：由调用方提供的业务参数。
      - output_path: str | Path，默认=无默认值，说明：由调用方提供的业务参数。
      - deterministic: bool，默认=无默认值，说明：由调用方提供的业务参数。
      - max_cases: int | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：dict[str, Any]
    - 执行步骤：
      1. 表达式执行：'Business function "run_retrieval_eval_suite".'
      2. 条件判断：if deterministic
      3. 变量赋值：dataset <- load_retrieval_dataset(dataset_path)
      4. 变量赋值：cases <- dataset.cases[:max_cases] if max_cases else dataset.cases
      5. 变量赋值：retriever <- EvidenceRetriever()
      6. 变量赋值：chunker <- Chunker()
    """


    if deterministic:
        _apply_deterministic_overrides()

    dataset = load_retrieval_dataset(dataset_path)
    cases = dataset.cases[:max_cases] if max_cases else dataset.cases
    retriever = EvidenceRetriever()
    chunker = Chunker()
    documents = [
        FetchedDocument(
            paperId=item.paperId,
            title=item.title,
            url=item.url or f"https://example.org/{item.paperId}",
            doi=item.doi,
            year=item.year,
            source=item.source,
            content=item.content,
            contentSource="benchmark",
            contentLength=len(item.content),
        )
        for item in dataset.documents
    ]
    chunks = chunker.chunk_documents(documents)
    results: list[RetrievalCaseResult] = []

    for case in cases:
        evidence = retriever.retrieve(
            query=case.query,
            queries=case.queries,
            chunks=chunks,
        )
        ranked_papers = [item.paperId for item in evidence]
        results.append(
            evaluate_retrieval_case(
                case=case,
                ranked_papers=ranked_papers,
                evidence_count=len(evidence),
            )
        )

    summary = _build_summary(results)
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "datasetVersion": dataset.version,
        "datasetDescription": dataset.description,
        "deterministic": deterministic,
        "documentsCount": len(dataset.documents),
        "chunksCount": len(chunks),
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
