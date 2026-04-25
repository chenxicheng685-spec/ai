# Week 1 Plan (Python Agent MVP)

## Goal
Build a runnable Python Agent MVP that can accept a topic and return a structured Markdown literature review with references.

## Daily Breakdown

1. Day 1: scaffold and runtime
- Create FastAPI app skeleton, config loading, schemas, `/health`.
- Acceptance: service starts and health check returns success.

2. Day 2: request contract and query planning
- Implement `/generate` contract and query planner (3-5 sub-queries).
- Acceptance: API returns normalized response with generated query list.

3. Day 3: SearchTool MVP
- Implement SearchTool interface and mock provider (offline runnable).
- Acceptance: each query returns candidate papers with metadata.

4. Day 4: dedup and ranking
- Implement title/url dedup and relevance sorting.
- Acceptance: duplicate candidates are removed and top results are stable.

5. Day 5: Summarize + Write MVP
- Generate structured paper summaries and final report template.
- Acceptance: output includes all standard sections and numbered references.

6. Day 6: resilience and fallback
- Add graceful fallbacks for empty search and tool failures.
- Acceptance: service returns useful message instead of crashing.

7. Day 7: package Week 1 result
- Update README with run instructions and sample request/response.
- Acceptance: teammate can run locally in under 15 minutes.

## Week 1 Deliverables
- Runnable FastAPI service with `/health` and `/generate`
- Basic orchestrator pipeline (plan -> search -> dedup -> summarize -> write)
- Mock corpus for offline dev
- Week 1 runbook and acceptance checklist
