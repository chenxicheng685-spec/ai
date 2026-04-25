from time import perf_counter
from urllib.parse import urlparse

from app.core.config import get_settings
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
    GenerateRequest,
    GenerateResponse,
    GroundingValidation,
    ReferenceCandidate,
    ReferenceItem,
    ReferenceSummary,
    RunTrace,
    RunTraceStep,
)
from app.services.dedup import rank_and_dedup
from app.services.quality_gate import QualityGate
from app.services.reference_validator import validate_references
from app.tools.fetch_tool import FetchTool
from app.tools.registry import ToolExecutionError, ToolExecutionRecord, ToolRegistry
from app.tools.search_tool import SearchTool
from app.tools.search_utils import matches_domain_constraint, matches_topic_anchors
from app.tools.summarize_tool import SummarizeTool
from app.tools.write_tool import WriteTool


class AgentOrchestrator:
    """Tool-registry pipeline with ReAct-style iterative retrieval."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.planner = QueryPlanner()
        self.decision_engine = ReactDecisionEngine()
        self.search_tool = SearchTool()
        self.fetch_tool = FetchTool()
        self.chunker = Chunker()
        self.kb_store = KnowledgeBaseStore(self.settings.kb_storage_path)
        self.evidence_retriever = EvidenceRetriever()
        self.embedding_client = EmbeddingClient()
        self.vector_store = QdrantVectorStore()
        self.hybrid_ranker = HybridRanker()
        self.quality_gate = QualityGate()
        self.summarize_tool = SummarizeTool()
        self.write_tool = WriteTool()
        self.registry = ToolRegistry()
        self._register_tools()

    def run(self, payload: GenerateRequest) -> GenerateResponse:
        started = perf_counter()
        trace_steps: list[RunTraceStep] = []
        target_refs = max(1, min(payload.maxReferences, self.settings.react_min_references))
        max_iterations = max(1, self.settings.react_max_iterations)

        try:
            iteration = 1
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

            all_candidates = []
            ranked = []

            while iteration <= max_iterations:
                candidates = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="search_literature",
                    step="Action: retrieve candidate references",
                    kwargs={"queries": queries, "depth": payload.searchDepth},
                    input_summary=f"queries={len(queries)}, depth={payload.searchDepth}",
                    output_summarizer=lambda items: f"{len(items)} candidates retrieved.",
                    state={
                        "iteration": iteration,
                        "queryCount": len(queries),
                        "targetReferences": target_refs,
                    },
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

                ranked = self._execute_tool(
                    trace_steps=trace_steps,
                    tool_name="topic_filter",
                    step="Thought: enforce topical relevance anchors",
                    kwargs={
                        "topic": payload.topic,
                        "ranked_raw": ranked_raw,
                        "max_references": payload.maxReferences,
                    },
                    input_summary=f"topic='{payload.topic}', ranked={len(ranked_raw)}",
                    output_summarizer=lambda items: f"{len(items)} candidates kept after topic filter.",
                    state={
                        "iteration": iteration,
                        "rankedRaw": len(ranked_raw),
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

                should_call_decider = self.settings.react_force_decider or (
                    (not coverage["enough"]) and iteration < max_iterations
                )
                if not should_call_decider:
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
                    },
                    input_summary=(
                        f"queries={len(queries)}, iteration={iteration}, "
                        f"current={len(ranked)}, target={target_refs}, deficit={coverage['deficit']}"
                    ),
                    output_summarizer=(
                        lambda result: (
                            f"decision={result.decision}, source={result.source}, "
                            f"queries={len(result.refined_queries)}"
                        )
                    ),
                    state={
                        "iteration": iteration,
                        "deficit": int(coverage["deficit"]),
                        "targetReferences": target_refs,
                        "currentReferences": len(ranked),
                        "forced": self.settings.react_force_decider,
                    },
                )
                if decision.decision == "stop":
                    break
                if iteration >= max_iterations:
                    break
                queries = decision.refined_queries
                iteration += 1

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

            fetched_documents = self._execute_tool(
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
                kwargs={"query": payload.topic, "chunks": retrieval_chunks},
                input_summary=f"query='{payload.topic}', chunks={len(retrieval_chunks)}",
                output_summarizer=lambda items: f"{len(items)} evidence chunks selected.",
                state={
                    "selectedReferences": len(ranked),
                    "chunkCount": len(retrieval_chunks),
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
                        kwargs={"query": payload.topic},
                        input_summary=(
                            f"query='{payload.topic}', topK="
                            f"{max(self.settings.vector_top_k, self.settings.rag_top_k)}"
                        ),
                        output_summarizer=lambda items: f"{len(items)} vector evidence chunks selected.",
                        state={
                            "selectedReferences": len(ranked),
                            "chunkCount": len(chunks),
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

            report = self._execute_tool(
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
                report = self._execute_tool(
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
                )
                report_text = str(report.get("report", ""))
                claim_evidence_map = report.get("claimEvidenceMap", [])
                claims_total = int(report.get("claimsTotal", 0))
                grounded_claims = int(report.get("groundedClaims", 0))

            grounding_validation = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="validate_grounding",
                step="Observation: validate claim-to-evidence grounding quality",
                kwargs={
                    "claims_total": claims_total,
                    "grounded_claims": grounded_claims,
                },
                input_summary=f"claimsTotal={claims_total}, groundedClaims={grounded_claims}",
                output_summarizer=(
                    lambda result: (
                        f"grounded={result.groundedClaims}/{result.claimsTotal}, "
                        f"ratio={result.groundedRatio}"
                    )
                ),
                state={
                    "iterationsUsed": iteration,
                    "selectedReferences": len(ranked),
                    "evidenceCount": len(evidence),
                },
            )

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

            reference_validation = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="validate_references",
                step="Observation: validate DOI/URL quality",
                kwargs={"references": references},
                input_summary=f"references={len(references)}",
                output_summarizer=(
                    lambda result: (
                        f"validUrl={result.validUrlCount}, "
                        f"validDoi={result.validDoiCount}, "
                        f"invalid={result.invalidReferenceCount}"
                    )
                ),
                state={
                    "selectedReferences": len(references),
                    "iterationsUsed": iteration,
                },
            )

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
                runTrace=self._build_run_trace(trace_steps, started),
            )
        except ToolExecutionError as exc:
            return self._build_failed_response(
                task_id=payload.taskId,
                message=str(exc),
                run_trace=self._build_run_trace(trace_steps, started),
            )

    @staticmethod
    def _estimate_token_usage(report: str, reference_count: int) -> int:
        return max(200, len(report) // 4 + reference_count * 80)

    @staticmethod
    def _summarize_fetch_result(items: list) -> str:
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

    def _register_tools(self) -> None:
        self.registry.register("plan_queries", self.planner.plan)
        self.registry.register("search_literature", self.search_tool.search)
        self.registry.register("rank_and_dedup", rank_and_dedup)
        self.registry.register("topic_filter", self._apply_topic_filter)
        self.registry.register("assess_coverage", self._assess_coverage)
        self.registry.register("react_decide_next_step", self._react_decide_next_step)
        self.registry.register("summarize_papers", self.summarize_tool.batch_summarize)
        self.registry.register("fetch_content", self.fetch_tool.fetch)
        self.registry.register("chunk_documents", self.chunker.chunk_documents)
        self.registry.register("persist_chunks", self._persist_chunks)
        self.registry.register("load_external_chunks", self._load_external_chunks)
        self.registry.register("merge_chunks", self._merge_chunks)
        self.registry.register("retrieve_evidence", self.evidence_retriever.retrieve)
        self.registry.register("embed_chunks", self._embed_chunks)
        self.registry.register("vector_search", self._vector_search)
        self.registry.register("hybrid_rank", self._hybrid_rank)
        self.registry.register("quality_gate", self._apply_quality_gate)
        self.registry.register("align_outputs_by_claims", self._align_outputs_by_claims)
        self.registry.register("write_report", self.write_tool.write)
        self.registry.register("validate_references", validate_references)
        self.registry.register("validate_grounding", self._validate_grounding)

    def _apply_topic_filter(self, topic: str, ranked_raw: list, max_references: int) -> list:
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
        deficit = max(0, target - current_count)
        return {"enough": deficit == 0, "deficit": deficit}

    def _apply_quality_gate(
        self,
        topic: str,
        ranked: list[ReferenceCandidate],
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem],
    ) -> dict[str, object]:
        return self.quality_gate.apply(
            topic=topic,
            ranked=ranked,
            summaries=summaries,
            evidence=evidence,
        )

    @staticmethod
    def _normalize_url(url: str) -> str:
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
        if not self.settings.kb_enabled:
            return 0
        return self.kb_store.upsert_chunks(chunks)

    def _load_external_chunks(self, limit: int) -> list[DocumentChunk]:
        if not self.settings.kb_enabled:
            return []
        return self.kb_store.load_chunks(limit=max(1, limit))

    @staticmethod
    def _merge_chunks(
        current_chunks: list[DocumentChunk], external_chunks: list[DocumentChunk]
    ) -> list[DocumentChunk]:
        if not external_chunks:
            return current_chunks
        merged: dict[str, DocumentChunk] = {}
        for chunk in external_chunks:
            merged[chunk.chunkId] = chunk
        for chunk in current_chunks:
            merged[chunk.chunkId] = chunk
        return list(merged.values())

    def _embed_chunks(self, chunks: list[DocumentChunk]) -> int:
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

    def _vector_search(self, query: str) -> list[EvidenceItem]:
        if not self.settings.vector_retrieval_enabled:
            return []
        if not self.embedding_client.is_enabled():
            raise RuntimeError(
                "Vector retrieval is enabled but embedding config is missing. "
                "Set QWEN_API_KEY and EMBEDDING_MODEL."
            )

        query_vector = self.embedding_client.embed_query(query)
        evidence = self.vector_store.search(
            query=query,
            query_vector=query_vector,
            limit=max(self.settings.vector_top_k, self.settings.rag_top_k),
        )
        filtered = [item for item in evidence if item.score >= self.settings.rag_min_score]
        return filtered[: max(1, self.settings.vector_top_k)]

    def _hybrid_rank(
        self,
        lexical: list[EvidenceItem],
        vector: list[EvidenceItem],
    ) -> list[EvidenceItem]:
        return self.hybrid_ranker.merge(lexical=lexical, vector=vector)

    @staticmethod
    def _validate_grounding(claims_total: int, grounded_claims: int) -> GroundingValidation:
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
    ) -> DecisionResult:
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
        )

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

    @staticmethod
    def _to_run_trace_step(record: ToolExecutionRecord) -> RunTraceStep:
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
        if not self.settings.enable_run_trace:
            return None
        total_duration_ms = int((perf_counter() - started) * 1000)
        return RunTrace(
            mode=self.settings.agent_mode,
            totalDurationMs=total_duration_ms,
            steps=steps,
        )

    @staticmethod
    def _build_failed_response(
        *,
        task_id: str,
        message: str,
        run_trace: RunTrace | None,
    ) -> GenerateResponse:
        return GenerateResponse(
            taskId=task_id,
            status="failed",
            report="",
            references=[],
            referenceCount=0,
            tokenUsage=0,
            message=message,
            referenceValidation=None,
            runTrace=run_trace,
        )
