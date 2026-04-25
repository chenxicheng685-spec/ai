import pytest

from app.tools.registry import ToolExecutionError, ToolRegistry


def test_tool_registry_execute_success() -> None:
    registry = ToolRegistry()
    registry.register("add", lambda a, b: a + b)

    result, record = registry.execute(
        "add",
        step="Action: add numbers",
        input_summary="a=1,b=2",
        state={"iteration": 1},
        kwargs={"a": 1, "b": 2},
        output_summarizer=lambda out: f"sum={out}",
    )

    assert result == 3
    assert record.tool == "add"
    assert record.status == "success"
    assert record.output_summary == "sum=3"
    assert record.state == {"iteration": 1}


def test_tool_registry_execute_failure() -> None:
    registry = ToolRegistry()
    registry.register("boom", lambda: 1 / 0)

    with pytest.raises(ToolExecutionError) as exc:
        registry.execute(
            "boom",
            step="Action: raise error",
            input_summary="none",
            state={"iteration": 1},
            kwargs={},
        )
    assert exc.value.record.tool == "boom"
    assert exc.value.record.status == "failed"
    assert exc.value.record.error
