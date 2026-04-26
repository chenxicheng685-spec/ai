"""
模块说明：
- 职责：工具层模块，提供检索、摘要、写作等可调用能力。
- 数据结构：
  - ToolContract，字段示例：name: str, description: str, input_keys: tuple[str, ...], tags: tuple[str, ...]
  - ToolPlanStep，字段示例：id: str, tool: str, step: str, kwargs: dict[str, Any] | Callable[[dict[str, Any]], dict[str, Any]]
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - ToolContract
  - ToolPlanStep
"""


from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(frozen=True)
class ToolContract:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - name: str
      - description: str
      - input_keys: tuple[str, ...]
      - tags: tuple[str, ...]
      - timeout_ms: int | None
      - retryable: bool
    - 参数注入：实例化参数由调用方构造并传入。
    """


    name: str
    description: str = ""
    input_keys: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    timeout_ms: int | None = None
    retryable: bool = False


@dataclass(frozen=True)
class ToolPlanStep:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - id: str
      - tool: str
      - step: str
      - kwargs: dict[str, Any] | Callable[[dict[str, Any]], dict[str, Any]]
      - input_summary: str | Callable[[dict[str, Any]], str] | None
      - state: dict[str, int | float | str | bool] | Callable[[dict[str, Any]], dict[str, int | float | str | bool]] | None
      - output_key: str | None
      - output_summarizer: Callable[[Any], str] | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    id: str
    tool: str
    step: str
    kwargs: dict[str, Any] | Callable[[dict[str, Any]], dict[str, Any]] = field(
        default_factory=dict
    )
    input_summary: str | Callable[[dict[str, Any]], str] | None = None
    state: (
        dict[str, int | float | str | bool]
        | Callable[[dict[str, Any]], dict[str, int | float | str | bool]]
        | None
    ) = None
    output_key: str | None = None
    output_summarizer: Callable[[Any], str] | None = None
    continue_on_error: bool = False

