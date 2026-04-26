"""
模块说明：
- 职责：数据模型定义模块，约束请求/响应与内部结构字段。
- 数据结构：
  - MCPToolDescriptor (继承 BaseModel)，字段示例：name: str, description: str, version: str, tags: list[str]
  - MCPListToolsResponse (继承 BaseModel)，字段示例：status: Literal['success'], tools: list[MCPToolDescriptor]
  - MCPResourceDescriptor (继承 BaseModel)，字段示例：uri: str, name: str, description: str, mimeType: str
  - MCPListResourcesResponse (继承 BaseModel)，字段示例：status: Literal['success'], resources: list[MCPResourceDescriptor]
  - MCPCallRequest (继承 BaseModel)，字段示例：tool: str | None, skill: str | None, arguments: dict[str, Any]
  - MCPCallResponse (继承 BaseModel)，字段示例：status: Literal['success', 'failed'], tool: str, result: Any, error: str | None
- 参数注入：通过 Pydantic `Field` 注入字段约束与默认值。
- 主要入口：
  - MCPToolDescriptor
  - MCPListToolsResponse
  - MCPResourceDescriptor
  - MCPListResourcesResponse
  - MCPCallRequest
  - MCPCallResponse
  - MCPReadResourceRequest
  - MCPReadResourceResponse
"""


from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class MCPToolDescriptor(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - name: str
      - description: str
      - version: str
      - tags: list[str]
      - inputKeys: list[str]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    name: str
    description: str
    version: str = "1.0.0"
    tags: list[str] = Field(default_factory=list)
    inputKeys: list[str] = Field(default_factory=list)


class MCPListToolsResponse(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - status: Literal['success']
      - tools: list[MCPToolDescriptor]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    status: Literal["success"] = "success"
    tools: list[MCPToolDescriptor] = Field(default_factory=list)


class MCPResourceDescriptor(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - uri: str
      - name: str
      - description: str
      - mimeType: str
      - tags: list[str]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    uri: str
    name: str
    description: str
    mimeType: str = "application/json"
    tags: list[str] = Field(default_factory=list)


class MCPListResourcesResponse(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - status: Literal['success']
      - resources: list[MCPResourceDescriptor]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    status: Literal["success"] = "success"
    resources: list[MCPResourceDescriptor] = Field(default_factory=list)


class MCPCallRequest(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - tool: str | None
      - skill: str | None
      - arguments: dict[str, Any]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    tool: str | None = None
    skill: str | None = None
    arguments: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check_name(self):
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：未显式标注（通常为 Any 或 None）
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/schemas/mcp.py".'
          2. 条件判断：if not (self.tool or self.skill)
          3. 结果返回：return self
        """


        if not (self.tool or self.skill):
            raise ValueError("Either 'tool' or 'skill' must be provided.")
        return self

    def resolved_name(self) -> str:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Method "resolved_name" of class "MCPCallRequest".'
          2. 结果返回：return (self.tool or self.skill or '').strip()
        """


        return (self.tool or self.skill or "").strip()


class MCPCallResponse(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - status: Literal['success', 'failed']
      - tool: str
      - result: Any
      - error: str | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    status: Literal["success", "failed"]
    tool: str
    result: Any = None
    error: str | None = None


class MCPReadResourceRequest(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - uri: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    uri: str = Field(..., min_length=1)


class MCPReadResourceResponse(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - status: Literal['success', 'failed']
      - uri: str
      - content: Any
      - error: str | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    status: Literal["success", "failed"]
    uri: str
    content: Any = None
    error: str | None = None


class MCPRPCRequest(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - jsonrpc: Literal['2.0']
      - method: str
      - params: dict[str, Any]
      - id: str | int | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    jsonrpc: Literal["2.0"] = "2.0"
    method: str = Field(..., min_length=1)
    params: dict[str, Any] = Field(default_factory=dict)
    id: str | int | None = None


class MCPRPCError(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - code: int
      - message: str
      - data: Any | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    code: int
    message: str
    data: Any | None = None


class MCPRPCResponse(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - jsonrpc: Literal['2.0']
      - id: str | int | None
      - result: Any | None
      - error: MCPRPCError | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    jsonrpc: Literal["2.0"] = "2.0"
    id: str | int | None = None
    result: Any | None = None
    error: MCPRPCError | None = None
