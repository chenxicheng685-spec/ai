"""
模块说明：
- 职责：工具层模块，提供检索、摘要、写作等可调用能力。
- 数据结构：
  - ToolExecutionRecord，字段示例：step: str, tool: str, status: str, duration_ms: int
  - ToolExecutionError (继承 RuntimeError)，以方法行为为主。
  - ToolMetric，字段示例：calls: int, success: int, failure: int, total_duration_ms: int
  - ToolRegistry，以方法行为为主。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - ToolExecutionRecord
  - ToolExecutionError
  - ToolMetric
  - ToolRegistry
"""


from collections.abc import Callable
from dataclasses import dataclass
from time import perf_counter
from typing import Any

from app.tools.contract import ToolContract, ToolPlanStep


@dataclass
class ToolExecutionRecord:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - step: str
      - tool: str
      - status: str
      - duration_ms: int
      - input_summary: str | None
      - output_summary: str | None
      - error: str | None
      - state: dict[str, int | float | str | bool] | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    step: str
    tool: str
    status: str
    duration_ms: int
    input_summary: str | None = None
    output_summary: str | None = None
    error: str | None = None
    state: dict[str, int | float | str | bool] | None = None


class ToolExecutionError(RuntimeError):
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self, message: str, record: ToolExecutionRecord) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - message: str，默认=无默认值，说明：由调用方提供的业务参数。
          - record: ToolExecutionRecord，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/registry.py".'
          2. 表达式执行：super().__init__(message)
          3. 变量赋值：self.record <- record
        """


        super().__init__(message)
        self.record = record


@dataclass
class ToolMetric:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - calls: int
      - success: int
      - failure: int
      - total_duration_ms: int
    - 参数注入：实例化参数由调用方构造并传入。
    """


    calls: int = 0
    success: int = 0
    failure: int = 0
    total_duration_ms: int = 0


class ToolRegistry:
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
          1. 表达式执行：'Internal helper for "app/tools/registry.py".'
          2. AnnAssign 语句
          3. AnnAssign 语句
          4. AnnAssign 语句
        """


        self._tools: dict[str, Callable[..., Any]] = {}
        self._contracts: dict[str, ToolContract] = {}
        self._metrics: dict[str, ToolMetric] = {}

    def register(
        self,
        name: str,
        handler: Callable[..., Any],
        contract: ToolContract | None = None,
    ) -> None:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - name: str，默认=无默认值，说明：由调用方提供的业务参数。
          - handler: Callable[..., Any]，默认=无默认值，说明：由调用方提供的业务参数。
          - contract: ToolContract | None，默认=None，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Method "register" of class "ToolRegistry".'
          2. 变量赋值：self._tools[name] <- handler
          3. 变量赋值：self._contracts[name] <- contract or ToolContract(name=name)
        """


        self._tools[name] = handler
        self._contracts[name] = contract or ToolContract(name=name)

    def register_contract(self, contract: ToolContract, handler: Callable[..., Any]) -> None:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - contract: ToolContract，默认=无默认值，说明：由调用方提供的业务参数。
          - handler: Callable[..., Any]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Method "register_contract" of class "ToolRegistry".'
          2. 表达式执行：self.register(name=contract.name, handler=handler, contract=contract)
        """


        self.register(name=contract.name, handler=handler, contract=contract)

    def list_contracts(self) -> list[ToolContract]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：list[ToolContract]
        - 执行步骤：
          1. 表达式执行：'Method "list_contracts" of class "ToolRegistry".'
          2. 结果返回：return [self._contracts[name] for name in sorted(self._contracts.keys())]
        """


        return [self._contracts[name] for name in sorted(self._contracts.keys())]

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
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - name: str，默认=无默认值，说明：由调用方提供的业务参数。
          - step: str，默认=无默认值，说明：由调用方提供的业务参数。
          - input_summary: str | None，默认=无默认值，说明：由调用方提供的业务参数。
          - state: dict[str, int | float | str | bool] | None，默认=无默认值，说明：由调用方提供的业务参数。
          - kwargs: dict[str, Any]，默认=无默认值，说明：由调用方提供的业务参数。
          - output_summarizer: Callable[[Any], str] | None，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：tuple[Any, ToolExecutionRecord]
        - 执行步骤：
          1. 表达式执行：'Method "execute" of class "ToolRegistry".'
          2. 条件判断：if name not in self._tools
          3. 变量赋值：contract <- self._contracts.get(name, ToolContract(name=name))
          4. 表达式执行：self._validate_contract_inputs(contract, kwargs)
          5. 变量赋值：start <- perf_counter()
          6. 异常处理：try/except 分支控制
        """


        if name not in self._tools:
            raise ValueError(f"Tool '{name}' is not registered.")
        contract = self._contracts.get(name, ToolContract(name=name))
        self._validate_contract_inputs(contract, kwargs)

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
            self._record_metric(name=name, success=True, duration_ms=duration_ms)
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
            self._record_metric(name=name, success=False, duration_ms=duration_ms)
            raise ToolExecutionError(f"Tool '{name}' execution failed.", record) from exc

    def run_plan(
        self,
        plan: list[ToolPlanStep],
        *,
        context: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any], list[ToolExecutionRecord]]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - plan: list[ToolPlanStep]，默认=无默认值，说明：由调用方提供的业务参数。
          - context: dict[str, Any] | None，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：tuple[dict[str, Any], list[ToolExecutionRecord]]
        - 执行步骤：
          1. 表达式执行：'Method "run_plan" of class "ToolRegistry".'
          2. AnnAssign 语句
          3. AnnAssign 语句
          4. 循环处理：for step in plan
          5. 结果返回：return (runtime, records)
        """


        runtime: dict[str, Any] = dict(context or {})
        records: list[ToolExecutionRecord] = []

        for step in plan:
            kwargs = step.kwargs(runtime) if callable(step.kwargs) else dict(step.kwargs)
            input_summary = (
                step.input_summary(runtime)
                if callable(step.input_summary)
                else step.input_summary
            )
            state = step.state(runtime) if callable(step.state) else step.state

            try:
                result, record = self.execute(
                    step.tool,
                    step=step.step,
                    input_summary=input_summary,
                    state=state,
                    kwargs=kwargs,
                    output_summarizer=step.output_summarizer,
                )
                output_key = step.output_key or step.id
                runtime[output_key] = result
                records.append(record)
            except ToolExecutionError as exc:
                records.append(exc.record)
                if not step.continue_on_error:
                    raise
                output_key = step.output_key or step.id
                runtime[output_key] = None
                runtime[f"{step.id}.error"] = exc.record.error

        return runtime, records

    def snapshot_metrics(self) -> dict[str, dict[str, int | float]]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：dict[str, dict[str, int | float]]
        - 执行步骤：
          1. 表达式执行：'Method "snapshot_metrics" of class "ToolRegistry".'
          2. AnnAssign 语句
          3. 循环处理：for name in sorted(self._metrics.keys())
          4. 结果返回：return metrics
        """


        metrics: dict[str, dict[str, int | float]] = {}
        for name in sorted(self._metrics.keys()):
            item = self._metrics[name]
            avg_latency = round(item.total_duration_ms / item.calls, 2) if item.calls else 0.0
            hit_ratio = round(item.success / item.calls, 4) if item.calls else 0.0
            error_ratio = round(item.failure / item.calls, 4) if item.calls else 0.0
            metrics[name] = {
                "calls": item.calls,
                "success": item.success,
                "failure": item.failure,
                "avgLatencyMs": avg_latency,
                "hitRatio": hit_ratio,
                "errorRatio": error_ratio,
            }
        return metrics

    def reset_metrics(self) -> None:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Method "reset_metrics" of class "ToolRegistry".'
          2. 表达式执行：self._metrics.clear()
        """


        self._metrics.clear()

    @staticmethod
    def _render_output_summary(
        result: Any, output_summarizer: Callable[[Any], str] | None
    ) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - result: Any，默认=无默认值，说明：由调用方提供的业务参数。
          - output_summarizer: Callable[[Any], str] | None，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/registry.py".'
          2. 条件判断：if output_summarizer is not None
          3. 结果返回：return ToolRegistry._default_output_summary(result)
        """


        if output_summarizer is not None:
            try:
                return output_summarizer(result)
            except Exception:
                pass
        return ToolRegistry._default_output_summary(result)

    @staticmethod
    def _default_output_summary(result: Any) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - result: Any，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/registry.py".'
          2. 条件判断：if result is None
          3. 条件判断：if isinstance(result, str)
          4. 条件判断：if isinstance(result, list)
          5. 条件判断：if isinstance(result, dict)
          6. 结果返回：return f'Output type: {type(result).__name__}.'
        """


        if result is None:
            return "No output."
        if isinstance(result, str):
            return f"Text output ({len(result)} chars)."
        if isinstance(result, list):
            return f"List output ({len(result)} items)."
        if isinstance(result, dict):
            return f"Dict output ({len(result)} keys)."
        return f"Output type: {type(result).__name__}."

    @staticmethod
    def _validate_contract_inputs(contract: ToolContract, kwargs: dict[str, Any]) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - contract: ToolContract，默认=无默认值，说明：由调用方提供的业务参数。
          - kwargs: dict[str, Any]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/registry.py".'
          2. 条件判断：if not contract.input_keys
          3. 变量赋值：missing <- [key for key in contract.input_keys if key not in kwargs]
          4. 条件判断：if missing
        """


        if not contract.input_keys:
            return
        missing = [key for key in contract.input_keys if key not in kwargs]
        if missing:
            raise ValueError(
                f"Tool '{contract.name}' missing required inputs: {', '.join(missing)}"
            )

    def _record_metric(self, *, name: str, success: bool, duration_ms: int) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - name: str，默认=无默认值，说明：由调用方提供的业务参数。
          - success: bool，默认=无默认值，说明：由调用方提供的业务参数。
          - duration_ms: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/registry.py".'
          2. 变量赋值：metric <- self._metrics.get(name)
          3. 条件判断：if metric is None
          4. AugAssign 语句
          5. AugAssign 语句
          6. 条件判断：if success
        """


        metric = self._metrics.get(name)
        if metric is None:
            metric = ToolMetric()
            self._metrics[name] = metric
        metric.calls += 1
        metric.total_duration_ms += max(0, duration_ms)
        if success:
            metric.success += 1
        else:
            metric.failure += 1
