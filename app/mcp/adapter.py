"""
模块说明：
- 职责：MCP 适配层，暴露工具/资源调用协议与统一接口。
- 数据结构：
  - MCPResourceDescriptor，字段示例：uri: str, name: str, description: str, mime_type: str
  - RegisteredMCPResource，字段示例：descriptor: MCPResourceDescriptor, loader: Callable[[], Any]
  - MCPAdapterError (继承 RuntimeError)，以方法行为为主。
  - MCPAdapter，以方法行为为主。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - MCPResourceDescriptor
  - RegisteredMCPResource
  - MCPAdapterError
  - MCPAdapter
"""


from dataclasses import dataclass
from typing import Any, Callable

from app.skills.base import SkillDescriptor
from app.skills.registry import SkillExecutionError, SkillRegistry


@dataclass(frozen=True)
class MCPResourceDescriptor:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - uri: str
      - name: str
      - description: str
      - mime_type: str
      - tags: tuple[str, ...]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    uri: str
    name: str
    description: str
    mime_type: str = "application/json"
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class RegisteredMCPResource:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - descriptor: MCPResourceDescriptor
      - loader: Callable[[], Any]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    descriptor: MCPResourceDescriptor
    loader: Callable[[], Any]


class MCPAdapterError(RuntimeError):
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self, code: int, message: str) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - code: int，默认=无默认值，说明：由调用方提供的业务参数。
          - message: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/mcp/adapter.py".'
          2. 表达式执行：super().__init__(message)
          3. 变量赋值：self.code <- code
          4. 变量赋值：self.message <- message
        """


        super().__init__(message)
        self.code = code
        self.message = message


class MCPAdapter:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self, skill_registry: SkillRegistry) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - skill_registry: SkillRegistry，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/mcp/adapter.py".'
          2. 变量赋值：self.skill_registry <- skill_registry
          3. AnnAssign 语句
        """


        self.skill_registry = skill_registry
        self._resources: dict[str, RegisteredMCPResource] = {}

    def list_tools(self) -> list[SkillDescriptor]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：list[SkillDescriptor]
        - 执行步骤：
          1. 表达式执行：'Method "list_tools" of class "MCPAdapter".'
          2. 结果返回：return self.skill_registry.list_descriptors()
        """


        return self.skill_registry.list_descriptors()

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - name: str，默认=无默认值，说明：由调用方提供的业务参数。
          - arguments: dict[str, Any] | None，默认=None，说明：由调用方提供的业务参数。
        - 输出数据结构：Any
        - 执行步骤：
          1. 表达式执行：'Method "call_tool" of class "MCPAdapter".'
          2. 异常处理：try/except 分支控制
        """


        try:
            return self.skill_registry.execute(name, kwargs=arguments or {})
        except ValueError as exc:
            raise MCPAdapterError(code=-32001, message=str(exc)) from exc
        except SkillExecutionError as exc:
            raise MCPAdapterError(code=-32002, message=str(exc)) from exc
        except Exception as exc:  # pragma: no cover - defensive guard
            raise MCPAdapterError(code=-32003, message=str(exc)) from exc

    def register_resource(
        self,
        descriptor: MCPResourceDescriptor,
        loader: Callable[[], Any],
    ) -> None:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - descriptor: MCPResourceDescriptor，默认=无默认值，说明：由调用方提供的业务参数。
          - loader: Callable[[], Any]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Method "register_resource" of class "MCPAdapter".'
          2. 变量赋值：self._resources[descriptor.uri] <- RegisteredMCPResource(descriptor=descriptor, loader=loader)
        """


        self._resources[descriptor.uri] = RegisteredMCPResource(
            descriptor=descriptor,
            loader=loader,
        )

    def list_resources(self) -> list[MCPResourceDescriptor]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：list[MCPResourceDescriptor]
        - 执行步骤：
          1. 表达式执行：'Method "list_resources" of class "MCPAdapter".'
          2. 结果返回：return [item.descriptor for item in self._resources.values()]
        """


        return [item.descriptor for item in self._resources.values()]

    def read_resource(self, uri: str) -> Any:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - uri: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：Any
        - 执行步骤：
          1. 表达式执行：'Method "read_resource" of class "MCPAdapter".'
          2. 变量赋值：normalized_uri <- (uri or '').strip()
          3. 条件判断：if not normalized_uri
          4. 变量赋值：registered <- self._resources.get(normalized_uri)
          5. 条件判断：if registered is None
          6. 异常处理：try/except 分支控制
        """


        normalized_uri = (uri or "").strip()
        if not normalized_uri:
            raise MCPAdapterError(code=-32602, message="Resource uri is empty.")

        registered = self._resources.get(normalized_uri)
        if registered is None:
            raise MCPAdapterError(code=-32004, message=f"Resource '{normalized_uri}' is not found.")

        try:
            return registered.loader()
        except Exception as exc:
            raise MCPAdapterError(
                code=-32005,
                message=f"Resource '{normalized_uri}' read failed: {str(exc)}",
            ) from exc

    def call_rpc(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - method: str，默认=无默认值，说明：由调用方提供的业务参数。
          - params: dict[str, Any] | None，默认=None，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, Any]
        - 执行步骤：
          1. 表达式执行：'Method "call_rpc" of class "MCPAdapter".'
          2. 变量赋值：normalized_method <- (method or '').strip()
          3. 条件判断：if not normalized_method
          4. 变量赋值：payload <- params or {}
          5. 条件判断：if not isinstance(payload, dict)
          6. 条件判断：if normalized_method == 'tools/list'
        """


        normalized_method = (method or "").strip()
        if not normalized_method:
            raise MCPAdapterError(code=-32600, message="Invalid request method.")

        payload = params or {}
        if not isinstance(payload, dict):
            raise MCPAdapterError(code=-32602, message="RPC params must be an object.")

        if normalized_method == "tools/list":
            return {"tools": [self._serialize_tool(item) for item in self.list_tools()]}

        if normalized_method == "tools/call":
            tool_name = str(payload.get("tool") or payload.get("skill") or "").strip()
            if not tool_name:
                raise MCPAdapterError(
                    code=-32602,
                    message="tools/call requires 'tool' or 'skill'.",
                )
            arguments = payload.get("arguments", {})
            if arguments is None:
                arguments = {}
            if not isinstance(arguments, dict):
                raise MCPAdapterError(code=-32602, message="'arguments' must be an object.")
            return {
                "tool": tool_name,
                "result": self.call_tool(tool_name, arguments=arguments),
            }

        if normalized_method == "resources/list":
            return {"resources": [self._serialize_resource(item) for item in self.list_resources()]}

        if normalized_method == "resources/read":
            uri = str(payload.get("uri") or "").strip()
            if not uri:
                raise MCPAdapterError(code=-32602, message="resources/read requires 'uri'.")
            return {"uri": uri, "content": self.read_resource(uri)}

        raise MCPAdapterError(code=-32601, message=f"Method '{normalized_method}' not found.")

    @staticmethod
    def _serialize_tool(descriptor: SkillDescriptor) -> dict[str, Any]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - descriptor: SkillDescriptor，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, Any]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/mcp/adapter.py".'
          2. 结果返回：return {'name': descriptor.name, 'description': descriptor.description, 'version': descriptor.version, 'tags': list(descriptor.tags), 'inputKeys': list(descriptor.input_keys)}
        """


        return {
            "name": descriptor.name,
            "description": descriptor.description,
            "version": descriptor.version,
            "tags": list(descriptor.tags),
            "inputKeys": list(descriptor.input_keys),
        }

    @staticmethod
    def _serialize_resource(descriptor: MCPResourceDescriptor) -> dict[str, Any]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - descriptor: MCPResourceDescriptor，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, Any]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/mcp/adapter.py".'
          2. 结果返回：return {'uri': descriptor.uri, 'name': descriptor.name, 'description': descriptor.description, 'mimeType': descriptor.mime_type, 'tags': list(descriptor.tags)}
        """


        return {
            "uri": descriptor.uri,
            "name": descriptor.name,
            "description": descriptor.description,
            "mimeType": descriptor.mime_type,
            "tags": list(descriptor.tags),
        }
