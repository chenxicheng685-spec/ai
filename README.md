# LitAgent Python Service (Week 1 MVP)

## Quick Start

1. Create virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Copy env template:

```bash
copy .env.example .env
```

3. Run service:

```bash
uvicorn app.main:app --reload --port 8000
```

4. Check health:

```bash
curl http://127.0.0.1:8000/health
```

## MCP / Skill Access Layer

Phase-5 capability decoupling is now available.

- `GET /mcp/tools`: list reusable skills (name/description/input keys)
- `POST /mcp/call`: call one skill directly through a unified MCP-style adapter
- `GET /mcp/resources`: list MCP resources
- `POST /mcp/resources/read`: read one MCP resource by `uri`
- `POST /mcp/rpc`: unified JSON-RPC style entry (`tools/list`, `tools/call`, `resources/list`, `resources/read`)

Core reusable skills:
- `plan.query_decomposition`
- `retrieve.search_literature`
- `rank.dedup_references`
- `rank.rerank_candidates`
- `retrieve.evidence_chunks`
- `fetch.reference_content`
- `compose.summarize_papers`
- `compose.write_report`
- `quality.output_gate`
- `validate.grounding_hard_gate`
- `validate.references`
- `agent.generate_report` (single-agent end-to-end entry)

Example:

```json
POST /mcp/call
{
  "tool": "validate.references",
  "arguments": {
    "references": [
      {
        "title": "Paper A",
        "url": "https://example.org/paper-a",
        "doi": null,
        "year": 2024,
        "source": "mock"
      }
    ]
  }
}
```

Resource examples:
- `resource://skills/catalog`
- `resource://kb/stats`
- `resource://tools/metrics`
- `resource://memory/stats`
- `resource://agent/capabilities`

## Memory Module (Episodic)

- `GET /memory/stats`: inspect memory storage status
- `GET /memory/recall`: preview recalled memories and query hints
- `POST /generate` supports memory controls:
  - `useMemory` (default: `true`)
  - `writeMemory` (default: `true`)
  - `memoryNamespace` (default: `global`)

Response includes `memory`:
- `recalledCount`
- `writtenCount`
- `queryHintCount`
- `recalled` (top recalled memory items)

## Tool Contract / Registry v2

- Unified tool contract model: `app/tools/contract.py`
  - `ToolContract` (name/input keys/tags/timeout metadata)
  - `ToolPlanStep` (declarative scheduling step)
- Registry v2: `app/tools/registry.py`
  - contract-aware execution
  - declarative `run_plan(...)` execution
  - built-in metrics (calls/success/failure/latency/hit ratio/error ratio)
- Metrics APIs:
  - `GET /tools/metrics`
  - `POST /tools/metrics/reset`

## External Knowledge Base (Persistent RAG)

You can ingest your own external materials and let `/generate` retrieve from them.

1. Ingest documents (Swagger or HTTP):

```json
POST /kb/ingest
{
  "documents": [
    {
      "title": "Hospital Guideline on AI-assisted Triage",
      "content": "Long text content here ...",
      "url": "https://example.org/guideline/triage-ai",
      "source": "external"
    }
  ]
}
```

2. Check KB status:

```bash
curl http://127.0.0.1:8000/kb/stats
```

3. Generate with external KB enabled (default):
- `useExternalKnowledge=true` in `POST /generate`.
- `runTrace` now includes: `persist_chunks`, `load_external_chunks`, `merge_chunks`.
- When vector retrieval is enabled, `runTrace` additionally includes:
  `embed_chunks`, `vector_search`, `hybrid_rank`.

## Generate API

`POST /generate`

Request:

```json
{
  "taskId": "task-001",
  "topic": "大语言模型在医疗诊断中的应用",
  "language": "zh",
  "maxReferences": 20,
  "searchDepth": 10
}
```

Response fields:
- `status`: `success` or `failed`
- `report`: Markdown review text
- `references`: selected references
- `evidence`: retrieved grounding chunks used by RAG retriever
- `claimEvidenceMap`: claim-to-evidence links for auditability
- `groundingValidation`: grounding coverage metrics (`claimsTotal`, `groundedClaims`, `groundedRatio`)
- `strategyAudit`: structured decider audit trail (retrieval/evidence decisions, reason/source/confidence, stop reason)
- `tokenUsage`: coarse token estimate for telemetry
- `referenceValidation`: post-check summary for DOI/URL validity
- `runTrace`: ReAct-style execution trace (step/tool/status/duration/input/output)

Encoding note:
- API responses are explicitly returned as `application/json; charset=utf-8`.
- On Windows PowerShell, use `Get-Content -Encoding utf8 <file>` to view downloaded JSON files.

## Regression Evaluation Suite

The project now includes a deterministic regression dataset and runner for repeatable quality checks.

1. Dataset:
- `data/eval/regression_cases.json` (fixed multi-topic benchmark set)

2. Run deterministic regression:

```bash
python -m app.eval.run_regression
```

3. Run partial suite (faster smoke):

```bash
python -m app.eval.run_regression --max-cases 5
```

4. Output report:
- Default output: `data/eval/reports/regression_latest.json`
- Summary fields include:
  - `passRate`
  - `avgGroundedRatio`
  - `avgRelevanceRatio`
  - `alignedReferenceRate`
- A non-zero exit code indicates at least one failed case.

## RAG Retrieval Benchmark (Recall@K / MRR@K / nDCG@K)

The project now includes a deterministic retrieval benchmark focused on strict RAG retrieval quality metrics.

1. Dataset:
- `data/eval/retrieval_cases.json` (query + relevant paper IDs + thresholds)

2. Run retrieval benchmark:

```bash
python -m app.eval.run_retrieval_eval
```

3. Run partial benchmark:

```bash
python -m app.eval.run_retrieval_eval --max-cases 5
```

4. Output report:
- Default output: `data/eval/reports/retrieval_latest.json`
- Summary fields include:
  - `avgRecallAtK`
  - `avgMRRAtK`
  - `avgNDCGAtK`
  - `avgPrecisionAtK`
  - `hitRateAtK`

5. Exit behavior:
- Non-zero exit code indicates at least one failed retrieval case.

## CI Gate (Tests + Regression)

The repository now includes a CI workflow that blocks merges when quality checks fail:
- Workflow file: `.github/workflows/ci-gate.yml`
- Gate steps:
  - `python -m pytest -q`
  - `python -m app.eval.run_regression --output data/eval/reports/regression_ci.json`
  - `python -m app.eval.run_retrieval_eval --output data/eval/reports/retrieval_ci.json`

Local equivalent (PowerShell):

```bash
.\scripts\ci_gate.ps1
```

Recommended branch protection:
- Require status check: `CI Gate / test-and-regression`
- Require pull request before merge

## Notes

- Search is now provider-based (`mock`, `arxiv`, `hybrid`) configured by `.env`.
- Default `SEARCH_MODE=mock` keeps local tests deterministic.
- To enable real retrieval, set `SEARCH_MODE=arxiv` or `SEARCH_MODE=hybrid`.
- If arXiv query fails/returns empty, `SEARCH_FALLBACK_TO_MOCK=true` uses mock corpus as fallback.
- Quality filters are enabled by default:
  - `SEARCH_MIN_SCORE`: minimum relevance score per candidate
  - `TOPIC_FILTER_MIN_KEEP`: minimum topical references before strict topic-only mode is applied
  - `ENABLE_DOMAIN_CONSTRAINT_FILTER`: apply domain-aware filtering (e.g., medical topics prefer medical papers)
  - `DOMAIN_CONSTRAINT_MIN_KEEP`: minimum domain-matched references before strict domain-only mode
  - `QUALITY_GATE_ENABLED`: enforce post-retrieval quality gate before report writing
  - `QUALITY_MIN_EVIDENCE_SCORE`: minimum evidence score to pass quality gate
  - `QUALITY_MIN_REFERENCES_KEEP`: minimum references kept after quality filtering
  - `QUALITY_MIN_EVIDENCE_KEEP`: minimum evidence kept when fallback is triggered
  - `GROUNDING_HARD_GATE_ENABLED`: block response when claim-evidence binding fails
  - `GROUNDING_MIN_EVIDENCE_COVERAGE_RATIO`: minimum used-evidence coverage for hard gate
  - `GROUNDING_REQUIRE_EVIDENCE_TAG`: enforce `[E*]` evidence tags on claim lines
  - `CLAIM_MATCH_STRICT_PAPER`: strict claim-evidence binding by same paper key (doi/url/title)
  - `CLAIM_MATCH_MIN_SCORE`: minimum evidence score for strict binding
  - `CLAIM_MATCH_FUZZY_MIN_SCORE`: fuzzy binding threshold (used only when strict mode is disabled)
  - `CLAIM_MATCH_MIN_TOKEN_OVERLAP_RATIO`: minimum token overlap ratio for fuzzy binding
- Full-text-first RAG grounding:
  - `FETCH_FULLTEXT_ENABLED`: enable正文抓取（`true` = full-text first, abstract fallback）
  - `FETCH_TIMEOUT_SECONDS`: single fetch timeout
  - `FETCH_MIN_FULLTEXT_CHARS`: min chars to accept as正文
  - `FETCH_MAX_CHARS`: truncate long正文 for stable chunking
  - `FETCH_USER_AGENT`: user-agent for HTML fetch
  - `FETCH_HTML_USE_TRAFILATURA`: use `trafilatura` as HTML正文抽取优先路径（失败自动回退内置抽取）
  - `FETCH_PDF_ENABLED`: enable PDF正文抓取
  - `FETCH_PDF_MAX_PAGES`: max pages parsed from one PDF
  - `FETCH_PDF_MAX_BYTES`: max PDF bytes fetched per file
  - `RAG_CHUNK_MAX_CHARS`: max characters per chunk
  - `RAG_CHUNK_OVERLAP_CHARS`: overlap size between neighboring chunks
  - `RAG_TOP_K`: max evidence chunks returned per request
  - `RAG_PER_PAPER_LIMIT`: max evidence chunks per paper
  - `RAG_MIN_SCORE`: minimum retrieval score for evidence selection
  - `RAG_MULTI_QUERY_ENABLED`: lexical retrieval uses multiple queries (topic + planner queries)
  - `RAG_MULTI_QUERY_MAX_QUERIES`: max planner queries used for lexical fusion
  - `RAG_RRF_K`: reciprocal-rank-fusion constant for multi-query evidence merge
  - Vector retrieval now also consumes multi-queries and fuses per-query hits before hybrid merge.
- Tool chain in `runTrace`:
    `search_literature -> rank_and_dedup -> rerank_candidates -> topic_filter -> react_decide_next_step -> fetch_content -> chunk_documents -> retrieve_evidence -> hybrid_rank -> react_decide_evidence_strategy -> rerank_evidence -> quality_gate -> align_outputs_by_claims -> grounding_hard_gate`
  - Hard output alignment:
    - `align_outputs_by_claims` enforces `references/evidence` to match papers actually used by `claimEvidenceMap`.
    - If alignment prunes items, pipeline recomposes report once to keep report references consistent.
  - `fetch_content` output now reports full-text coverage:
    `N documents fetched, fulltext=M`.
  - `claimEvidenceMap` now provides claim-span grounding fields:
    `lineNumber`, `spanStart`, `spanEnd` (character-level offsets in report text).
  - Persistent external KB:
    - `KB_ENABLED`: toggle persistent KB
    - `KB_STORAGE_PATH`: JSONL storage path (default `data/kb/chunks.jsonl`)
    - `KB_LOAD_LIMIT`: max external chunks loaded per retrieval
- Retrieval modes:
  - `RETRIEVAL_MODE=lexical|vector|hybrid`
  - `VECTOR_RETRIEVAL_ENABLED=true|false`
  - `VECTOR_TOP_K`: top-k vector candidates from Qdrant
  - `HYBRID_ALPHA`: blend weight in hybrid ranking (vector weight)
- Embedding + Qdrant:
  - `EMBEDDING_MODEL=text-embedding-v4`
  - `EMBEDDING_DIMENSIONS=1024`
  - `EMBEDDING_BATCH_SIZE=16`
  - `QDRANT_URL=http://127.0.0.1:6333`
  - `QDRANT_API_KEY=...` (optional for cloud/private cluster)
  - `QDRANT_COLLECTION=litagent_chunks`
  - `QDRANT_DISTANCE=Cosine`
  - `QDRANT_TIMEOUT_SECONDS=20`
- ReAct-style tracing:
  - `AGENT_MODE=react-lite`
  - `ENABLE_RUN_TRACE=true`
  - `AGENT_STATE_TRACE_ENABLED`: include explicit state transitions in runTrace (`agent_state`)
  - `AGENT_STAGE_RETRY_LIMIT`: max retry count per critical stage before recovery/fallback
  - `REACT_MIN_REFERENCES`: target minimum references before stopping search refinement
  - `REACT_MAX_ITERATIONS`: max retrieval/refinement loops
  - `REACT_FORCE_DECIDER`: always call decider once per loop (useful to verify Qwen decision source)
  - `REACT_MIN_RELEVANCE_RATIO`: minimum relevance ratio expected before early stop
  - `REACT_MIN_GROUNDING_SIGNAL`: minimum grounding signal expected before early stop
  - `REACT_MAX_SEARCH_DEPTH`: maximum dynamic search depth in retrieval loops
  - `REACT_DEPTH_STEP`: depth increment when decider chooses `expand_depth`
  - `REACT_MOCK_SOURCE_THRESHOLD`: source skew threshold that triggers `rebalance_sources`
  - `REACT_EVIDENCE_LOW_SCORE_THRESHOLD`: low-score threshold for evidence-stage degrade decision
  - `REACT_EVIDENCE_LOW_RELEVANCE_THRESHOLD`: low relevance threshold for evidence-stage degrade decision
- Each `runTrace.steps[i]` now includes `state` snapshot (iteration, candidate counts, target, etc.).
  - For decider steps, `state` also includes explicit decision fields: `action`, `reason`, `confidence`.
  - For stage resilience, runTrace can include `stage_retry` and `stage_recovery`.

## Qwen Decider (True ReAct Decision Layer)

- Configure decision mode:
  - `REACT_DECIDER_MODE=rule` (default, stable local baseline)
  - `REACT_DECIDER_MODE=auto` (use Qwen when key is set, otherwise rule fallback)
  - `REACT_DECIDER_MODE=qwen` (force Qwen decision calls)
- Qwen settings:
  - `QWEN_API_KEY=...`
  - `QWEN_MODEL=qwen-plus` (recommended default for cost/performance)
  - `QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1`
  - `QWEN_TEMPERATURE=0.2`
  - `QWEN_MAX_OUTPUT_TOKENS=400`
- For higher reasoning quality (higher cost), you can switch to `QWEN_MODEL=qwen-max`.
- In `runTrace`, if Qwen call fails and rule fallback is used, decider output will show `source=rule_fallback` with fallback reason.
- Retrieval decider actions:
  - `stop`
  - `refine_queries`
  - `expand_depth`
  - `rebalance_sources`
- Evidence-stage decider actions:
  - `apply_rerank`
  - `skip_rerank`
  - `degrade_to_lexical`

## Priority Focus

- Project top-priority roadmap is tracked in `PRIORITIES.md`:
  - Agent
  - Tool
  - RAG
  - MCP
  - Skill

## Final Handover

- Delivery checklist and completion matrix: `FINAL_DELIVERY.md`
- One-command local gate: `.\scripts\ci_gate.ps1`
- One-command single-agent demo: `.\scripts\demo_single_agent_closure.ps1`
