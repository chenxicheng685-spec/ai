"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_tool_registry_execute_success
  - test_tool_registry_execute_failure
  - test_tool_registry_contract_validation
  - test_tool_registry_declarative_plan_and_metrics
"""


import pytest

from app.tools.contract import ToolContract, ToolPlanStep
from app.tools.registry import ToolExecutionError, ToolRegistry


def test_tool_registry_execute_success() -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：registry <- ToolRegistry()
      3. 表达式执行：registry.register('add', lambda a, b: a + b)
      4. 变量赋值：(result, record) <- registry.execute('add', step='Action: add numbers', input_summary='a=1,b=2', state={'iteration': 1}, kwargs={'a': 1, 'b': 2}, output_summarizer=lambda out: f'sum={out}')
      5. Assert 语句
      6. Assert 语句
    """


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
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：registry <- ToolRegistry()
      3. 表达式执行：registry.register('boom', lambda: 1 / 0)
      4. 上下文管理：with 资源上下文执行
      5. Assert 语句
      6. Assert 语句
    """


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


def test_tool_registry_contract_validation() -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：registry <- ToolRegistry()
      3. 表达式执行：registry.register_contract(ToolContract(name='needs_input', description='requires a and b', input_keys=('a', 'b')), lambda a, b: a + b)
      4. 上下文管理：with 资源上下文执行
    """


    registry = ToolRegistry()
    registry.register_contract(
        ToolContract(
            name="needs_input",
            description="requires a and b",
            input_keys=("a", "b"),
        ),
        lambda a, b: a + b,
    )
    with pytest.raises(ValueError):
        registry.execute(
            "needs_input",
            step="Action: missing input",
            input_summary="a only",
            state=None,
            kwargs={"a": 1},
        )


def test_tool_registry_declarative_plan_and_metrics() -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：registry <- ToolRegistry()
      3. 表达式执行：registry.register('add', lambda a, b: a + b)
      4. 表达式执行：registry.register('mul', lambda x, y: x * y)
      5. 变量赋值：(runtime, records) <- registry.run_plan([ToolPlanStep(id='sum', tool='add', step='Action: add', kwargs={'a': 2, 'b': 3}, output_key='sum'), ToolPlanStep(id='product', tool='mul', step='Action: multiply', kwargs=lambda ctx: {'x': ctx['sum'], 'y': 4}, output_key='product')])
      6. Assert 语句
    """


    registry = ToolRegistry()
    registry.register("add", lambda a, b: a + b)
    registry.register("mul", lambda x, y: x * y)

    runtime, records = registry.run_plan(
        [
            ToolPlanStep(
                id="sum",
                tool="add",
                step="Action: add",
                kwargs={"a": 2, "b": 3},
                output_key="sum",
            ),
            ToolPlanStep(
                id="product",
                tool="mul",
                step="Action: multiply",
                kwargs=lambda ctx: {"x": ctx["sum"], "y": 4},
                output_key="product",
            ),
        ]
    )

    assert runtime["sum"] == 5
    assert runtime["product"] == 20
    assert len(records) == 2
    assert all(item.status == "success" for item in records)

    metrics = registry.snapshot_metrics()
    assert metrics["add"]["calls"] == 1
    assert metrics["mul"]["calls"] == 1
    assert metrics["add"]["errorRatio"] == 0.0
