# 第10章：MCP 层（函数级源码说明书）

## 本章目标
理解 MCP 适配器如何暴露 tools/resources/rpc。

## 本章覆盖文件
- `app/mcp/__init__.py`
- `app/mcp/adapter.py`

## 逐文件源码讲解

### 文件 `app/mcp/__init__.py`

**文件用途**
包初始化文件，主要用于声明模块与导出符号。

**关键依赖导入（节选）**
- 无显式导入。

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`0`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 执行表达式：`'MCP adapter layer.'`。

**模块级源码片段**
```python
"""MCP adapter layer."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/mcp/adapter.py`

**文件用途**
MCP 风格适配器，实现 tools/resources/rpc 的统一访问。

**关键依赖导入（节选）**
- `dataclasses -> dataclass`
- `typing -> Any, Callable`
- `app.skills.base -> SkillDescriptor`
- `app.skills.registry -> SkillExecutionError, SkillRegistry`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`4`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `MCPResourceDescriptor`

- 定义位置：`app/mcp/adapter.py:9`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `RegisteredMCPResource`

- 定义位置：`app/mcp/adapter.py:18`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPAdapterError`

- 定义位置：`app/mcp/adapter.py:23`
- 方法数量：`1`

#### 方法 `__init__`

**定义位置** `app/mcp/adapter.py:24`

**函数签名**
```python
def __init__(self, code: int, message: str) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `code` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `message` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`super().__init__(message)`。
- 2. 赋值：`self.code = code`。
- 3. 赋值：`self.message = message`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`__init__`, `super`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 类 `MCPAdapter`

- 定义位置：`app/mcp/adapter.py:30`
- docstring：MCP-style adapter backed by SkillRegistry + resource registry.
- 方法数量：`9`

#### 方法 `__init__`

**定义位置** `app/mcp/adapter.py:33`

**函数签名**
```python
def __init__(self, skill_registry: SkillRegistry) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `skill_registry` | `SkillRegistry` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`self.skill_registry = skill_registry`。
- 2. 注解赋值：`self._resources: dict[str, RegisteredMCPResource] = {}`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self, skill_registry: SkillRegistry) -> None:
        self.skill_registry = skill_registry
        self._resources: dict[str, RegisteredMCPResource] = {}
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `list_tools`

**定义位置** `app/mcp/adapter.py:37`

**函数签名**
```python
def list_tools(self) -> list[SkillDescriptor]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`list[SkillDescriptor]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return self.skill_registry.list_descriptors()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`list_descriptors`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def list_tools(self) -> list[SkillDescriptor]:
        return self.skill_registry.list_descriptors()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `call_tool`

**定义位置** `app/mcp/adapter.py:40`

**函数签名**
```python
def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `arguments` | `dict[str, Any] | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`Any`。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=3，finally=no）。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=1`、`return=1`。
- 主要调用：`MCPAdapterError`, `execute`, `str`。
- 可能抛出异常（源码中显式 `raise`）：`MCPAdapterError`。

**源码片段（真实代码）**
```python
    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        try:
            return self.skill_registry.execute(name, kwargs=arguments or {})
        except ValueError as exc:
            raise MCPAdapterError(code=-32001, message=str(exc)) from exc
        except SkillExecutionError as exc:
            raise MCPAdapterError(code=-32002, message=str(exc)) from exc
        except Exception as exc:  # pragma: no cover - defensive guard
            raise MCPAdapterError(code=-32003, message=str(exc)) from exc
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `register_resource`

**定义位置** `app/mcp/adapter.py:50`

**函数签名**
```python
def register_resource(self, descriptor: MCPResourceDescriptor, loader: Callable[[], Any]) -> None
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `descriptor` | `MCPResourceDescriptor` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `loader` | `Callable[[], Any]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`self._resources[descriptor.uri] = RegisteredMCPResource(descriptor=descriptor, loader=loader)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`RegisteredMCPResource`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def register_resource(
        self,
        descriptor: MCPResourceDescriptor,
        loader: Callable[[], Any],
    ) -> None:
        self._resources[descriptor.uri] = RegisteredMCPResource(
            descriptor=descriptor,
            loader=loader,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `list_resources`

**定义位置** `app/mcp/adapter.py:60`

**函数签名**
```python
def list_resources(self) -> list[MCPResourceDescriptor]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`list[MCPResourceDescriptor]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return [item.descriptor for item in self._resources.values()]`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`values`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def list_resources(self) -> list[MCPResourceDescriptor]:
        return [item.descriptor for item in self._resources.values()]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `read_resource`

**定义位置** `app/mcp/adapter.py:63`

**函数签名**
```python
def read_resource(self, uri: str) -> Any
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `uri` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`Any`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized_uri = (uri or '').strip()`。
- 2. 条件分支：`if not normalized_uri`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`registered = self._resources.get(normalized_uri)`。
- 4. 条件分支：`if registered is None`，真分支 1 条语句，假分支 0 条语句。
- 5. 异常处理：try 语句（except=1，finally=no）。

**关键局部变量**
- `normalized_uri`、`registered`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=1`、`return=1`。
- 主要调用：`MCPAdapterError`, `get`, `loader`, `str`, `strip`。
- 可能抛出异常（源码中显式 `raise`）：`MCPAdapterError`。

**源码片段（真实代码）**
```python
    def read_resource(self, uri: str) -> Any:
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `call_rpc`

**定义位置** `app/mcp/adapter.py:80`

**函数签名**
```python
def call_rpc(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `method` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `params` | `dict[str, Any] | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, Any]`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized_method = (method or '').strip()`。
- 2. 条件分支：`if not normalized_method`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`payload = params or {}`。
- 4. 条件分支：`if not isinstance(payload, dict)`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if normalized_method == 'tools/list'`，真分支 1 条语句，假分支 0 条语句。
- 6. 条件分支：`if normalized_method == 'tools/call'`，真分支 6 条语句，假分支 0 条语句。
- 7. 条件分支：`if normalized_method == 'resources/list'`，真分支 1 条语句，假分支 0 条语句。
- 8. 条件分支：`if normalized_method == 'resources/read'`，真分支 3 条语句，假分支 0 条语句。
- 9. 抛出异常：`raise MCPAdapterError(code=-32601, message=f"Method '{normalized_method}' not found.")`。

**关键局部变量**
- `arguments`、`normalized_method`、`payload`、`tool_name`、`uri`

**代码结构要点（基于源码统计）**
- 控制结构：`if=10`、`for=0`、`while=0`、`try=0`、`return=4`。
- 主要调用：`MCPAdapterError`, `_serialize_resource`, `_serialize_tool`, `call_tool`, `get`, `isinstance`, `list_resources`, `list_tools`, `read_resource`, `str`, `strip`。
- 可能抛出异常（源码中显式 `raise`）：`MCPAdapterError`。

**源码片段（真实代码）**
```python
    def call_rpc(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_serialize_tool`

**定义位置** `app/mcp/adapter.py:121`

**函数签名**
```python
def _serialize_tool(descriptor: SkillDescriptor) -> dict[str, Any]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `descriptor` | `SkillDescriptor` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, Any]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return {'name': descriptor.name, 'description': descriptor.description, 'version': descriptor.version, 'tags': list(descriptor.tags), 'inputKeys...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`list`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _serialize_tool(descriptor: SkillDescriptor) -> dict[str, Any]:
        return {
            "name": descriptor.name,
            "description": descriptor.description,
            "version": descriptor.version,
            "tags": list(descriptor.tags),
            "inputKeys": list(descriptor.input_keys),
        }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_serialize_resource`

**定义位置** `app/mcp/adapter.py:131`

**函数签名**
```python
def _serialize_resource(descriptor: MCPResourceDescriptor) -> dict[str, Any]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `descriptor` | `MCPResourceDescriptor` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, Any]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return {'uri': descriptor.uri, 'name': descriptor.name, 'description': descriptor.description, 'mimeType': descriptor.mime_type, 'tags': list(de...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`list`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _serialize_resource(descriptor: MCPResourceDescriptor) -> dict[str, Any]:
        return {
            "uri": descriptor.uri,
            "name": descriptor.name,
            "description": descriptor.description,
            "mimeType": descriptor.mime_type,
            "tags": list(descriptor.tags),
        }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

## 本章实操建议
建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。
