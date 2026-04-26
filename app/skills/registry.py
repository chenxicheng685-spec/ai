"""
模块说明：
- 职责：技能抽象层，封装可复用能力并提供注册/分发机制。
- 数据结构：
  - RegisteredSkill，字段示例：descriptor: SkillDescriptor, handler: SkillHandler
  - SkillExecutionError (继承 RuntimeError)，以方法行为为主。
  - SkillRegistry，以方法行为为主。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - RegisteredSkill
  - SkillExecutionError
  - SkillRegistry
"""


from dataclasses import dataclass
from typing import Any

from app.skills.base import SkillDescriptor, SkillHandler


@dataclass(frozen=True)
class RegisteredSkill:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - descriptor: SkillDescriptor
      - handler: SkillHandler
    - 参数注入：实例化参数由调用方构造并传入。
    """


    descriptor: SkillDescriptor
    handler: SkillHandler


class SkillExecutionError(RuntimeError):
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self, skill_name: str, message: str) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - skill_name: str，默认=无默认值，说明：由调用方提供的业务参数。
          - message: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/skills/registry.py".'
          2. 表达式执行：super().__init__(f"Skill '{skill_name}' execution failed: {message}")
          3. 变量赋值：self.skill_name <- skill_name
        """


        super().__init__(f"Skill '{skill_name}' execution failed: {message}")
        self.skill_name = skill_name


class SkillRegistry:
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
          1. 表达式执行：'Internal helper for "app/skills/registry.py".'
          2. AnnAssign 语句
        """


        self._skills: dict[str, RegisteredSkill] = {}

    def register(self, descriptor: SkillDescriptor, handler: SkillHandler) -> None:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - descriptor: SkillDescriptor，默认=无默认值，说明：由调用方提供的业务参数。
          - handler: SkillHandler，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Method "register" of class "SkillRegistry".'
          2. 变量赋值：self._skills[descriptor.name] <- RegisteredSkill(descriptor=descriptor, handler=handler)
        """


        self._skills[descriptor.name] = RegisteredSkill(descriptor=descriptor, handler=handler)

    def has(self, name: str) -> bool:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - name: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：bool
        - 执行步骤：
          1. 表达式执行：'Method "has" of class "SkillRegistry".'
          2. 结果返回：return name in self._skills
        """


        return name in self._skills

    def list_descriptors(self) -> list[SkillDescriptor]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：list[SkillDescriptor]
        - 执行步骤：
          1. 表达式执行：'Method "list_descriptors" of class "SkillRegistry".'
          2. 结果返回：return [registered.descriptor for registered in self._skills.values()]
        """


        return [registered.descriptor for registered in self._skills.values()]

    def execute(self, name: str, kwargs: dict[str, Any] | None = None) -> Any:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - name: str，默认=无默认值，说明：由调用方提供的业务参数。
          - kwargs: dict[str, Any] | None，默认=None，说明：由调用方提供的业务参数。
        - 输出数据结构：Any
        - 执行步骤：
          1. 表达式执行：'Method "execute" of class "SkillRegistry".'
          2. 变量赋值：registered <- self._skills.get(name)
          3. 条件判断：if registered is None
          4. 变量赋值：payload <- kwargs or {}
          5. 异常处理：try/except 分支控制
        """


        registered = self._skills.get(name)
        if registered is None:
            raise ValueError(f"Skill '{name}' is not registered.")
        payload = kwargs or {}
        try:
            return registered.handler(**payload)
        except Exception as exc:
            raise SkillExecutionError(name, str(exc)) from exc

    def as_tool_handler(self, name: str) -> SkillHandler:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - name: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：SkillHandler
        - 执行步骤：
          1. 表达式执行：'Method "as_tool_handler" of class "SkillRegistry".'
          2. 条件判断：if not self.has(name)
          3. FunctionDef 语句
          4. 结果返回：return _handler
        """


        if not self.has(name):
            raise ValueError(f"Skill '{name}' is not registered.")

        def _handler(**kwargs: Any) -> Any:
            return self.execute(name, kwargs=kwargs)

        return _handler

