"""
模块说明：
- 职责：技能抽象层，封装可复用能力并提供注册/分发机制。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _to_reference_candidates
  - _to_reference_summaries
  - _to_evidence_items
  - _validate_references_skill
  - build_default_skill_registry
"""


from typing import Callable

from app.orchestrator.planner import QueryPlanner
from app.rag.retriever import EvidenceRetriever
from app.schemas.generate import (
    EvidenceItem,
    GenerateRequest,
    ReferenceCandidate,
    ReferenceItem,
    ReferenceSummary,
)
from app.services.dedup import rank_and_dedup
from app.services.grounding_guard import run_grounding_hard_gate
from app.services.quality_gate import QualityGate
from app.services.reference_validator import validate_references
from app.services.retrieval_reranker import rerank_candidates
from app.skills.base import SkillDescriptor
from app.skills.registry import SkillRegistry
from app.tools.fetch_tool import FetchTool
from app.tools.search_tool import SearchTool
from app.tools.summarize_tool import SummarizeTool
from app.tools.write_tool import WriteTool


def _to_reference_candidates(candidates: list[ReferenceCandidate | dict]) -> list[ReferenceCandidate]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - candidates: list[ReferenceCandidate | dict]，默认=无默认值，说明：候选文献集合，待过滤和排序。
    - 输出数据结构：list[ReferenceCandidate]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/skills/factory.py".'
      2. 结果返回：return [item if isinstance(item, ReferenceCandidate) else ReferenceCandidate.model_validate(item) for item in candidates]
    """


    return [
        item if isinstance(item, ReferenceCandidate) else ReferenceCandidate.model_validate(item)
        for item in candidates
    ]


def _to_reference_summaries(summaries: list[ReferenceSummary | dict]) -> list[ReferenceSummary]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - summaries: list[ReferenceSummary | dict]，默认=无默认值，说明：结构化摘要集合。
    - 输出数据结构：list[ReferenceSummary]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/skills/factory.py".'
      2. 结果返回：return [item if isinstance(item, ReferenceSummary) else ReferenceSummary.model_validate(item) for item in summaries]
    """


    return [
        item if isinstance(item, ReferenceSummary) else ReferenceSummary.model_validate(item)
        for item in summaries
    ]


def _to_evidence_items(evidence: list[EvidenceItem | dict]) -> list[EvidenceItem]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - evidence: list[EvidenceItem | dict]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[EvidenceItem]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/skills/factory.py".'
      2. 结果返回：return [item if isinstance(item, EvidenceItem) else EvidenceItem.model_validate(item) for item in evidence]
    """


    return [
        item if isinstance(item, EvidenceItem) else EvidenceItem.model_validate(item)
        for item in evidence
    ]


def _validate_references_skill(references: list[ReferenceItem | dict]) -> object:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - references: list[ReferenceItem | dict]，默认=无默认值，说明：参考文献条目集合。
    - 输出数据结构：object
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/skills/factory.py".'
      2. 变量赋值：normalized <- [item if isinstance(item, ReferenceItem) else ReferenceItem.model_validate(item) for item in references]
      3. 结果返回：return validate_references(normalized)
    """


    normalized = [
        item if isinstance(item, ReferenceItem) else ReferenceItem.model_validate(item)
        for item in references
    ]
    return validate_references(normalized)


def build_default_skill_registry(
    *,
    search_tool: SearchTool | None = None,
    fetch_tool: FetchTool | None = None,
    summarize_tool: SummarizeTool | None = None,
    write_tool: WriteTool | None = None,
    evidence_retriever: EvidenceRetriever | None = None,
    agent_runner: Callable[[GenerateRequest], object] | None = None,
) -> SkillRegistry:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - search_tool: SearchTool | None，默认=无默认值，说明：由调用方提供的业务参数。
      - fetch_tool: FetchTool | None，默认=无默认值，说明：由调用方提供的业务参数。
      - summarize_tool: SummarizeTool | None，默认=无默认值，说明：由调用方提供的业务参数。
      - write_tool: WriteTool | None，默认=无默认值，说明：由调用方提供的业务参数。
      - evidence_retriever: EvidenceRetriever | None，默认=无默认值，说明：由调用方提供的业务参数。
      - agent_runner: Callable[[GenerateRequest], object] | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：SkillRegistry
    - 执行步骤：
      1. 表达式执行：'Build the default reusable skill set.'
      2. 变量赋值：search <- search_tool or SearchTool()
      3. 变量赋值：fetch <- fetch_tool or FetchTool()
      4. 变量赋值：summarize <- summarize_tool or SummarizeTool()
      5. 变量赋值：writer <- write_tool or WriteTool()
      6. 变量赋值：retriever <- evidence_retriever or EvidenceRetriever()
    """


    search = search_tool or SearchTool()
    fetch = fetch_tool or FetchTool()
    summarize = summarize_tool or SummarizeTool()
    writer = write_tool or WriteTool()
    retriever = evidence_retriever or EvidenceRetriever()
    planner = QueryPlanner()
    quality_gate = QualityGate()

    registry = SkillRegistry()
    registry.register(
        SkillDescriptor(
            name="plan.query_decomposition",
            description="Plan topic into multi-query retrieval intents.",
            tags=("plan", "query"),
            input_keys=("topic", "language"),
        ),
        planner.plan,
    )
    registry.register(
        SkillDescriptor(
            name="retrieve.search_literature",
            description="Search candidate references from configured providers.",
            tags=("retrieve", "literature"),
            input_keys=("queries", "depth"),
        ),
        search.search,
    )
    registry.register(
        SkillDescriptor(
            name="rank.dedup_references",
            description="Deduplicate and rank candidate references.",
            tags=("rank", "reference"),
            input_keys=("candidates", "limit"),
        ),
        lambda candidates, limit: rank_and_dedup(
            candidates=_to_reference_candidates(candidates),
            limit=limit,
        ),
    )
    registry.register(
        SkillDescriptor(
            name="rank.rerank_candidates",
            description="Rerank references by topic relevance and source quality.",
            tags=("rank", "reference", "quality"),
            input_keys=("topic", "candidates", "limit"),
        ),
        lambda topic, candidates, limit: rerank_candidates(
            topic=topic,
            candidates=_to_reference_candidates(candidates),
            limit=limit,
        ),
    )
    registry.register(
        SkillDescriptor(
            name="retrieve.evidence_chunks",
            description="Retrieve lexical evidence chunks from chunked documents.",
            tags=("retrieve", "rag"),
            input_keys=("query", "chunks"),
        ),
        retriever.retrieve,
    )
    registry.register(
        SkillDescriptor(
            name="fetch.reference_content",
            description="Fetch full-text/abstract content for selected references.",
            tags=("fetch", "rag"),
            input_keys=("candidates",),
        ),
        fetch.fetch,
    )
    registry.register(
        SkillDescriptor(
            name="compose.summarize_papers",
            description="Summarize ranked references into structured summaries.",
            tags=("compose", "summary"),
            input_keys=("candidates",),
        ),
        summarize.batch_summarize,
    )
    registry.register(
        SkillDescriptor(
            name="compose.write_report",
            description="Compose grounded literature-review report.",
            tags=("compose", "report"),
            input_keys=("topic", "language", "summaries", "evidence"),
        ),
        writer.write,
    )
    registry.register(
        SkillDescriptor(
            name="quality.output_gate",
            description="Apply post-retrieval quality gate to ranked/summaries/evidence.",
            tags=("quality", "gate"),
            input_keys=("topic", "ranked", "summaries", "evidence"),
        ),
        lambda topic, ranked, summaries, evidence: quality_gate.apply(
            topic=topic,
            ranked=_to_reference_candidates(ranked),
            summaries=_to_reference_summaries(summaries),
            evidence=_to_evidence_items(evidence),
        ),
    )
    registry.register(
        SkillDescriptor(
            name="validate.references",
            description="Validate DOI/URL quality for references.",
            tags=("validate", "reference"),
            input_keys=("references",),
        ),
        _validate_references_skill,
    )
    registry.register(
        SkillDescriptor(
            name="validate.grounding_hard_gate",
            description="Validate hard grounding constraints for claim-evidence links.",
            tags=("validate", "grounding"),
            input_keys=("report", "claim_evidence_map", "evidence"),
        ),
        lambda report, claim_evidence_map, evidence, min_evidence_coverage_ratio=0.95, require_evidence_tag=True: run_grounding_hard_gate(
            report=report,
            claim_evidence_map=claim_evidence_map,
            evidence=_to_evidence_items(evidence),
            min_evidence_coverage_ratio=min_evidence_coverage_ratio,
            require_evidence_tag=require_evidence_tag,
        ),
    )
    if agent_runner is not None:
        registry.register(
            SkillDescriptor(
                name="agent.generate_report",
                description="Run full single-agent pipeline end-to-end.",
                tags=("agent", "pipeline"),
                input_keys=(
                    "taskId",
                    "topic",
                    "language",
                    "maxReferences",
                    "searchDepth",
                    "useExternalKnowledge",
                ),
            ),
            lambda **kwargs: (
                result.model_dump()
                if hasattr(result := agent_runner(GenerateRequest.model_validate(kwargs)), "model_dump")
                else result
            ),
        )
    return registry
