"""
模块说明：
- 职责：Agent 主流程编排模块，负责多步骤决策与执行串联。
- 数据结构：
  - AgentOrchestrator，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - AgentOrchestrator
"""


from time import perf_counter
from typing import Callable
from urllib.parse import urlparse

from app.core.config import get_settings
from app.memory.manager import MemoryManager
from app.orchestrator.decision import DecisionResult, ReactDecisionEngine
from app.orchestrator.planner import QueryPlanner
from app.rag.chunker import Chunker
from app.rag.embedding_client import EmbeddingClient
from app.rag.hybrid_ranker import HybridRanker
from app.rag.kb_store import KnowledgeBaseStore
from app.rag.retriever import EvidenceRetriever
from app.rag.vector_store import QdrantVectorStore
from app.schemas.generate import (
    DocumentChunk,
    EvidenceItem,
    FetchedDocument,
    GenerateRequest,
    GenerateResponse,
    GroundingValidation,
    MemorySummary,
    ReferenceCandidate,
    ReferenceItem,
    ReferenceSummary,
    RunTrace,
    RunTraceStep,
    StrategyAudit,
    StrategyDecisionRecord,
)
from app.services.dedup import rank_and_dedup
from app.services.evidence_reranker import EvidenceReranker
from app.services.grounding_guard import run_grounding_hard_gate
from app.services.quality_gate import QualityGate
from app.services.retrieval_reranker import rerank_candidates
from app.skills.factory import build_default_skill_registry
from app.tools.contract import ToolPlanStep
from app.tools.fetch_tool import FetchTool
from app.tools.registry import ToolExecutionError, ToolExecutionRecord, ToolRegistry
from app.tools.search_tool import SearchTool
from app.tools.search_utils import matches_domain_constraint, matches_topic_anchors
from app.tools.summarize_tool import SummarizeTool
from app.tools.write_tool import WriteTool


class AgentOrchestrator:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 变量赋值：self.settings <- get_settings()
          3. 变量赋值：self.planner <- QueryPlanner()
          4. 变量赋值：self.decision_engine <- ReactDecisionEngine()
          5. 变量赋值：self.search_tool <- SearchTool()
          6. 变量赋值：self.fetch_tool <- FetchTool()
        """


        self.settings = get_settings()
        self.planner = QueryPlanner()
        self.decision_engine = ReactDecisionEngine()
        self.search_tool = SearchTool()
        self.fetch_tool = FetchTool()
        self.chunker = Chunker()
        self.kb_store = KnowledgeBaseStore(self.settings.kb_storage_path)
        self.memory_manager = MemoryManager(self.settings.memory_storage_path)
        self.evidence_retriever = EvidenceRetriever()
        self.embedding_client = EmbeddingClient()
        self.vector_store = QdrantVectorStore()
        self.hybrid_ranker = HybridRanker()
        self.evidence_reranker = EvidenceReranker()
        self.quality_gate = QualityGate()
        self.summarize_tool = SummarizeTool()
        self.write_tool = WriteTool()
        self.skill_registry = build_default_skill_registry(
            search_tool=self.search_tool,
            fetch_tool=self.fetch_tool,
            summarize_tool=self.summarize_tool,
            write_tool=self.write_tool,
            evidence_retriever=self.evidence_retriever,
        )
        self.registry = ToolRegistry()
        self._register_tools()

    def run(self, payload: GenerateRequest) -> GenerateResponse:
        """
        函数说明：
        - 作用：流程入口函数，负责驱动完整执行过程。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - payload: GenerateRequest，默认=无默认值，说明：请求体或业务载荷对象，通常来自 API 层输入。
        - 输出数据结构：GenerateResponse
        - 执行步骤：
          1. 表达式执行：'Main execution entrypoint.'
          2. 变量赋值：started <- perf_counter()
          3. AnnAssign 语句
          4. AnnAssign 语句
          5. AnnAssign 语句
          6. 变量赋值：memory_summary <- MemorySummary(enabled=self.settings.memory_enabled and payload.useMemory, namespace=payload.memoryNamespace, recalledCount=0, writtenCount=0, queryHintCount=0, recalled=[])
        """


        started = perf_counter()
        trace_steps: list[RunTraceStep] = []
        retrieval_strategy_records: list[StrategyDecisionRecord] = []
        evidence_strategy_records: list[StrategyDecisionRecord] = []
        memory_summary = MemorySummary(
            enabled=self.settings.memory_enabled and payload.useMemory,
            namespace=payload.memoryNamespace,
            recalledCount=0,
            writtenCount=0,
            queryHintCount=0,
            recalled=[],
        )
        retrieval_stop_reason = "not_started"
        target_refs = max(1, min(payload.maxReferences, self.settings.react_min_references))
        max_iterations = max(1, self.settings.react_max_iterations)

        try:
            iteration = 1
            current_stage = "init"
            current_search_depth = payload.searchDepth
            self._trace_state_transition(
                trace_steps=trace_steps,
                from_stage=current_stage,
                to_stage="planning",
                reason="Initialize query planning stage.",
                state={
                    "iteration": iteration,
                    "targetReferences": target_refs,
                    "maxIterations": max_iterations,
                },
            )
            current_stage = "planning"
            queries = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="plan_queries",
                step="Thought: decompose topic into searchable queries",
                kwargs={"topic": payload.topic, "language": payload.language},
                input_summary=f"topic='{payload.topic}', language={payload.language}",
                output_summarizer=lambda items: f"{len(items)} queries generated.",
                state={
                    "iteration": iteration,
                    "targetReferences": target_refs,
                    "maxIterations": max_iterations,
                },
            )
            if self.settings.memory_enabled and payload.useMemory:
                recall_result = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="recall_memory",
                    step="Observation: recall episodic memory for query refinement",
                    kwargs={
                        "topic": payload.topic,
                        "language": payload.language,
                        "namespace": payload.memoryNamespace,
                        "limit": self.settings.memory_recall_limit,
                    },
                    input_summary=(
                        f"topic='{payload.topic}', namespace='{payload.memoryNamespace}', "
                        f"limit={self.settings.memory_recall_limit}"
                    ),
                    output_summarizer=(
                        lambda result: (
                            f"recalled={len(result['items'])}, "
                            f"hints={len(result['queryHints'])}"
                        )
                    ),
                    state={
                        "iteration": iteration,
                        "targetReferences": target_refs,
                        "maxIterations": max_iterations,
                    },
                )
                memory_summary = MemorySummary(
                    enabled=self.settings.memory_enabled and payload.useMemory,
                    namespace=payload.memoryNamespace,
                    recalledCount=len(recall_result["items"]),
                    writtenCount=memory_summary.writtenCount,
                    queryHintCount=len(recall_result["queryHints"]),
                    recalled=recall_result["items"],
                )
                queries = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="merge_memory_queries",
                    step="Thought: merge planner queries with memory hints",
                    kwargs={
                        "queries": queries,
                        "memory_query_hints": recall_result["queryHints"],
                        "max_queries": max(
                            self.settings.planner_max_queries + 6,
                            self.settings.memory_query_hint_limit + len(queries),
                        ),
                    },
                    input_summary=(
                        f"planner={len(queries)}, memoryHints={len(recall_result['queryHints'])}"
                    ),
                    output_summarizer=lambda items: f"{len(items)} queries after memory merge.",
                    state={
                        "iteration": iteration,
                        "targetReferences": target_refs,
                        "maxIterations": max_iterations,
                    },
                )
            self._trace_state_transition(
                trace_steps=trace_steps,
                from_stage=current_stage,
                to_stage="retrieval",
                reason="Move from planning to retrieval loop.",
                state={
                    "iteration": iteration,
                    "queryCount": len(queries),
                    "searchDepth": current_search_depth,
                },
            )
            current_stage = "retrieval"

            all_candidates = []
            ranked = []
            retrieval_stop_reason = "initial"

            while iteration <= max_iterations:
                candidates = self._execute_tool_with_retries(
                    trace_steps=trace_steps,
                    tool_name="search_literature",
                    step="Action: retrieve candidate references",
                    kwargs={"queries": queries, "depth": current_search_depth},
                    input_summary=f"queries={len(queries)}, depth={current_search_depth}",
                    output_summarizer=self._summarize_search_result,
                    state={
                        "iteration": iteration,
                        "queryCount": len(queries),
                        "searchDepth": current_search_depth,
                        "targetReferences": target_refs,
                    },
                    retry_stage="retrieval",
                    max_retries=self.settings.agent_stage_retry_limit,
                    fallback_on_failure=lambda _exc: [],
                    fallback_summary="Fallback to empty retrieval result after retries.",
                )
                all_candidates.extend(candidates)

                ranked_raw = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="rank_and_dedup",
                    step="Observation: deduplicate and rank candidates",
                    kwargs={"candidates": all_candidates, "limit": payload.maxReferences},
                    input_summary=f"candidates={len(all_candidates)}, limit={payload.maxReferences}",
                    output_summarizer=lambda items: f"{len(items)} ranked candidates.",
                    state={
                        "iteration": iteration,
                        "allCandidates": len(all_candidates),
                        "targetReferences": target_refs,
                    },
                )

                reranked = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="rerank_candidates",
                    step="Observation: rerank candidates by relevance and source quality",
                    kwargs={
                        "topic": payload.topic,
                        "candidates": ranked_raw,
                        "limit": payload.maxReferences,
                    },
                    input_summary=f"topic='{payload.topic}', candidates={len(ranked_raw)}",
                    output_summarizer=lambda items: f"{len(items)} candidates reranked.",
                    state={
                        "iteration": iteration,
                        "rankedRaw": len(ranked_raw),
                        "targetReferences": target_refs,
                    },
                )

                ranked = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="topic_filter",
                    step="Thought: enforce topical relevance anchors",
                    kwargs={
                        "topic": payload.topic,
                        "ranked_raw": reranked,
                        "max_references": payload.maxReferences,
                    },
                    input_summary=f"topic='{payload.topic}', ranked={len(reranked)}",
                    output_summarizer=lambda items: f"{len(items)} candidates kept after topic filter.",
                    state={
                        "iteration": iteration,
                        "rankedRaw": len(reranked),
                        "targetReferences": target_refs,
                    },
                )

                coverage = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="assess_coverage",
                    step="Observation: assess whether retrieval coverage is sufficient",
                    kwargs={"current_count": len(ranked), "target": target_refs},
                    input_summary=f"current={len(ranked)}, target={target_refs}",
                    output_summarizer=lambda result: (
                        f"enough={result['enough']}, deficit={result['deficit']}"
                    ),
                    state={
                        "iteration": iteration,
                        "currentReferences": len(ranked),
                        "targetReferences": target_refs,
                    },
                )

                source_distribution = self._source_distribution_candidates(ranked)
                source_distribution_text = self._format_distribution(source_distribution)
                relevance_ratio = self._calculate_reference_relevance_ratio(payload.topic, ranked)
                grounding_signal = self._estimate_grounding_signal(ranked)
                retrieval_context = {
                    "deficit": int(coverage["deficit"]),
                    "targetReferences": target_refs,
                    "currentReferences": len(ranked),
                    "searchDepth": current_search_depth,
                    "relevanceRatio": round(relevance_ratio, 4),
                    "groundingSignal": round(grounding_signal, 4),
                    "sourceDistribution": source_distribution_text,
                    "forced": self.settings.react_force_decider,
                }

                should_call_decider = self.settings.react_force_decider or (
                    (not coverage["enough"]) and iteration < max_iterations
                )
                if not should_call_decider:
                    retrieval_strategy_records.append(
                        StrategyDecisionRecord(
                            stage="retrieval",
                            iteration=iteration,
                            action="skip_decider",
                            source="policy",
                            reason="Coverage satisfied and decider call skipped by policy.",
                            confidence=1.0,
                            decision="stop",
                            strategy="coverage_satisfied_or_decider_skipped",
                            state=retrieval_context,
                        )
                    )
                    retrieval_stop_reason = "coverage_satisfied_or_decider_skipped"
                    break

                decision = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="react_decide_next_step",
                    step="Thought: decide next step (stop or refine) based on coverage",
                    kwargs={
                        "topic": payload.topic,
                        "language": payload.language,
                        "current_queries": queries,
                        "iteration": iteration,
                        "max_iterations": max_iterations,
                        "target_references": target_refs,
                        "current_references": len(ranked),
                        "deficit": int(coverage["deficit"]),
                        "top_titles": [item.title for item in ranked[:6]],
                        "current_search_depth": current_search_depth,
                        "source_distribution": source_distribution,
                        "relevance_ratio": relevance_ratio,
                        "grounding_signal": grounding_signal,
                    },
                    input_summary=(
                        f"queries={len(queries)}, iteration={iteration}, "
                        f"current={len(ranked)}, target={target_refs}, deficit={coverage['deficit']}, "
                        f"depth={current_search_depth}"
                    ),
                    output_summarizer=(
                        lambda result: (
                            f"decision={result.decision}, action={result.action}, source={result.source}, "
                            f"queries={len(result.refined_queries)}, depth={result.next_search_depth}, "
                            f"reason={result.reason}"
                        )
                    ),
                    state={
                        "iteration": iteration,
                        **retrieval_context,
                    },
                )
                if trace_steps and trace_steps[-1].tool == "react_decide_next_step":
                    trace_steps[-1].state["action"] = decision.action
                    trace_steps[-1].state["reason"] = decision.reason
                    trace_steps[-1].state["confidence"] = decision.confidence
                retrieval_strategy_records.append(
                    StrategyDecisionRecord(
                        stage="retrieval",
                        iteration=iteration,
                        action=decision.action,
                        source=decision.source,
                        reason=decision.reason,
                        confidence=decision.confidence,
                        decision=decision.decision,
                        strategy=decision.strategy,
                        state=retrieval_context,
                    )
                )
                if decision.action == "stop" or decision.decision == "stop":
                    retrieval_stop_reason = f"decider_stop:{decision.strategy}"
                    break
                if iteration >= max_iterations:
                    retrieval_stop_reason = "iteration_budget_exhausted"
                    break
                if decision.action == "expand_depth":
                    next_depth = decision.next_search_depth or (
                        current_search_depth + self.settings.react_depth_step
                    )
                    current_search_depth = min(
                        max(1, next_depth),
                        self.settings.react_max_search_depth,
                    )
                else:
                    queries = decision.refined_queries
                iteration += 1

            self._trace_state_transition(
                trace_steps=trace_steps,
                from_stage=current_stage,
                to_stage="summarization",
                reason=f"Retrieval finished ({retrieval_stop_reason}).",
                state={
                    "iterationsUsed": iteration,
                    "selectedReferences": len(ranked),
                    "searchDepth": current_search_depth,
                },
            )
            current_stage = "summarization"

            summaries = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="summarize_papers",
                step="Action: summarize each selected reference",
                kwargs={"candidates": ranked},
                input_summary=f"ranked={len(ranked)}",
                output_summarizer=lambda items: f"{len(items)} structured summaries produced.",
                state={
                    "iterationsUsed": iteration,
                    "selectedReferences": len(ranked),
                },
            )

            self._trace_state_transition(
                trace_steps=trace_steps,
                from_stage=current_stage,
                to_stage="grounding",
                reason="Start document fetch/chunk/retrieval grounding stage.",
                state={
                    "iterationsUsed": iteration,
                    "selectedReferences": len(ranked),
                    "summaryCount": len(summaries),
                },
            )
            current_stage = "grounding"

            fetched_documents = self._execute_tool_with_retries(
                trace_steps=trace_steps,
                tool_name="fetch_content",
                step="Action: fetch reference content for RAG grounding",
                kwargs={"candidates": ranked},
                input_summary=f"selectedReferences={len(ranked)}",
                output_summarizer=self._summarize_fetch_result,
                state={
                    "selectedReferences": len(ranked),
                    "iterationsUsed": iteration,
                },
                retry_stage="grounding",
                max_retries=self.settings.agent_stage_retry_limit,
                fallback_on_failure=lambda _exc: self._fallback_documents_from_candidates(ranked),
                fallback_summary="Fallback to abstract-based documents after fetch retries.",
            )

            chunks = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="chunk_documents",
                step="Action: split fetched documents into evidence chunks",
                kwargs={"documents": fetched_documents},
                input_summary=f"documents={len(fetched_documents)}",
                output_summarizer=lambda items: f"{len(items)} chunks generated.",
                state={
                    "selectedReferences": len(ranked),
                    "iterationsUsed": iteration,
                },
            )

            if self.settings.kb_enabled:
                persisted_chunks = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="persist_chunks",
                    step="Action: persist generated chunks into external knowledge base",
                    kwargs={"chunks": chunks},
                    input_summary=f"chunks={len(chunks)}",
                    output_summarizer=lambda value: f"{value} new chunks persisted.",
                    state={
                        "selectedReferences": len(ranked),
                        "chunkCount": len(chunks),
                        "iterationsUsed": iteration,
                    },
                )
            else:
                persisted_chunks = 0

            external_chunks: list[DocumentChunk] = []
            if self.settings.kb_enabled and payload.useExternalKnowledge:
                external_chunks = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="load_external_chunks",
                    step="Action: load external knowledge chunks from persistent KB",
                    kwargs={"limit": self.settings.kb_load_limit},
                    input_summary=f"limit={self.settings.kb_load_limit}",
                    output_summarizer=lambda items: f"{len(items)} external KB chunks loaded.",
                    state={
                        "selectedReferences": len(ranked),
                        "chunkCount": len(chunks),
                        "persistedChunks": persisted_chunks,
                        "iterationsUsed": iteration,
                    },
                )

            retrieval_chunks = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="merge_chunks",
                step="Observation: merge current chunks with external KB chunks",
                kwargs={"current_chunks": chunks, "external_chunks": external_chunks},
                input_summary=f"current={len(chunks)}, external={len(external_chunks)}",
                output_summarizer=lambda items: f"{len(items)} chunks prepared for retrieval.",
                state={
                    "selectedReferences": len(ranked),
                    "chunkCount": len(chunks),
                    "externalChunkCount": len(external_chunks),
                    "persistedChunks": persisted_chunks,
                    "iterationsUsed": iteration,
                },
            )

            lexical_evidence = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="retrieve_evidence",
                step="Observation: retrieve lexical evidence chunks",
                kwargs={
                    "query": payload.topic,
                    "queries": queries,
                    "chunks": retrieval_chunks,
                },
                input_summary=(
                    f"query='{payload.topic}', queryCount={len(queries)}, "
                    f"chunks={len(retrieval_chunks)}"
                ),
                output_summarizer=lambda items: f"{len(items)} evidence chunks selected.",
                state={
                    "selectedReferences": len(ranked),
                    "chunkCount": len(retrieval_chunks),
                    "queryCount": len(queries),
                    "iterationsUsed": iteration,
                },
            )

            vector_evidence: list[EvidenceItem] = []
            vector_upserted = 0
            if self.settings.vector_retrieval_enabled:
                try:
                    vector_upserted = self._execute_tool(
                        trace_steps=trace_steps,
                        tool_name="embed_chunks",
                        step="Action: embed chunks and upsert vectors into Qdrant",
                        kwargs={"chunks": chunks},
                        input_summary=f"chunks={len(chunks)}",
                        output_summarizer=lambda value: f"{value} vectors upserted.",
                        state={
                            "selectedReferences": len(ranked),
                            "chunkCount": len(chunks),
                            "iterationsUsed": iteration,
                        },
                    )
                    vector_evidence = self._execute_tool(
                        trace_steps=trace_steps,
                        tool_name="vector_search",
                        step="Observation: retrieve vector evidence from Qdrant",
                        kwargs={"query": payload.topic, "queries": queries},
                        input_summary=(
                            f"query='{payload.topic}', queryCount={len(queries)}, topK="
                            f"{max(self.settings.vector_top_k, self.settings.rag_top_k)}"
                        ),
                        output_summarizer=lambda items: f"{len(items)} vector evidence chunks selected.",
                        state={
                            "selectedReferences": len(ranked),
                            "chunkCount": len(chunks),
                            "queryCount": len(queries),
                            "vectorUpserted": vector_upserted,
                            "iterationsUsed": iteration,
                        },
                    )
                except ToolExecutionError as exc:
                    vector_evidence = []
                    vector_upserted = 0
                    trace_steps.append(
                        RunTraceStep(
                            step="Observation: vector path degraded to lexical fallback",
                            tool="vector_fallback",
                            status="success",
                            durationMs=0,
                            inputSummary="vector retrieval failed; fallback enabled",
                            outputSummary=(
                                "Proceeding with lexical evidence only for this run."
                            ),
                            error=None,
                            state={
                                "selectedReferences": len(ranked),
                                "chunkCount": len(chunks),
                                "iterationsUsed": iteration,
                                "reason": exc.record.error or "vector_tool_failed",
                            },
                        )
                    )

            evidence = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="hybrid_rank",
                step="Observation: hybrid rank lexical and vector evidence",
                kwargs={"lexical": lexical_evidence, "vector": vector_evidence},
                input_summary=(
                    f"lexical={len(lexical_evidence)}, vector={len(vector_evidence)}, "
                    f"mode={self.settings.retrieval_mode}"
                ),
                output_summarizer=lambda items: f"{len(items)} hybrid-ranked evidence chunks selected.",
                state={
                    "selectedReferences": len(ranked),
                    "chunkCount": len(retrieval_chunks),
                    "vectorUpserted": vector_upserted,
                    "iterationsUsed": iteration,
                },
            )

            evidence_avg_score = self._average_evidence_score(evidence)
            evidence_relevance_ratio = self._calculate_evidence_relevance_ratio(
                payload.topic, evidence
            )
            evidence_source_distribution = self._source_distribution_evidence(evidence)
            evidence_source_distribution_text = self._format_distribution(
                evidence_source_distribution
            )
            evidence_decision = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="react_decide_evidence_strategy",
                step="Thought: decide rerank/degrade strategy for evidence stage",
                kwargs={
                    "topic": payload.topic,
                    "query": payload.topic,
                    "iteration": iteration,
                    "retrieval_mode": self.settings.retrieval_mode,
                    "lexical_count": len(lexical_evidence),
                    "vector_count": len(vector_evidence),
                    "merged_count": len(evidence),
                    "avg_score": evidence_avg_score,
                    "source_distribution": evidence_source_distribution,
                    "relevance_ratio": evidence_relevance_ratio,
                },
                input_summary=(
                    f"mode={self.settings.retrieval_mode}, merged={len(evidence)}, "
                    f"lexical={len(lexical_evidence)}, vector={len(vector_evidence)}"
                ),
                output_summarizer=(
                    lambda result: (
                        f"action={result.action}, source={result.source}, "
                        f"reason={result.reason}"
                    )
                ),
                state={
                    "iterationsUsed": iteration,
                    "lexicalCount": len(lexical_evidence),
                    "vectorCount": len(vector_evidence),
                    "mergedCount": len(evidence),
                    "avgScore": round(evidence_avg_score, 4),
                    "relevanceRatio": round(evidence_relevance_ratio, 4),
                    "sourceDistribution": evidence_source_distribution_text,
                },
            )
            if trace_steps and trace_steps[-1].tool == "react_decide_evidence_strategy":
                trace_steps[-1].state["action"] = evidence_decision.action
                trace_steps[-1].state["reason"] = evidence_decision.reason
                trace_steps[-1].state["confidence"] = evidence_decision.confidence
            evidence_strategy_records.append(
                StrategyDecisionRecord(
                    stage="evidence",
                    iteration=iteration,
                    action=evidence_decision.action,
                    source=evidence_decision.source,
                    reason=evidence_decision.reason,
                    confidence=evidence_decision.confidence,
                    decision=evidence_decision.action,
                    strategy=evidence_decision.action,
                    state={
                        "retrievalMode": self.settings.retrieval_mode,
                        "lexicalCount": len(lexical_evidence),
                        "vectorCount": len(vector_evidence),
                        "mergedCount": len(evidence),
                        "avgScore": round(evidence_avg_score, 4),
                        "relevanceRatio": round(evidence_relevance_ratio, 4),
                        "sourceDistribution": evidence_source_distribution_text,
                    },
                )
            )

            if evidence_decision.action == "degrade_to_lexical" and lexical_evidence:
                evidence = lexical_evidence

            evidence = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="rerank_evidence",
                step="Observation: rerank evidence chunks by query-topic relevance",
                kwargs={
                    "topic": payload.topic,
                    "query": payload.topic,
                    "evidence": evidence,
                    "enabled": evidence_decision.action != "skip_rerank",
                },
                input_summary=(
                    f"topic='{payload.topic}', evidence={len(evidence)}, "
                    f"enabled={evidence_decision.action != 'skip_rerank'}"
                ),
                output_summarizer=(
                    lambda items: (
                        f"{len(items)} evidence chunks reranked "
                        f"(decision={evidence_decision.action})."
                    )
                ),
                state={
                    "selectedReferences": len(ranked),
                    "evidenceCount": len(evidence),
                    "decisionAction": evidence_decision.action,
                    "iterationsUsed": iteration,
                },
            )

            quality_gate_result = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="quality_gate",
                step="Observation: enforce output quality gate before report writing",
                kwargs={
                    "topic": payload.topic,
                    "ranked": ranked,
                    "summaries": summaries,
                    "evidence": evidence,
                },
                input_summary=(
                    f"ranked={len(ranked)}, summaries={len(summaries)}, evidence={len(evidence)}"
                ),
                output_summarizer=(
                    lambda result: (
                        f"ranked={len(result['ranked'])}, summaries={len(result['summaries'])}, "
                        f"evidence={len(result['evidence'])}, "
                        f"fallback={result['stats'].get('fallbackUsed', False)}"
                    )
                ),
                state={
                    "selectedReferences": len(ranked),
                    "summaryCount": len(summaries),
                    "evidenceCount": len(evidence),
                    "iterationsUsed": iteration,
                },
            )
            ranked = quality_gate_result["ranked"]
            summaries = quality_gate_result["summaries"]
            evidence = quality_gate_result["evidence"]

            self._trace_state_transition(
                trace_steps=trace_steps,
                from_stage=current_stage,
                to_stage="writing",
                reason="Grounding finished; compose report.",
                state={
                    "iterationsUsed": iteration,
                    "selectedReferences": len(ranked),
                    "summaryCount": len(summaries),
                    "evidenceCount": len(evidence),
                },
            )
            current_stage = "writing"

            report = self._execute_tool_with_retries(
                trace_steps=trace_steps,
                tool_name="write_report",
                step="Action: compose final literature review report",
                kwargs={
                    "topic": payload.topic,
                    "language": payload.language,
                    "summaries": summaries,
                    "evidence": evidence,
                },
                input_summary=f"summaries={len(summaries)}, language={payload.language}",
                output_summarizer=(
                    lambda value: (
                        f"report length={len(str(value.get('report', '')))} chars, "
                        f"groundedClaims={value.get('groundedClaims', 0)}"
                    )
                ),
                state={
                    "iterationsUsed": iteration,
                    "selectedReferences": len(ranked),
                    "evidenceCount": len(evidence),
                },
                retry_stage="writing",
                max_retries=self.settings.agent_stage_retry_limit,
            )
            report_text = str(report.get("report", ""))
            claim_evidence_map = report.get("claimEvidenceMap", [])
            claims_total = int(report.get("claimsTotal", 0))
            grounded_claims = int(report.get("groundedClaims", 0))

            alignment_result = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="align_outputs_by_claims",
                step="Observation: enforce hard alignment of references/evidence to used claims",
                kwargs={
                    "ranked": ranked,
                    "summaries": summaries,
                    "evidence": evidence,
                    "claim_evidence_map": claim_evidence_map,
                },
                input_summary=(
                    f"ranked={len(ranked)}, summaries={len(summaries)}, "
                    f"evidence={len(evidence)}, claims={len(claim_evidence_map)}"
                ),
                output_summarizer=(
                    lambda result: (
                        f"ranked={len(result['ranked'])}, summaries={len(result['summaries'])}, "
                        f"evidence={len(result['evidence'])}, "
                        f"usedEvidenceIds={result['stats'].get('usedEvidenceIds', 0)}"
                    )
                ),
                state={
                    "selectedReferences": len(ranked),
                    "summaryCount": len(summaries),
                    "evidenceCount": len(evidence),
                    "claimCount": len(claim_evidence_map),
                    "iterationsUsed": iteration,
                },
            )
            ranked = alignment_result["ranked"]
            summaries = alignment_result["summaries"]
            evidence = alignment_result["evidence"]
            if alignment_result["stats"].get("recompose", False):
                report = self._execute_tool_with_retries(
                    trace_steps=trace_steps,
                    tool_name="write_report",
                    step="Action: recompose report after hard alignment",
                    kwargs={
                        "topic": payload.topic,
                        "language": payload.language,
                        "summaries": summaries,
                        "evidence": evidence,
                    },
                    input_summary=f"summaries={len(summaries)}, evidence={len(evidence)}",
                    output_summarizer=(
                        lambda value: (
                            f"report length={len(str(value.get('report', '')))} chars, "
                            f"groundedClaims={value.get('groundedClaims', 0)}"
                        )
                    ),
                    state={
                        "iterationsUsed": iteration,
                        "selectedReferences": len(ranked),
                        "evidenceCount": len(evidence),
                    },
                    retry_stage="writing",
                    max_retries=self.settings.agent_stage_retry_limit,
                )
                report_text = str(report.get("report", ""))
                claim_evidence_map = report.get("claimEvidenceMap", [])
                claims_total = int(report.get("claimsTotal", 0))
                grounded_claims = int(report.get("groundedClaims", 0))

            grounding_gate = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="grounding_hard_gate",
                step="Observation: enforce hard grounding gate for claim-evidence binding",
                kwargs={
                    "report": report_text,
                    "claim_evidence_map": claim_evidence_map,
                    "evidence": evidence,
                },
                input_summary=(
                    f"claims={len(claim_evidence_map)}, evidence={len(evidence)}, "
                    f"hardGate={self.settings.grounding_hard_gate_enabled}"
                ),
                output_summarizer=(
                    lambda result: (
                        f"pass={result['hardPass']}, grounded={result['groundedClaims']}/"
                        f"{result['claimsTotal']}, violations={len(result['violations'])}"
                    )
                ),
                state={
                    "iterationsUsed": iteration,
                    "selectedReferences": len(ranked),
                    "claimCount": len(claim_evidence_map),
                    "evidenceCount": len(evidence),
                },
            )

            claim_evidence_map = grounding_gate["claimEvidenceMap"]
            claims_total = int(grounding_gate["claimsTotal"])
            grounded_claims = int(grounding_gate["groundedClaims"])

            if self.settings.grounding_hard_gate_enabled and not grounding_gate["hardPass"]:
                violation_text = "; ".join(grounding_gate["violations"])[:240]
                return self._build_failed_response(
                    task_id=payload.taskId,
                    message=f"Grounding hard gate failed: {violation_text}",
                    strategy_audit=self._build_strategy_audit(
                        retrieval_stop_reason="failed:grounding_hard_gate",
                        retrieval_iterations=iteration,
                        retrieval_records=retrieval_strategy_records,
                        evidence_records=evidence_strategy_records,
                    ),
                    memory=memory_summary,
                    run_trace=self._build_run_trace(trace_steps, started),
                )

            self._trace_state_transition(
                trace_steps=trace_steps,
                from_stage=current_stage,
                to_stage="validation",
                reason="Report composed; start validation checks.",
                state={
                    "iterationsUsed": iteration,
                    "selectedReferences": len(ranked),
                    "claimCount": len(claim_evidence_map),
                },
            )
            current_stage = "validation"

            references = [
                ReferenceItem(
                    title=item.title,
                    url=item.url,
                    doi=item.doi,
                    year=item.year,
                    source=item.source,
                )
                for item in ranked
            ]

            validation_plan = [
                ToolPlanStep(
                    id="grounding_validation",
                    tool="validate_grounding",
                    step="Observation: validate claim-to-evidence grounding quality",
                    kwargs=lambda ctx: {
                        "claims_total": int(ctx["claims_total"]),
                        "grounded_claims": int(ctx["grounded_claims"]),
                    },
                    input_summary=lambda ctx: (
                        f"claimsTotal={ctx['claims_total']}, groundedClaims={ctx['grounded_claims']}"
                    ),
                    state=lambda _ctx: {
                        "iterationsUsed": iteration,
                        "selectedReferences": len(ranked),
                        "evidenceCount": len(evidence),
                    },
                    output_key="grounding_validation",
                    output_summarizer=(
                        lambda result: (
                            f"grounded={result.groundedClaims}/{result.claimsTotal}, "
                            f"ratio={result.groundedRatio}"
                        )
                    ),
                ),
                ToolPlanStep(
                    id="reference_validation",
                    tool="validate_references",
                    step="Observation: validate DOI/URL quality",
                    kwargs=lambda ctx: {"references": ctx["references"]},
                    input_summary=lambda ctx: f"references={len(ctx['references'])}",
                    state=lambda ctx: {
                        "selectedReferences": len(ctx["references"]),
                        "iterationsUsed": iteration,
                    },
                    output_key="reference_validation",
                    output_summarizer=(
                        lambda result: (
                            f"validUrl={result.validUrlCount}, "
                            f"validDoi={result.validDoiCount}, "
                            f"invalid={result.invalidReferenceCount}"
                        )
                    ),
                ),
            ]
            validation_runtime = self._execute_declarative_plan(
                trace_steps=trace_steps,
                plan=validation_plan,
                context={
                    "claims_total": claims_total,
                    "grounded_claims": grounded_claims,
                    "references": references,
                },
            )
            grounding_validation = validation_runtime["grounding_validation"]
            reference_validation = validation_runtime["reference_validation"]

            token_usage = self._estimate_token_usage(
                report=report_text, reference_count=len(references)
            )
            status = "success" if report_text else "failed"
            if status != "success":
                message = "Failed to generate report."
            elif reference_validation.invalidReferenceCount > 0:
                message = (
                    f"{reference_validation.invalidReferenceCount} references failed DOI/URL validation."
                )
            else:
                message = None

            if status == "success" and self.settings.memory_enabled and payload.writeMemory:
                written_memories = self._execute_tool_with_retries(
                    trace_steps=trace_steps,
                    tool_name="write_memory",
                    step="Observation: persist run snapshot into episodic memory",
                    kwargs={
                        "namespace": payload.memoryNamespace,
                        "topic": payload.topic,
                        "language": payload.language,
                        "report": report_text,
                        "queries": queries,
                        "reference_titles": [item.title for item in references],
                        "evidence_count": len(evidence),
                        "grounded_ratio": grounding_validation.groundedRatio,
                    },
                    input_summary=(
                        f"namespace='{payload.memoryNamespace}', references={len(references)}, "
                        f"evidence={len(evidence)}"
                    ),
                    output_summarizer=lambda count: f"{count} memory snapshots written.",
                    state={
                        "iterationsUsed": iteration,
                        "selectedReferences": len(references),
                        "evidenceCount": len(evidence),
                    },
                    retry_stage="memory",
                    max_retries=self.settings.agent_stage_retry_limit,
                    fallback_on_failure=lambda _exc: 0,
                    fallback_summary="Memory write skipped after retry budget exhausted.",
                )
                memory_summary = memory_summary.model_copy(
                    update={"writtenCount": int(written_memories)}
                )

            self._trace_state_transition(
                trace_steps=trace_steps,
                from_stage=current_stage,
                to_stage="done",
                reason=f"Pipeline finished with status={status}.",
                state={
                    "iterationsUsed": iteration,
                    "selectedReferences": len(references),
                    "status": status,
                },
            )

            return GenerateResponse(
                taskId=payload.taskId,
                status=status,
                report=report_text,
                references=references,
                referenceCount=len(references),
                tokenUsage=token_usage,
                message=message,
                referenceValidation=reference_validation,
                evidence=evidence,
                claimEvidenceMap=claim_evidence_map,
                groundingValidation=grounding_validation,
                memory=memory_summary,
                strategyAudit=self._build_strategy_audit(
                    retrieval_stop_reason=retrieval_stop_reason,
                    retrieval_iterations=iteration,
                    retrieval_records=retrieval_strategy_records,
                    evidence_records=evidence_strategy_records,
                ),
                runTrace=self._build_run_trace(trace_steps, started),
            )
        except ToolExecutionError as exc:
            self._trace_state_transition(
                trace_steps=trace_steps,
                from_stage=current_stage if "current_stage" in locals() else "unknown",
                to_stage="failed",
                reason=f"Pipeline aborted due to tool error: {exc}",
                state={
                    "status": "failed",
                },
            )
            return self._build_failed_response(
                task_id=payload.taskId,
                message=str(exc),
                strategy_audit=self._build_strategy_audit(
                    retrieval_stop_reason=f"failed:{type(exc).__name__}",
                    retrieval_iterations=iteration if "iteration" in locals() else 1,
                    retrieval_records=retrieval_strategy_records,
                    evidence_records=evidence_strategy_records,
                ),
                memory=memory_summary,
                run_trace=self._build_run_trace(trace_steps, started),
            )

    @staticmethod
    def _estimate_token_usage(report: str, reference_count: int) -> int:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - report: str，默认=无默认值，说明：由调用方提供的业务参数。
          - reference_count: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：int
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 结果返回：return max(200, len(report) // 4 + reference_count * 80)
        """


        return max(200, len(report) // 4 + reference_count * 80)

    @staticmethod
    def _summarize_fetch_result(items: list) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - items: list，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 变量赋值：fulltext_sources <- {'arxiv_html', 'html', 'arxiv_pdf', 'pdf'}
          3. AnnAssign 语句
          4. 循环处理：for item in items
          5. 变量赋值：fulltext_count <- sum((count for source, count in source_counts.items() if source in fulltext_sources))
          6. 变量赋值：details <- ', '.join((f'{source}={count}' for source, count in sorted(source_counts.items())))
        """


        fulltext_sources = {"arxiv_html", "html", "arxiv_pdf", "pdf"}
        source_counts: dict[str, int] = {}
        for item in items:
            source = str(getattr(item, "contentSource", "")).strip() or "unknown"
            source_counts[source] = source_counts.get(source, 0) + 1
        fulltext_count = sum(
            count for source, count in source_counts.items() if source in fulltext_sources
        )
        details = ", ".join(
            f"{source}={count}" for source, count in sorted(source_counts.items())
        )
        return f"{len(items)} documents fetched, fulltext={fulltext_count} ({details})."

    @staticmethod
    def _summarize_search_result(items: list[ReferenceCandidate]) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - items: list[ReferenceCandidate]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not items
          3. AnnAssign 语句
          4. 循环处理：for item in items
          5. 变量赋值：details <- ', '.join((f'{source}={count}' for source, count in sorted(source_counts.items())))
          6. 结果返回：return f'{len(items)} candidates retrieved ({details}).'
        """


        if not items:
            return "0 candidates retrieved."
        source_counts: dict[str, int] = {}
        for item in items:
            source = str(getattr(item, "source", "")).strip() or "unknown"
            source_counts[source] = source_counts.get(source, 0) + 1
        details = ", ".join(
            f"{source}={count}" for source, count in sorted(source_counts.items())
        )
        return f"{len(items)} candidates retrieved ({details})."

    @staticmethod
    def _source_distribution_candidates(items: list[ReferenceCandidate]) -> dict[str, int]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - items: list[ReferenceCandidate]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, int]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. AnnAssign 语句
          3. 循环处理：for item in items
          4. 结果返回：return distribution
        """


        distribution: dict[str, int] = {}
        for item in items:
            source = str(item.source).strip() or "unknown"
            distribution[source] = distribution.get(source, 0) + 1
        return distribution

    @staticmethod
    def _source_distribution_evidence(items: list[EvidenceItem]) -> dict[str, int]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - items: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, int]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. AnnAssign 语句
          3. 循环处理：for item in items
          4. 结果返回：return distribution
        """


        distribution: dict[str, int] = {}
        for item in items:
            source = str(item.source).strip() or "unknown"
            distribution[source] = distribution.get(source, 0) + 1
        return distribution

    @staticmethod
    def _format_distribution(distribution: dict[str, int]) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not distribution
          3. 结果返回：return ','.join((f'{source}:{count}' for source, count in sorted(distribution.items())))
        """


        if not distribution:
            return "none"
        return ",".join(f"{source}:{count}" for source, count in sorted(distribution.items()))

    def _recall_memory(
        self,
        topic: str,
        language: str,
        namespace: str,
        limit: int,
    ) -> dict[str, object]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - language: str，默认=无默认值，说明：由调用方提供的业务参数。
          - namespace: str，默认=无默认值，说明：命名空间标识，用于隔离记忆或索引数据。
          - limit: int，默认=无默认值，说明：数量上限控制参数。
        - 输出数据结构：dict[str, object]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not self.settings.memory_enabled
          3. 变量赋值：(items, query_hints) <- self.memory_manager.recall(topic=topic, language=language, namespace=namespace.strip() or 'global', limit=max(1, limit), min_score=self.settings.memory_recall_min_score, query_hint_limit=self.settings.memory_query_hint_limit)
          4. 结果返回：return {'items': [item.model_dump() for item in items], 'queryHints': query_hints}
        """


        if not self.settings.memory_enabled:
            return {"items": [], "queryHints": []}
        items, query_hints = self.memory_manager.recall(
            topic=topic,
            language=language,
            namespace=namespace.strip() or "global",
            limit=max(1, limit),
            min_score=self.settings.memory_recall_min_score,
            query_hint_limit=self.settings.memory_query_hint_limit,
        )
        return {
            "items": [item.model_dump() for item in items],
            "queryHints": query_hints,
        }

    @staticmethod
    def _merge_memory_queries(
        queries: list[str],
        memory_query_hints: list[str],
        max_queries: int,
    ) -> list[str]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - queries: list[str]，默认=无默认值，说明：查询语句集合，用于批量检索。
          - memory_query_hints: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - max_queries: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[str]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. AnnAssign 语句
          3. AnnAssign 语句
          4. 循环处理：for raw in [*queries, *memory_query_hints]
          5. 结果返回：return merged
        """


        merged: list[str] = []
        seen: set[str] = set()
        for raw in [*queries, *memory_query_hints]:
            value = str(raw).strip()
            if not value:
                continue
            key = value.lower()
            if key in seen:
                continue
            seen.add(key)
            merged.append(value)
            if len(merged) >= max(1, max_queries):
                break
        return merged

    def _write_memory(
        self,
        namespace: str,
        topic: str,
        language: str,
        report: str,
        queries: list[str],
        reference_titles: list[str],
        evidence_count: int,
        grounded_ratio: float,
    ) -> int:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - namespace: str，默认=无默认值，说明：命名空间标识，用于隔离记忆或索引数据。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - language: str，默认=无默认值，说明：由调用方提供的业务参数。
          - report: str，默认=无默认值，说明：由调用方提供的业务参数。
          - queries: list[str]，默认=无默认值，说明：查询语句集合，用于批量检索。
          - reference_titles: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - evidence_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - grounded_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：int
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not self.settings.memory_enabled
          3. 结果返回：return self.memory_manager.write_run_memory(namespace=namespace.strip() or 'global', topic=topic, language=language, report=report, queries=queries, reference_titles=reference_titles, evidence_count=evidence_count, grounded_ratio=grounded_ratio)
        """


        if not self.settings.memory_enabled:
            return 0
        return self.memory_manager.write_run_memory(
            namespace=namespace.strip() or "global",
            topic=topic,
            language=language,
            report=report,
            queries=queries,
            reference_titles=reference_titles,
            evidence_count=evidence_count,
            grounded_ratio=grounded_ratio,
        )

    def _build_retrieval_queries(
        self,
        *,
        base_query: str,
        queries: list[str] | None,
    ) -> list[str]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - base_query: str，默认=无默认值，说明：由调用方提供的业务参数。
          - queries: list[str] | None，默认=无默认值，说明：查询语句集合，用于批量检索。
        - 输出数据结构：list[str]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. AnnAssign 语句
          3. AnnAssign 语句
          4. FunctionDef 语句
          5. 表达式执行：_push(base_query)
          6. 条件判断：if self.settings.rag_multi_query_enabled and queries
        """


        ordered: list[str] = []
        seen: set[str] = set()

        def _push(text: str) -> None:
            value = text.strip()
            if not value:
                return
            key = value.lower()
            if key in seen:
                return
            seen.add(key)
            ordered.append(value)

        _push(base_query)
        if self.settings.rag_multi_query_enabled and queries:
            for item in queries[: max(1, self.settings.rag_multi_query_max_queries)]:
                _push(item)
        return ordered

    @staticmethod
    def _calculate_reference_relevance_ratio(
        topic: str, items: list[ReferenceCandidate]
    ) -> float:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - items: list[ReferenceCandidate]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：float
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not items
          3. 变量赋值：hits <- 0
          4. 循环处理：for item in items
          5. 结果返回：return round(hits / len(items), 4)
        """


        if not items:
            return 0.0
        hits = 0
        for item in items:
            if matches_topic_anchors(topic, item.title, item.abstract) and matches_domain_constraint(
                topic, item.title, item.abstract
            ):
                hits += 1
        return round(hits / len(items), 4)

    @staticmethod
    def _calculate_evidence_relevance_ratio(topic: str, items: list[EvidenceItem]) -> float:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - items: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：float
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not items
          3. 变量赋值：hits <- 0
          4. 循环处理：for item in items
          5. 结果返回：return round(hits / len(items), 4)
        """


        if not items:
            return 0.0
        hits = 0
        for item in items:
            if matches_topic_anchors(topic, item.title, item.snippet) and matches_domain_constraint(
                topic, item.title, item.snippet
            ):
                hits += 1
        return round(hits / len(items), 4)

    @staticmethod
    def _estimate_grounding_signal(items: list[ReferenceCandidate]) -> float:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - items: list[ReferenceCandidate]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：float
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not items
          3. 变量赋值：grounded <- 0
          4. 循环处理：for item in items
          5. 结果返回：return round(grounded / len(items), 4)
        """


        if not items:
            return 0.0
        grounded = 0
        for item in items:
            has_abstract = bool(str(item.abstract).strip()) and len(str(item.abstract).strip()) >= 40
            has_locator = bool(str(item.url).strip()) or bool((item.doi or "").strip())
            if has_abstract and has_locator:
                grounded += 1
        return round(grounded / len(items), 4)

    @staticmethod
    def _average_evidence_score(items: list[EvidenceItem]) -> float:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - items: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：float
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not items
          3. 结果返回：return round(sum((item.score for item in items)) / len(items), 4)
        """


        if not items:
            return 0.0
        return round(sum(item.score for item in items) / len(items), 4)

    def _register_tools(self) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 表达式执行：self.registry.register('plan_queries', self.planner.plan)
          3. 表达式执行：self.registry.register('recall_memory', self._recall_memory)
          4. 表达式执行：self.registry.register('merge_memory_queries', self._merge_memory_queries)
          5. 表达式执行：self.registry.register('search_literature', self.skill_registry.as_tool_handler('retrieve.search_literature'))
          6. 表达式执行：self.registry.register('rank_and_dedup', rank_and_dedup)
        """


        self.registry.register("plan_queries", self.planner.plan)
        self.registry.register("recall_memory", self._recall_memory)
        self.registry.register("merge_memory_queries", self._merge_memory_queries)
        self.registry.register(
            "search_literature",
            self.skill_registry.as_tool_handler("retrieve.search_literature"),
        )
        self.registry.register("rank_and_dedup", rank_and_dedup)
        self.registry.register("rerank_candidates", self._rerank_candidates)
        self.registry.register("topic_filter", self._apply_topic_filter)
        self.registry.register("assess_coverage", self._assess_coverage)
        self.registry.register("react_decide_next_step", self._react_decide_next_step)
        self.registry.register(
            "react_decide_evidence_strategy",
            self._react_decide_evidence_strategy,
        )
        self.registry.register(
            "summarize_papers",
            self.skill_registry.as_tool_handler("compose.summarize_papers"),
        )
        self.registry.register(
            "fetch_content",
            self.skill_registry.as_tool_handler("fetch.reference_content"),
        )
        self.registry.register("chunk_documents", self.chunker.chunk_documents)
        self.registry.register("persist_chunks", self._persist_chunks)
        self.registry.register("load_external_chunks", self._load_external_chunks)
        self.registry.register("merge_chunks", self._merge_chunks)
        self.registry.register(
            "retrieve_evidence",
            self.skill_registry.as_tool_handler("retrieve.evidence_chunks"),
        )
        self.registry.register("embed_chunks", self._embed_chunks)
        self.registry.register("vector_search", self._vector_search)
        self.registry.register("hybrid_rank", self._hybrid_rank)
        self.registry.register("rerank_evidence", self._rerank_evidence)
        self.registry.register("quality_gate", self._apply_quality_gate)
        self.registry.register("align_outputs_by_claims", self._align_outputs_by_claims)
        self.registry.register("grounding_hard_gate", self._grounding_hard_gate)
        self.registry.register(
            "write_report",
            self.skill_registry.as_tool_handler("compose.write_report"),
        )
        self.registry.register(
            "validate_references",
            self.skill_registry.as_tool_handler("validate.references"),
        )
        self.registry.register("validate_grounding", self._validate_grounding)
        self.registry.register("write_memory", self._write_memory)

    def _apply_topic_filter(self, topic: str, ranked_raw: list, max_references: int) -> list:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - ranked_raw: list，默认=无默认值，说明：由调用方提供的业务参数。
          - max_references: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 变量赋值：topical_ranked <- [item for item in ranked_raw if matches_topic_anchors(topic, item.title, item.abstract)]
          3. 变量赋值：min_keep <- min(self.settings.topic_filter_min_keep, max_references)
          4. 条件判断：if len(topical_ranked) >= min_keep
          5. 条件判断：if topical_ranked
          6. 条件判断：if not self.settings.enable_domain_constraint_filter
        """


        topical_ranked = [
            item
            for item in ranked_raw
            if matches_topic_anchors(topic, item.title, item.abstract)
        ]
        min_keep = min(self.settings.topic_filter_min_keep, max_references)
        if len(topical_ranked) >= min_keep:
            return topical_ranked[:max_references]
        if topical_ranked:
            topical_titles = {item.title for item in topical_ranked}
            filler = [item for item in ranked_raw if item.title not in topical_titles]
            filtered = (topical_ranked + filler)[:max_references]
        else:
            filtered = ranked_raw[:max_references]

        if not self.settings.enable_domain_constraint_filter:
            return filtered

        domain_filtered = [
            item
            for item in filtered
            if matches_domain_constraint(topic, item.title, item.abstract)
        ]
        min_keep_domain = min(self.settings.domain_constraint_min_keep, max_references)
        if len(domain_filtered) >= min_keep_domain:
            return domain_filtered[:max_references]
        if domain_filtered:
            domain_titles = {item.title for item in domain_filtered}
            filler = [item for item in filtered if item.title not in domain_titles]
            return (domain_filtered + filler)[:max_references]
        return filtered

    @staticmethod
    def _assess_coverage(current_count: int, target: int) -> dict[str, bool | int]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - current_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - target: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, bool | int]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 变量赋值：deficit <- max(0, target - current_count)
          3. 结果返回：return {'enough': deficit == 0, 'deficit': deficit}
        """


        deficit = max(0, target - current_count)
        return {"enough": deficit == 0, "deficit": deficit}

    @staticmethod
    def _rerank_candidates(
        topic: str,
        candidates: list[ReferenceCandidate],
        limit: int,
    ) -> list[ReferenceCandidate]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - candidates: list[ReferenceCandidate]，默认=无默认值，说明：候选文献集合，待过滤和排序。
          - limit: int，默认=无默认值，说明：数量上限控制参数。
        - 输出数据结构：list[ReferenceCandidate]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 结果返回：return rerank_candidates(topic=topic, candidates=candidates, limit=limit)
        """


        return rerank_candidates(topic=topic, candidates=candidates, limit=limit)

    def _apply_quality_gate(
        self,
        topic: str,
        ranked: list[ReferenceCandidate],
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem],
    ) -> dict[str, object]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - ranked: list[ReferenceCandidate]，默认=无默认值，说明：排序后的候选结果。
          - summaries: list[ReferenceSummary]，默认=无默认值，说明：结构化摘要集合。
          - evidence: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, object]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 结果返回：return self.quality_gate.apply(topic=topic, ranked=ranked, summaries=summaries, evidence=evidence)
        """


        return self.quality_gate.apply(
            topic=topic,
            ranked=ranked,
            summaries=summaries,
            evidence=evidence,
        )

    @staticmethod
    def _normalize_url(url: str) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - url: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 变量赋值：normalized <- url.strip().lower()
          3. 条件判断：if not normalized
          4. 变量赋值：parsed <- urlparse(normalized)
          5. 条件判断：if not parsed.netloc
          6. 变量赋值：result <- f'{parsed.netloc}{parsed.path}'.rstrip('/')
        """


        normalized = url.strip().lower()
        if not normalized:
            return ""
        parsed = urlparse(normalized)
        if not parsed.netloc:
            return normalized.rstrip("/")
        result = f"{parsed.netloc}{parsed.path}".rstrip("/")
        if parsed.query:
            result = f"{result}?{parsed.query}"
        return result

    def _paper_key(self, *, title: str, url: str, doi: str | None) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - title: str，默认=无默认值，说明：由调用方提供的业务参数。
          - url: str，默认=无默认值，说明：由调用方提供的业务参数。
          - doi: str | None，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if doi
          3. 变量赋值：normalized_url <- self._normalize_url(url)
          4. 条件判断：if normalized_url
          5. 变量赋值：normalized_title <- ''.join((ch for ch in title.lower().strip() if ch.isalnum()))
          6. 结果返回：return f'title:{normalized_title}'
        """


        if doi:
            return f"doi:{doi.strip().lower()}"
        normalized_url = self._normalize_url(url)
        if normalized_url:
            return f"url:{normalized_url}"
        normalized_title = "".join(ch for ch in title.lower().strip() if ch.isalnum())
        return f"title:{normalized_title}"

    def _align_outputs_by_claims(
        self,
        ranked: list[ReferenceCandidate],
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem],
        claim_evidence_map: list[dict],
    ) -> dict[str, object]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - ranked: list[ReferenceCandidate]，默认=无默认值，说明：排序后的候选结果。
          - summaries: list[ReferenceSummary]，默认=无默认值，说明：结构化摘要集合。
          - evidence: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
          - claim_evidence_map: list[dict]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, object]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. AnnAssign 语句
          3. 循环处理：for claim in claim_evidence_map
          4. 变量赋值：aligned_evidence <- [item for item in evidence if item.chunkId in used_evidence_ids]
          5. 变量赋值：used_paper_keys <- {self._paper_key(title=item.title, url=item.url, doi=item.doi) for item in aligned_evidence}
          6. 变量赋值：aligned_ranked <- [item for item in ranked if self._paper_key(title=item.title, url=item.url, doi=item.doi) in used_paper_keys]
        """


        used_evidence_ids: set[str] = set()
        for claim in claim_evidence_map:
            if not isinstance(claim, dict):
                continue
            evidence_ids = claim.get("evidenceIds", [])
            if not isinstance(evidence_ids, list):
                continue
            for evidence_id in evidence_ids:
                if isinstance(evidence_id, str) and evidence_id.strip():
                    used_evidence_ids.add(evidence_id.strip())

        aligned_evidence = [item for item in evidence if item.chunkId in used_evidence_ids]
        used_paper_keys = {
            self._paper_key(title=item.title, url=item.url, doi=item.doi)
            for item in aligned_evidence
        }
        aligned_ranked = [
            item
            for item in ranked
            if self._paper_key(title=item.title, url=item.url, doi=item.doi) in used_paper_keys
        ]
        aligned_summaries = [
            item
            for item in summaries
            if self._paper_key(title=item.title, url=item.url, doi=item.doi) in used_paper_keys
        ]

        return {
            "ranked": aligned_ranked,
            "summaries": aligned_summaries,
            "evidence": aligned_evidence,
            "stats": {
                "usedEvidenceIds": len(used_evidence_ids),
                "rankedBefore": len(ranked),
                "rankedAfter": len(aligned_ranked),
                "summariesBefore": len(summaries),
                "summariesAfter": len(aligned_summaries),
                "evidenceBefore": len(evidence),
                "evidenceAfter": len(aligned_evidence),
                "recompose": (
                    len(aligned_ranked) != len(ranked)
                    or len(aligned_summaries) != len(summaries)
                    or len(aligned_evidence) != len(evidence)
                ),
            },
        }

    def _persist_chunks(self, chunks: list[DocumentChunk]) -> int:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - chunks: list[DocumentChunk]，默认=无默认值，说明：文档分块结果集合。
        - 输出数据结构：int
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not self.settings.kb_enabled
          3. 结果返回：return self.kb_store.upsert_chunks(chunks)
        """


        if not self.settings.kb_enabled:
            return 0
        return self.kb_store.upsert_chunks(chunks)

    def _load_external_chunks(self, limit: int) -> list[DocumentChunk]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - limit: int，默认=无默认值，说明：数量上限控制参数。
        - 输出数据结构：list[DocumentChunk]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not self.settings.kb_enabled
          3. 结果返回：return self.kb_store.load_chunks(limit=max(1, limit))
        """


        if not self.settings.kb_enabled:
            return []
        return self.kb_store.load_chunks(limit=max(1, limit))

    @staticmethod
    def _merge_chunks(
        current_chunks: list[DocumentChunk], external_chunks: list[DocumentChunk]
    ) -> list[DocumentChunk]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - current_chunks: list[DocumentChunk]，默认=无默认值，说明：由调用方提供的业务参数。
          - external_chunks: list[DocumentChunk]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[DocumentChunk]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not external_chunks
          3. AnnAssign 语句
          4. 循环处理：for chunk in external_chunks
          5. 循环处理：for chunk in current_chunks
          6. 结果返回：return list(merged.values())
        """


        if not external_chunks:
            return current_chunks
        merged: dict[str, DocumentChunk] = {}
        for chunk in external_chunks:
            merged[chunk.chunkId] = chunk
        for chunk in current_chunks:
            merged[chunk.chunkId] = chunk
        return list(merged.values())

    def _embed_chunks(self, chunks: list[DocumentChunk]) -> int:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - chunks: list[DocumentChunk]，默认=无默认值，说明：文档分块结果集合。
        - 输出数据结构：int
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not self.settings.vector_retrieval_enabled
          3. 条件判断：if not self.embedding_client.is_enabled()
          4. 变量赋值：valid_chunks <- [chunk for chunk in chunks if chunk.text.strip()]
          5. 条件判断：if not valid_chunks
          6. 变量赋值：vectors <- self.embedding_client.embed_texts([chunk.text for chunk in valid_chunks])
        """


        if not self.settings.vector_retrieval_enabled:
            return 0
        if not self.embedding_client.is_enabled():
            raise RuntimeError(
                "Vector retrieval is enabled but embedding config is missing. "
                "Set QWEN_API_KEY and EMBEDDING_MODEL."
            )

        valid_chunks = [chunk for chunk in chunks if chunk.text.strip()]
        if not valid_chunks:
            return 0
        vectors = self.embedding_client.embed_texts([chunk.text for chunk in valid_chunks])
        return self.vector_store.upsert_chunk_vectors(chunks=valid_chunks, vectors=vectors)

    def _vector_search(
        self,
        query: str,
        queries: list[str] | None = None,
    ) -> list[EvidenceItem]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - query: str，默认=无默认值，说明：单条查询语句。
          - queries: list[str] | None，默认=None，说明：查询语句集合，用于批量检索。
        - 输出数据结构：list[EvidenceItem]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not self.settings.vector_retrieval_enabled
          3. 条件判断：if not self.embedding_client.is_enabled()
          4. 变量赋值：active_queries <- self._build_retrieval_queries(base_query=query, queries=queries)
          5. 条件判断：if not active_queries
          6. 变量赋值：vectors <- self.embedding_client.embed_texts(active_queries)
        """


        if not self.settings.vector_retrieval_enabled:
            return []
        if not self.embedding_client.is_enabled():
            raise RuntimeError(
                "Vector retrieval is enabled but embedding config is missing. "
                "Set QWEN_API_KEY and EMBEDDING_MODEL."
            )

        active_queries = self._build_retrieval_queries(base_query=query, queries=queries)
        if not active_queries:
            return []

        vectors = self.embedding_client.embed_texts(active_queries)
        per_query_limit = max(self.settings.vector_top_k, self.settings.rag_top_k)
        fused: dict[str, dict[str, object]] = {}

        for current_query, vector in zip(active_queries, vectors, strict=False):
            scored = self.vector_store.search(
                query=current_query,
                query_vector=vector,
                limit=per_query_limit,
            )
            for rank, item in enumerate(scored, start=1):
                if item.score <= 0:
                    continue
                entry = fused.get(item.chunkId)
                if entry is None:
                    entry = {
                        "item": item,
                        "score_sum": 0.0,
                        "max_score": 0.0,
                        "rrf": 0.0,
                        "hits": 0,
                        "best_query": current_query,
                        "best_query_score": item.score,
                    }
                    fused[item.chunkId] = entry
                entry["score_sum"] = float(entry["score_sum"]) + item.score
                entry["max_score"] = max(float(entry["max_score"]), item.score)
                entry["rrf"] = float(entry["rrf"]) + (1.0 / (self.settings.rag_rrf_k + rank))
                entry["hits"] = int(entry["hits"]) + 1
                if item.score > float(entry["best_query_score"]):
                    entry["best_query_score"] = item.score
                    entry["best_query"] = current_query
                    entry["item"] = item

        if not fused:
            return []

        max_sum = max(float(item["score_sum"]) for item in fused.values())
        max_peak = max(float(item["max_score"]) for item in fused.values())
        max_rrf = max(float(item["rrf"]) for item in fused.values())
        max_sum = max(max_sum, 1e-9)
        max_peak = max(max_peak, 1e-9)
        max_rrf = max(max_rrf, 1e-9)

        fused_items: list[EvidenceItem] = []
        method = "vector_multi" if len(active_queries) > 1 else "vector"
        for item in fused.values():
            best_item = item["item"]
            avg_score = float(item["score_sum"]) / max(1, int(item["hits"]))
            norm_peak = float(item["max_score"]) / max_peak
            norm_avg = avg_score / max_sum
            norm_rrf = float(item["rrf"]) / max_rrf
            fused_score = 0.6 * norm_peak + 0.25 * norm_avg + 0.15 * norm_rrf
            fused_items.append(
                best_item.model_copy(
                    update={
                        "query": str(item["best_query"]),
                        "score": round(fused_score, 4),
                        "retrievalMethod": method,
                    }
                )
            )

        fused_items.sort(key=lambda current: current.score, reverse=True)
        filtered = [item for item in fused_items if item.score >= self.settings.rag_min_score]
        return filtered[: max(1, self.settings.vector_top_k)]

    def _hybrid_rank(
        self,
        lexical: list[EvidenceItem],
        vector: list[EvidenceItem],
    ) -> list[EvidenceItem]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - lexical: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
          - vector: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[EvidenceItem]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 结果返回：return self.hybrid_ranker.merge(lexical=lexical, vector=vector)
        """


        return self.hybrid_ranker.merge(lexical=lexical, vector=vector)

    def _rerank_evidence(
        self,
        topic: str,
        query: str,
        evidence: list[EvidenceItem],
        enabled: bool = True,
    ) -> list[EvidenceItem]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - query: str，默认=无默认值，说明：单条查询语句。
          - evidence: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
          - enabled: bool，默认=True，说明：由调用方提供的业务参数。
        - 输出数据结构：list[EvidenceItem]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not enabled
          3. 结果返回：return self.evidence_reranker.rerank(topic=topic, query=query, evidence=evidence)
        """


        if not enabled:
            return evidence
        return self.evidence_reranker.rerank(topic=topic, query=query, evidence=evidence)

    @staticmethod
    def _validate_grounding(claims_total: int, grounded_claims: int) -> GroundingValidation:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - claims_total: int，默认=无默认值，说明：由调用方提供的业务参数。
          - grounded_claims: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：GroundingValidation
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 变量赋值：total <- max(0, claims_total)
          3. 变量赋值：grounded <- max(0, min(grounded_claims, total))
          4. 变量赋值：ungrounded <- max(0, total - grounded)
          5. 变量赋值：ratio <- round(grounded / total, 4) if total > 0 else 1.0
          6. 结果返回：return GroundingValidation(claimsTotal=total, groundedClaims=grounded, ungroundedClaims=ungrounded, groundedRatio=ratio)
        """


        total = max(0, claims_total)
        grounded = max(0, min(grounded_claims, total))
        ungrounded = max(0, total - grounded)
        ratio = round((grounded / total), 4) if total > 0 else 1.0
        return GroundingValidation(
            claimsTotal=total,
            groundedClaims=grounded,
            ungroundedClaims=ungrounded,
            groundedRatio=ratio,
        )

    def _react_decide_next_step(
        self,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        target_references: int,
        current_references: int,
        deficit: int,
        top_titles: list[str],
        current_search_depth: int,
        source_distribution: dict[str, int],
        relevance_ratio: float,
        grounding_signal: float,
    ) -> DecisionResult:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - language: str，默认=无默认值，说明：由调用方提供的业务参数。
          - current_queries: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - iteration: int，默认=无默认值，说明：当前循环/策略迭代轮次。
          - max_iterations: int，默认=无默认值，说明：允许的最大迭代轮次。
          - target_references: int，默认=无默认值，说明：由调用方提供的业务参数。
          - current_references: int，默认=无默认值，说明：由调用方提供的业务参数。
          - deficit: int，默认=无默认值，说明：由调用方提供的业务参数。
          - top_titles: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - current_search_depth: int，默认=无默认值，说明：由调用方提供的业务参数。
          - source_distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
          - relevance_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
          - grounding_signal: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：DecisionResult
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 结果返回：return self.decision_engine.decide_next_step(topic=topic, language=language, current_queries=current_queries, iteration=iteration, max_iterations=max_iterations, target_references=target_references, current_references=current_references, deficit=deficit, top_titles=top_titles, current_search_depth=current_search_depth, source_distribution=source_distribution, relevance_ratio=relevance_ratio, grounding_signal=grounding_signal)
        """


        return self.decision_engine.decide_next_step(
            topic=topic,
            language=language,
            current_queries=current_queries,
            iteration=iteration,
            max_iterations=max_iterations,
            target_references=target_references,
            current_references=current_references,
            deficit=deficit,
            top_titles=top_titles,
            current_search_depth=current_search_depth,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
            grounding_signal=grounding_signal,
        )

    def _react_decide_evidence_strategy(
        self,
        topic: str,
        query: str,
        iteration: int,
        retrieval_mode: str,
        lexical_count: int,
        vector_count: int,
        merged_count: int,
        avg_score: float,
        source_distribution: dict[str, int],
        relevance_ratio: float,
    ):
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - query: str，默认=无默认值，说明：单条查询语句。
          - iteration: int，默认=无默认值，说明：当前循环/策略迭代轮次。
          - retrieval_mode: str，默认=无默认值，说明：由调用方提供的业务参数。
          - lexical_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - vector_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - merged_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - avg_score: float，默认=无默认值，说明：由调用方提供的业务参数。
          - source_distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
          - relevance_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：未显式标注（通常为 Any 或 None）
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 结果返回：return self.decision_engine.decide_evidence_strategy(topic=topic, query=query, iteration=iteration, retrieval_mode=retrieval_mode, lexical_count=lexical_count, vector_count=vector_count, merged_count=merged_count, avg_score=avg_score, source_distribution=source_distribution, relevance_ratio=relevance_ratio)
        """


        return self.decision_engine.decide_evidence_strategy(
            topic=topic,
            query=query,
            iteration=iteration,
            retrieval_mode=retrieval_mode,
            lexical_count=lexical_count,
            vector_count=vector_count,
            merged_count=merged_count,
            avg_score=avg_score,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
        )

    def _grounding_hard_gate(
        self,
        report: str,
        claim_evidence_map: list[dict],
        evidence: list[EvidenceItem],
    ) -> dict[str, object]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - report: str，默认=无默认值，说明：由调用方提供的业务参数。
          - claim_evidence_map: list[dict]，默认=无默认值，说明：由调用方提供的业务参数。
          - evidence: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, object]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 变量赋值：result <- run_grounding_hard_gate(report=report, claim_evidence_map=claim_evidence_map, evidence=evidence, min_evidence_coverage_ratio=self.settings.grounding_min_evidence_coverage_ratio, require_evidence_tag=self.settings.grounding_require_evidence_tag)
          3. 结果返回：return {'hardPass': result.hard_pass, 'claimsTotal': result.claims_total, 'groundedClaims': result.grounded_claims, 'ungroundedClaims': result.ungrounded_claims, 'groundedRatio': result.grounded_ratio, 'invalidEvidenceLinks': result.invalid_evidence_links, 'reportClaimLines': result.report_claim_lines, 'reportClaimLinesWithoutEvidenceTag': result.report_claim_lines_without_evidence_tag, 'evidenceCoverageRatio': result.evidence_coverage_ratio, 'violations': result.violations, 'claimEvidenceMap': result.filtered_claim_evidence_map}
        """


        result = run_grounding_hard_gate(
            report=report,
            claim_evidence_map=claim_evidence_map,
            evidence=evidence,
            min_evidence_coverage_ratio=self.settings.grounding_min_evidence_coverage_ratio,
            require_evidence_tag=self.settings.grounding_require_evidence_tag,
        )
        return {
            "hardPass": result.hard_pass,
            "claimsTotal": result.claims_total,
            "groundedClaims": result.grounded_claims,
            "ungroundedClaims": result.ungrounded_claims,
            "groundedRatio": result.grounded_ratio,
            "invalidEvidenceLinks": result.invalid_evidence_links,
            "reportClaimLines": result.report_claim_lines,
            "reportClaimLinesWithoutEvidenceTag": result.report_claim_lines_without_evidence_tag,
            "evidenceCoverageRatio": result.evidence_coverage_ratio,
            "violations": result.violations,
            "claimEvidenceMap": result.filtered_claim_evidence_map,
        }

    def _execute_tool(
        self,
        *,
        trace_steps: list[RunTraceStep],
        tool_name: str,
        step: str,
        kwargs: dict,
        input_summary: str,
        output_summarizer,
        state: dict[str, int | float | str | bool],
    ):
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - trace_steps: list[RunTraceStep]，默认=无默认值，说明：由调用方提供的业务参数。
          - tool_name: str，默认=无默认值，说明：由调用方提供的业务参数。
          - step: str，默认=无默认值，说明：由调用方提供的业务参数。
          - kwargs: dict，默认=无默认值，说明：由调用方提供的业务参数。
          - input_summary: str，默认=无默认值，说明：由调用方提供的业务参数。
          - output_summarizer: Any，默认=无默认值，说明：由调用方提供的业务参数。
          - state: dict[str, int | float | str | bool]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：未显式标注（通常为 Any 或 None）
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 异常处理：try/except 分支控制
        """


        try:
            result, record = self.registry.execute(
                tool_name,
                step=step,
                input_summary=input_summary,
                state=state,
                kwargs=kwargs,
                output_summarizer=output_summarizer,
            )
            trace_steps.append(self._to_run_trace_step(record))
            return result
        except ToolExecutionError as exc:
            trace_steps.append(self._to_run_trace_step(exc.record))
            raise

    def _execute_declarative_plan(
        self,
        *,
        trace_steps: list[RunTraceStep],
        plan: list[ToolPlanStep],
        context: dict[str, object] | None = None,
    ) -> dict[str, object]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - trace_steps: list[RunTraceStep]，默认=无默认值，说明：由调用方提供的业务参数。
          - plan: list[ToolPlanStep]，默认=无默认值，说明：由调用方提供的业务参数。
          - context: dict[str, object] | None，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, object]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 变量赋值：(runtime, records) <- self.registry.run_plan(plan=plan, context=context)
          3. 循环处理：for record in records
          4. 结果返回：return runtime
        """


        runtime, records = self.registry.run_plan(plan=plan, context=context)
        for record in records:
            trace_steps.append(self._to_run_trace_step(record))
        return runtime

    def _execute_tool_with_retries(
        self,
        *,
        trace_steps: list[RunTraceStep],
        tool_name: str,
        step: str,
        kwargs: dict,
        input_summary: str,
        output_summarizer,
        state: dict[str, int | float | str | bool],
        retry_stage: str,
        max_retries: int,
        fallback_on_failure: Callable[[ToolExecutionError], object] | None = None,
        fallback_summary: str | None = None,
    ):
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - trace_steps: list[RunTraceStep]，默认=无默认值，说明：由调用方提供的业务参数。
          - tool_name: str，默认=无默认值，说明：由调用方提供的业务参数。
          - step: str，默认=无默认值，说明：由调用方提供的业务参数。
          - kwargs: dict，默认=无默认值，说明：由调用方提供的业务参数。
          - input_summary: str，默认=无默认值，说明：由调用方提供的业务参数。
          - output_summarizer: Any，默认=无默认值，说明：由调用方提供的业务参数。
          - state: dict[str, int | float | str | bool]，默认=无默认值，说明：由调用方提供的业务参数。
          - retry_stage: str，默认=无默认值，说明：由调用方提供的业务参数。
          - max_retries: int，默认=无默认值，说明：由调用方提供的业务参数。
          - fallback_on_failure: Callable[[ToolExecutionError], object] | None，默认=无默认值，说明：由调用方提供的业务参数。
          - fallback_summary: str | None，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：未显式标注（通常为 Any 或 None）
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 变量赋值：total_attempts <- max(1, max_retries + 1)
          3. 循环处理：for attempt in range(1, total_attempts + 1)
          4. Raise 语句
        """


        total_attempts = max(1, max_retries + 1)
        for attempt in range(1, total_attempts + 1):
            try:
                result, record = self.registry.execute(
                    tool_name,
                    step=step,
                    input_summary=input_summary,
                    state={**state, "attempt": attempt, "maxAttempts": total_attempts},
                    kwargs=kwargs,
                    output_summarizer=output_summarizer,
                )
                trace_steps.append(self._to_run_trace_step(record))
                if attempt > 1:
                    trace_steps.append(
                        RunTraceStep(
                            step=f"Observation: recovered stage '{retry_stage}' after retry",
                            tool="stage_recovery",
                            status="success",
                            durationMs=0,
                            inputSummary=f"tool={tool_name}, attempts={attempt}/{total_attempts}",
                            outputSummary="Recovered by retry policy.",
                            error=None,
                            state={
                                "stage": retry_stage,
                                "tool": tool_name,
                                "attemptsUsed": attempt,
                                "maxAttempts": total_attempts,
                            },
                        )
                    )
                return result
            except ToolExecutionError as exc:
                if attempt < total_attempts:
                    trace_steps.append(
                        RunTraceStep(
                            step=f"Observation: retry stage '{retry_stage}' after tool failure",
                            tool="stage_retry",
                            status="success",
                            durationMs=0,
                            inputSummary=f"tool={tool_name}, attempt={attempt}/{total_attempts}",
                            outputSummary=f"Retrying due to: {exc.record.error}",
                            error=None,
                            state={
                                "stage": retry_stage,
                                "tool": tool_name,
                                "attempt": attempt,
                                "maxAttempts": total_attempts,
                            },
                        )
                    )
                    continue

                if fallback_on_failure is not None:
                    fallback_result = fallback_on_failure(exc)
                    trace_steps.append(
                        RunTraceStep(
                            step=step,
                            tool=tool_name,
                            status="success",
                            durationMs=0,
                            inputSummary=input_summary,
                            outputSummary=fallback_summary or "Fallback recovery applied.",
                            error=None,
                            state={
                                **state,
                                "attempt": attempt,
                                "maxAttempts": total_attempts,
                                "fallback": True,
                            },
                        )
                    )
                    trace_steps.append(
                        RunTraceStep(
                            step=f"Observation: recovered stage '{retry_stage}' by fallback",
                            tool="stage_recovery",
                            status="success",
                            durationMs=0,
                            inputSummary=f"tool={tool_name}, attempts={attempt}/{total_attempts}",
                            outputSummary=fallback_summary or "Fallback recovery applied.",
                            error=None,
                            state={
                                "stage": retry_stage,
                                "tool": tool_name,
                                "attemptsUsed": attempt,
                                "maxAttempts": total_attempts,
                                "fallback": True,
                            },
                        )
                    )
                    return fallback_result

                trace_steps.append(self._to_run_trace_step(exc.record))
                raise

        raise RuntimeError("Unreachable retry state.")

    def _trace_state_transition(
        self,
        *,
        trace_steps: list[RunTraceStep],
        from_stage: str,
        to_stage: str,
        reason: str,
        state: dict[str, int | float | str | bool] | None = None,
    ) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - trace_steps: list[RunTraceStep]，默认=无默认值，说明：由调用方提供的业务参数。
          - from_stage: str，默认=无默认值，说明：由调用方提供的业务参数。
          - to_stage: str，默认=无默认值，说明：由调用方提供的业务参数。
          - reason: str，默认=无默认值，说明：由调用方提供的业务参数。
          - state: dict[str, int | float | str | bool] | None，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not self.settings.agent_state_trace_enabled
          3. 表达式执行：trace_steps.append(RunTraceStep(step=f'State transition: {from_stage} -> {to_stage}', tool='agent_state', status='success', durationMs=0, inputSummary=reason, outputSummary=f'currentStage={to_stage}', error=None, state={'from': from_stage, 'to': to_stage, **(state or {})}))
        """


        if not self.settings.agent_state_trace_enabled:
            return
        trace_steps.append(
            RunTraceStep(
                step=f"State transition: {from_stage} -> {to_stage}",
                tool="agent_state",
                status="success",
                durationMs=0,
                inputSummary=reason,
                outputSummary=f"currentStage={to_stage}",
                error=None,
                state={
                    "from": from_stage,
                    "to": to_stage,
                    **(state or {}),
                },
            )
        )

    @staticmethod
    def _fallback_documents_from_candidates(
        candidates: list[ReferenceCandidate],
    ) -> list[FetchedDocument]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - candidates: list[ReferenceCandidate]，默认=无默认值，说明：候选文献集合，待过滤和排序。
        - 输出数据结构：list[FetchedDocument]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. AnnAssign 语句
          3. 循环处理：for (index, item) in enumerate(candidates)
          4. 结果返回：return documents
        """


        documents: list[FetchedDocument] = []
        for index, item in enumerate(candidates):
            content = str(item.abstract or "").strip()
            if not content:
                content = f"{item.title}. Content unavailable in source metadata."
            documents.append(
                FetchedDocument(
                    paperId=f"fallback-{index}",
                    title=item.title,
                    url=item.url,
                    doi=item.doi,
                    year=item.year,
                    source=item.source,
                    content=content,
                    contentSource="fallback",
                    contentLength=len(content),
                )
            )
        return documents

    @staticmethod
    def _to_run_trace_step(record: ToolExecutionRecord) -> RunTraceStep:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - record: ToolExecutionRecord，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：RunTraceStep
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 结果返回：return RunTraceStep(step=record.step, tool=record.tool, status='success' if record.status == 'success' else 'failed', durationMs=record.duration_ms, inputSummary=record.input_summary, outputSummary=record.output_summary, error=record.error, state=record.state or {})
        """


        return RunTraceStep(
            step=record.step,
            tool=record.tool,
            status="success" if record.status == "success" else "failed",
            durationMs=record.duration_ms,
            inputSummary=record.input_summary,
            outputSummary=record.output_summary,
            error=record.error,
            state=record.state or {},
        )

    def _build_run_trace(self, steps: list[RunTraceStep], started: float) -> RunTrace | None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - steps: list[RunTraceStep]，默认=无默认值，说明：由调用方提供的业务参数。
          - started: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：RunTrace | None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 条件判断：if not self.settings.enable_run_trace
          3. 变量赋值：total_duration_ms <- int((perf_counter() - started) * 1000)
          4. 结果返回：return RunTrace(mode=self.settings.agent_mode, totalDurationMs=total_duration_ms, steps=steps)
        """


        if not self.settings.enable_run_trace:
            return None
        total_duration_ms = int((perf_counter() - started) * 1000)
        return RunTrace(
            mode=self.settings.agent_mode,
            totalDurationMs=total_duration_ms,
            steps=steps,
        )

    def _build_strategy_audit(
        self,
        *,
        retrieval_stop_reason: str,
        retrieval_iterations: int,
        retrieval_records: list[StrategyDecisionRecord],
        evidence_records: list[StrategyDecisionRecord],
    ) -> StrategyAudit:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - retrieval_stop_reason: str，默认=无默认值，说明：由调用方提供的业务参数。
          - retrieval_iterations: int，默认=无默认值，说明：由调用方提供的业务参数。
          - retrieval_records: list[StrategyDecisionRecord]，默认=无默认值，说明：由调用方提供的业务参数。
          - evidence_records: list[StrategyDecisionRecord]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：StrategyAudit
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 结果返回：return StrategyAudit(deciderMode=self.settings.react_decider_mode, retrievalStopReason=retrieval_stop_reason, retrievalIterations=max(1, retrieval_iterations), retrieval=retrieval_records, evidence=evidence_records)
        """


        return StrategyAudit(
            deciderMode=self.settings.react_decider_mode,
            retrievalStopReason=retrieval_stop_reason,
            retrievalIterations=max(1, retrieval_iterations),
            retrieval=retrieval_records,
            evidence=evidence_records,
        )

    def get_tool_metrics(self) -> dict[str, dict[str, int | float]]:
        """
        函数说明：
        - 作用：编排函数，负责衔接工具调用与状态推进。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：dict[str, dict[str, int | float]]
        - 执行步骤：
          1. 表达式执行：'Method "get_tool_metrics" of class "AgentOrchestrator".'
          2. 结果返回：return self.registry.snapshot_metrics()
        """


        return self.registry.snapshot_metrics()

    def reset_tool_metrics(self) -> None:
        """
        函数说明：
        - 作用：编排函数，负责衔接工具调用与状态推进。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Method "reset_tool_metrics" of class "AgentOrchestrator".'
          2. 表达式执行：self.registry.reset_metrics()
        """


        self.registry.reset_metrics()

    @staticmethod
    def _build_failed_response(
        *,
        task_id: str,
        message: str,
        strategy_audit: StrategyAudit | None,
        memory: MemorySummary | None,
        run_trace: RunTrace | None,
    ) -> GenerateResponse:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - task_id: str，默认=无默认值，说明：由调用方提供的业务参数。
          - message: str，默认=无默认值，说明：由调用方提供的业务参数。
          - strategy_audit: StrategyAudit | None，默认=无默认值，说明：由调用方提供的业务参数。
          - memory: MemorySummary | None，默认=无默认值，说明：由调用方提供的业务参数。
          - run_trace: RunTrace | None，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：GenerateResponse
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/pipeline.py".'
          2. 结果返回：return GenerateResponse(taskId=task_id, status='failed', report='', references=[], referenceCount=0, tokenUsage=0, message=message, referenceValidation=None, memory=memory, strategyAudit=strategy_audit, runTrace=run_trace)
        """


        return GenerateResponse(
            taskId=task_id,
            status="failed",
            report="",
            references=[],
            referenceCount=0,
            tokenUsage=0,
            message=message,
            referenceValidation=None,
            memory=memory,
            strategyAudit=strategy_audit,
            runTrace=run_trace,
        )
