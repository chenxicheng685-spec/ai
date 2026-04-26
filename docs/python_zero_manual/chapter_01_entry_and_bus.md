# 第1章：项目入口与总线（函数级源码说明书）

## 本章目标
理解服务从哪里启动、路由如何挂载。

## 本章覆盖文件
- `app/__init__.py`
- `app/main.py`

## 逐文件源码讲解

### 文件 `app/__init__.py`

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
- 1. 执行表达式：`'LitAgent Python service package.'`。

**模块级源码片段**
```python
"""LitAgent Python service package."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/main.py`

**文件用途**
FastAPI 启动入口，负责统一注册路由和响应类。

**关键依赖导入（节选）**
- `fastapi -> FastAPI`
- `app.api.routes_generate -> router`
- `app.api.routes_health -> router`
- `app.api.routes_kb -> router`
- `app.api.routes_mcp -> router`
- `app.api.routes_memory -> router`
- `app.api.routes_tools -> router`
- `app.core.config -> get_settings`
- `app.core.responses -> UTF8JSONResponse`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`0`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`settings = get_settings()`。
- 2. 赋值：`app = FastAPI(title=settings.app_name, version='0.1.0', description='LitAgent Python service for automated literature review generation.', defa...`。
- 3. 执行表达式：`app.include_router(health_router)`。
- 4. 执行表达式：`app.include_router(generate_router)`。
- 5. 执行表达式：`app.include_router(kb_router)`。
- 6. 执行表达式：`app.include_router(mcp_router)`。
- 7. 执行表达式：`app.include_router(memory_router)`。
- 8. 执行表达式：`app.include_router(tools_router)`。

**模块级源码片段**
```python
from fastapi import FastAPI

from app.api.routes_generate import router as generate_router
from app.api.routes_health import router as health_router
from app.api.routes_kb import router as kb_router
from app.api.routes_mcp import router as mcp_router
from app.api.routes_memory import router as memory_router
from app.api.routes_tools import router as tools_router
from app.core.config import get_settings
from app.core.responses import UTF8JSONResponse

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="LitAgent Python service for automated literature review generation.",
    default_response_class=UTF8JSONResponse,
)
app.include_router(health_router)
app.include_router(generate_router)
app.include_router(kb_router)
app.include_router(mcp_router)
app.include_router(memory_router)
app.include_router(tools_router)
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

## 本章实操建议
建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。
