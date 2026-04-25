from collections.abc import Callable
from dataclasses import dataclass
from time import perf_counter
from typing import Any


@dataclass
class ToolExecutionRecord:
    step: str
    tool: str
    status: str
    duration_ms: int
    input_summary: str | None = None
    output_summary: str | None = None
    error: str | None = None
    state: dict[str, int | float | str | bool] | None = None


class ToolExecutionError(RuntimeError):
    def __init__(self, message: str, record: ToolExecutionRecord) -> None:
        super().__init__(message)
        self.record = record


class ToolRegistry:
    """Register and execute tool handlers with execution tracing."""

    def __init__(self) -> None:
        self._tools: dict[str, Callable[..., Any]] = {}

    def register(self, name: str, handler: Callable[..., Any]) -> None:
        self._tools[name] = handler

    def execute(
        self,
        name: str,
        *,
        step: str,
        input_summary: str | None,
        state: dict[str, int | float | str | bool] | None,
        kwargs: dict[str, Any],
        output_summarizer: Callable[[Any], str] | None = None,
    ) -> tuple[Any, ToolExecutionRecord]:
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' is not registered.")

        start = perf_counter()
        try:
            result = self._tools[name](**kwargs)
            output_summary = self._render_output_summary(result, output_summarizer)
            duration_ms = int((perf_counter() - start) * 1000)
            record = ToolExecutionRecord(
                step=step,
                tool=name,
                status="success",
                duration_ms=duration_ms,
                input_summary=input_summary,
                output_summary=output_summary,
                state=state,
            )
            return result, record
        except Exception as exc:
            duration_ms = int((perf_counter() - start) * 1000)
            record = ToolExecutionRecord(
                step=step,
                tool=name,
                status="failed",
                duration_ms=duration_ms,
                input_summary=input_summary,
                error=str(exc),
                state=state,
            )
            raise ToolExecutionError(f"Tool '{name}' execution failed.", record) from exc

    @staticmethod
    def _render_output_summary(
        result: Any, output_summarizer: Callable[[Any], str] | None
    ) -> str:
        if output_summarizer is not None:
            try:
                return output_summarizer(result)
            except Exception:
                pass
        return ToolRegistry._default_output_summary(result)

    @staticmethod
    def _default_output_summary(result: Any) -> str:
        if result is None:
            return "No output."
        if isinstance(result, str):
            return f"Text output ({len(result)} chars)."
        if isinstance(result, list):
            return f"List output ({len(result)} items)."
        if isinstance(result, dict):
            return f"Dict output ({len(result)} keys)."
        return f"Output type: {type(result).__name__}."
