import json
from dataclasses import dataclass

import httpx

from app.core.config import get_settings
from app.orchestrator.planner import QueryPlanner


@dataclass
class DecisionResult:
    decision: str
    reason: str
    refined_queries: list[str]
    source: str


def _extract_json_object(text: str) -> dict:
    raw = text.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if "\n" in raw:
            raw = raw.split("\n", 1)[1]
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in LLM output.")
    return json.loads(raw[start : end + 1])


class ReactDecisionEngine:
    """Decide whether to stop or refine retrieval using rule/Qwen modes."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.planner = QueryPlanner()

    def decide_next_step(
        self,
        *,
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
        mode = self.settings.react_decider_mode.strip().lower()
        if mode not in {"rule", "qwen", "auto"}:
            mode = "rule"

        if mode == "rule":
            return self._rule_decide(
                topic=topic,
                language=language,
                current_queries=current_queries,
                iteration=iteration,
                max_iterations=max_iterations,
                deficit=deficit,
            )

        if mode == "auto" and not self.settings.qwen_api_key.strip():
            return self._rule_decide(
                topic=topic,
                language=language,
                current_queries=current_queries,
                iteration=iteration,
                max_iterations=max_iterations,
                deficit=deficit,
            )

        llm_result, llm_error = self._qwen_decide(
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
        if llm_result is not None:
            return llm_result

        fallback = self._rule_decide(
            topic=topic,
            language=language,
            current_queries=current_queries,
            iteration=iteration,
            max_iterations=max_iterations,
            deficit=deficit,
        )
        if llm_error:
            fallback.source = "rule_fallback"
            fallback.reason = f"{fallback.reason} (Qwen fallback: {llm_error})"
        return fallback

    def _rule_decide(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        deficit: int,
    ) -> DecisionResult:
        if deficit <= 0:
            return DecisionResult(
                decision="stop",
                reason="Coverage target reached.",
                refined_queries=current_queries,
                source="rule",
            )
        if iteration >= max_iterations:
            return DecisionResult(
                decision="stop",
                reason="Reached maximum iteration budget.",
                refined_queries=current_queries,
                source="rule",
            )
        refined = self.planner.refine_queries(
            topic=topic,
            language=language,
            current_queries=current_queries,
            iteration=iteration,
            deficit=deficit,
        )
        return DecisionResult(
            decision="refine",
            reason=f"Current references insufficient by {deficit}; refine retrieval queries.",
            refined_queries=refined,
            source="rule",
        )

    def _qwen_decide(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        target_references: int,
        current_references: int,
        deficit: int,
        top_titles: list[str],
    ) -> tuple[DecisionResult | None, str | None]:
        if not self.settings.qwen_api_key.strip():
            return None, "missing_api_key"

        payload = {
            "model": self.settings.qwen_model,
            "temperature": self.settings.qwen_temperature,
            "max_tokens": self.settings.qwen_max_output_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a retrieval decision agent in a ReAct pipeline. "
                        "Return strict JSON with keys: decision, reason, refined_queries. "
                        "decision must be one of: stop, refine. "
                        "If refining, produce 3-8 concise search queries."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "topic": topic,
                            "language": language,
                            "iteration": iteration,
                            "max_iterations": max_iterations,
                            "target_references": target_references,
                            "current_references": current_references,
                            "deficit": deficit,
                            "current_queries": current_queries,
                            "top_titles": top_titles[:6],
                        },
                        ensure_ascii=False,
                    ),
                },
            ],
        }

        url = f"{self.settings.qwen_base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.settings.qwen_api_key}"}
        try:
            response = httpx.post(
                url,
                headers=headers,
                json=payload,
                timeout=self.settings.request_timeout_seconds,
            )
            response.raise_for_status()
            body = response.json()
            content = body["choices"][0]["message"]["content"]
            if isinstance(content, list):
                parts: list[str] = []
                for item in content:
                    if isinstance(item, dict) and "text" in item:
                        parts.append(str(item.get("text", "")))
                    else:
                        parts.append(str(item))
                content = "\n".join(parts)
            elif not isinstance(content, str):
                content = str(content)
            parsed = _extract_json_object(content)
            decision = str(parsed.get("decision", "")).strip().lower()
            if decision not in {"stop", "refine"}:
                return None, f"invalid_decision:{decision or 'empty'}"
            refined_queries = parsed.get("refined_queries", [])
            if not isinstance(refined_queries, list):
                refined_queries = []
            refined_queries = [str(item).strip() for item in refined_queries if str(item).strip()]
            reason = str(parsed.get("reason", "")).strip() or "Decided by Qwen."
            if decision == "refine" and not refined_queries:
                return None, "refine_without_queries"
            return DecisionResult(
                decision=decision,
                reason=reason,
                refined_queries=refined_queries if refined_queries else current_queries,
                source="qwen",
            ), None
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            return None, f"http_status:{status}"
        except Exception as exc:
            return None, f"{type(exc).__name__}:{str(exc)[:120]}"
