# 第3章：Schema（接口契约）（函数级源码说明书）

## 本章目标
理解请求/响应字段是如何定义和校验的。

## 本章覆盖文件
- `app/schemas/__init__.py`
- `app/schemas/generate.py`
- `app/schemas/mcp.py`

## 逐文件源码讲解

### 文件 `app/schemas/__init__.py`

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
- 1. 执行表达式：`'Pydantic schemas.'`。

**模块级源码片段**
```python
"""Pydantic schemas."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/schemas/generate.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `typing -> Literal`
- `pydantic -> BaseModel, Field`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`23`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `GenerateRequest`

- 定义位置：`app/schemas/generate.py:6`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `QueryPlan`

- 定义位置：`app/schemas/generate.py:32`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `ReferenceCandidate`

- 定义位置：`app/schemas/generate.py:37`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `ReferenceSummary`

- 定义位置：`app/schemas/generate.py:48`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `FetchedDocument`

- 定义位置：`app/schemas/generate.py:61`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `DocumentChunk`

- 定义位置：`app/schemas/generate.py:73`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `ReferenceItem`

- 定义位置：`app/schemas/generate.py:85`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `InvalidReference`

- 定义位置：`app/schemas/generate.py:93`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `ReferenceValidation`

- 定义位置：`app/schemas/generate.py:99`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `EvidenceItem`

- 定义位置：`app/schemas/generate.py:107`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `ClaimEvidenceLink`

- 定义位置：`app/schemas/generate.py:121`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `GroundingValidation`

- 定义位置：`app/schemas/generate.py:131`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MemoryRecallItem`

- 定义位置：`app/schemas/generate.py:138`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MemorySummary`

- 定义位置：`app/schemas/generate.py:149`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `KBDocumentInput`

- 定义位置：`app/schemas/generate.py:158`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `KBIngestRequest`

- 定义位置：`app/schemas/generate.py:167`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `KBIngestResponse`

- 定义位置：`app/schemas/generate.py:171`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `KBStatsResponse`

- 定义位置：`app/schemas/generate.py:180`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `RunTraceStep`

- 定义位置：`app/schemas/generate.py:187`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `RunTrace`

- 定义位置：`app/schemas/generate.py:198`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `StrategyDecisionRecord`

- 定义位置：`app/schemas/generate.py:204`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `StrategyAudit`

- 定义位置：`app/schemas/generate.py:216`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `GenerateResponse`

- 定义位置：`app/schemas/generate.py:224`
- 方法数量：`0`

- 该类无显式方法。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/schemas/mcp.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `typing -> Any, Literal`
- `pydantic -> BaseModel, Field, model_validator`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`11`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `MCPToolDescriptor`

- 定义位置：`app/schemas/mcp.py:6`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPListToolsResponse`

- 定义位置：`app/schemas/mcp.py:14`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPResourceDescriptor`

- 定义位置：`app/schemas/mcp.py:19`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPListResourcesResponse`

- 定义位置：`app/schemas/mcp.py:27`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPCallRequest`

- 定义位置：`app/schemas/mcp.py:32`
- 方法数量：`2`

#### 方法 `_check_name`

**定义位置** `app/schemas/mcp.py:38`

**函数签名**
```python
def _check_name(self)
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数存在显式 `return <value>`，会返回业务数据。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not (self.tool or self.skill)`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return self`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ValueError`, `model_validator`。
- 可能抛出异常（源码中显式 `raise`）：`ValueError`。

**源码片段（真实代码）**
```python
    def _check_name(self):
        if not (self.tool or self.skill):
            raise ValueError("Either 'tool' or 'skill' must be provided.")
        return self
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `resolved_name`

**定义位置** `app/schemas/mcp.py:43`

**函数签名**
```python
def resolved_name(self) -> str
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return (self.tool or self.skill or '').strip()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def resolved_name(self) -> str:
        return (self.tool or self.skill or "").strip()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 类 `MCPCallResponse`

- 定义位置：`app/schemas/mcp.py:47`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPReadResourceRequest`

- 定义位置：`app/schemas/mcp.py:54`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPReadResourceResponse`

- 定义位置：`app/schemas/mcp.py:58`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPRPCRequest`

- 定义位置：`app/schemas/mcp.py:65`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPRPCError`

- 定义位置：`app/schemas/mcp.py:72`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MCPRPCResponse`

- 定义位置：`app/schemas/mcp.py:78`
- 方法数量：`0`

- 该类无显式方法。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

## 本章实操建议
建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。
