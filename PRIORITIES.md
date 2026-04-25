# LitAgent Priority Focus (Must-Have)

These are the highest-priority tracks for future iterations.

## 1) Agent (Core)
- Goal: move from rule-first pipeline to stronger autonomous planning with controllable reasoning.
- Must-have outcomes:
  - Multi-step planning with explicit state transitions
  - Failure recovery and retry policy per stage
  - Explainable run trace for demo/interview

## 2) Tooling (Tool Abstraction + Orchestration)
- Goal: standardize each capability as pluggable tools under one orchestration contract.
- Must-have outcomes:
  - Unified tool interface and tool registry
  - Provider-level fallback and timeout controls
  - Observable tool-level metrics (latency, hit ratio, error rate)

## 3) RAG (Retrieval Quality + Grounding)
- Goal: evolve from retrieval-like flow to full grounding pipeline.
- Must-have outcomes:
  - Chunk-level retrieval and relevance ranking
  - Evidence-grounded generation with citation mapping
  - Hallucination suppression by source constraints + post validation

## 4) MCP (Interoperable Resource/Tool Access)
- Goal: externalize data/tool access via MCP-compatible interfaces.
- Must-have outcomes:
  - MCP-backed resource access for literature sources
  - MCP-backed tool invocation path where possible
  - Clear boundary between orchestration and connectors

## 5) Skill (Reusable Domain Workflows)
- Goal: package domain-specific review workflows into reusable skills.
- Must-have outcomes:
  - Skill templates for different domains (medical, robotics, policy)
  - Prompt and process variations per skill profile
  - Fast switching among skills with stable output schema

## Definition Of Success
- These 5 tracks are treated as top priority and should not be deprioritized by cosmetic work.
- Every new milestone should map tasks to at least one of these tracks.
