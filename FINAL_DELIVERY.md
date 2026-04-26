# LitAgent Final Delivery (Single-Agent)

## 1. Completion Matrix

| Track | Status | Delivered |
|---|---|---|
| Agent | Done | ReAct-lite loop, stage transitions, retry/fallback, `strategyAudit`, `runTrace` |
| Tool | Done | Tool contract + registry v2, declarative plan steps, metrics API |
| RAG | Done | fulltext/abstract fetch, chunking, lexical/vector/hybrid retrieval, rerank, grounding |
| MCP | Done | tools/resources/rpc endpoints + resource catalog |
| Skill | Done | reusable registry + single-agent entry skill `agent.generate_report` |

## 2. What You Can Demo

1. Health check
2. MCP tool/resource discovery
3. Skill invocation (`plan.*`, `retrieve.*`, `validate.*`)
4. End-to-end single-agent generation via MCP (`agent.generate_report`)
5. Grounding + strategy audit in final response

## 3. Acceptance Checklist

- `GET /health` returns `status=ok`
- `GET /mcp/tools` includes:
  - `agent.generate_report`
  - `plan.query_decomposition`
  - `quality.output_gate`
- `GET /mcp/resources` includes:
  - `resource://skills/catalog`
  - `resource://agent/capabilities`
- `POST /mcp/call` with `agent.generate_report` returns:
  - `status=success`
  - `referenceCount >= 1`
  - `groundingValidation.groundedRatio > 0`
  - `strategyAudit.retrieval` not empty
  - `strategyAudit.evidence` not empty

## 4. One-Command Local Validation

```powershell
.\scripts\ci_gate.ps1
```

This now covers:
- `pytest`
- deterministic regression suite
- deterministic retrieval benchmark (`Recall@K / MRR@K / nDCG@K`)

## 5. One-Command Demo

```powershell
.\scripts\demo_single_agent_closure.ps1
```

The script prints summary fields and saves full response JSON to:

`data/eval/reports/demo_generate_latest.json`

## 6. Scope Boundary (Intentional)

- This delivery is single-agent first (no multi-agent orchestration).
- Deployment/online operations are intentionally out of scope for now.
- The project is complete for local development, demo, and iterative research.
