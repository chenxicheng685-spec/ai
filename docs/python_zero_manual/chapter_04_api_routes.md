# 第4章：API 路由层（函数级源码说明书）

## 本章目标
理解每个 HTTP 路由如何连接到业务模块。

## 本章覆盖文件
- `app/api/__init__.py`
- `app/api/routes_generate.py`
- `app/api/routes_health.py`
- `app/api/routes_kb.py`
- `app/api/routes_mcp.py`
- `app/api/routes_memory.py`
- `app/api/routes_tools.py`

## 逐文件源码讲解

### 文件 `app/api/__init__.py`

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
- 1. 执行表达式：`'HTTP route modules.'`。

**模块级源码片段**
```python
"""HTTP route modules."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/api/routes_generate.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `fastapi -> APIRouter, HTTPException`
- `app.orchestrator.runtime -> orchestrator`
- `app.schemas.generate -> GenerateRequest, GenerateResponse`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `generate_report`

**定义位置** `app/api/routes_generate.py:10`

**函数签名**
```python
async def generate_report(payload: GenerateRequest) -> GenerateResponse
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `payload` | `GenerateRequest` | `-` | 请求体对象，通常由 API 层传入。 |

**返回值说明**
- 函数声明返回类型：`GenerateResponse`。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=1，finally=no）。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=1`、`return=1`。
- 主要调用：`HTTPException`, `post`, `run`。
- 可能抛出异常（源码中显式 `raise`）：`HTTPException`。

**源码片段（真实代码）**
```python
async def generate_report(payload: GenerateRequest) -> GenerateResponse:
    try:
        return orchestrator.run(payload)
    except Exception as exc:  # pragma: no cover - defensive fallback
        raise HTTPException(status_code=500, detail=f"Generation failed: {exc}") from exc
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`router = APIRouter(tags=['generate'])`。

**模块级源码片段**
```python
from fastapi import APIRouter, HTTPException

from app.orchestrator.runtime import orchestrator
from app.schemas.generate import GenerateRequest, GenerateResponse

router = APIRouter(tags=["generate"])


@router.post("/generate", response_model=GenerateResponse)
async def generate_report(payload: GenerateRequest) -> GenerateResponse:
    try:
        return orchestrator.run(payload)
    except Exception as exc:  # pragma: no cover - defensive fallback
        raise HTTPException(status_code=500, detail=f"Generation failed: {exc}") from exc
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/api/routes_health.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `fastapi -> APIRouter`
- `app.core.config -> get_settings`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `health_check`

**定义位置** `app/api/routes_health.py:9`

**函数签名**
```python
async def health_check() -> dict[str, str]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`dict[str, str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`settings = get_settings()`。
- 2. 返回结果：`return {'status': 'ok', 'env': settings.app_env}`。

**关键局部变量**
- `settings`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`get`, `get_settings`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
async def health_check() -> dict[str, str]:
    settings = get_settings()
    return {"status": "ok", "env": settings.app_env}
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`router = APIRouter(tags=['health'])`。

**模块级源码片段**
```python
from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check() -> dict[str, str]:
    settings = get_settings()
    return {"status": "ok", "env": settings.app_env}

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/api/routes_kb.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `hashlib`
- `fastapi -> APIRouter, HTTPException`
- `app.core.config -> get_settings`
- `app.rag.chunker -> Chunker`
- `app.rag.embedding_client -> EmbeddingClient`
- `app.rag.kb_store -> KnowledgeBaseStore`
- `app.rag.vector_store -> QdrantVectorStore`
- `app.schemas.generate -> FetchedDocument, KBIngestRequest, KBIngestResponse, KBStatsResponse`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_build_paper_id`

**定义位置** `app/api/routes_kb.py:20`

**函数签名**
```python
def _build_paper_id(url: str, title: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`seed = f'{url}|{title}'.encode('utf-8', errors='ignore')`。
- 2. 返回结果：`return hashlib.sha1(seed).hexdigest()[:16]`。

**关键局部变量**
- `seed`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`encode`, `hexdigest`, `sha1`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_paper_id(url: str, title: str) -> str:
    seed = f"{url}|{title}".encode("utf-8", errors="ignore")
    return hashlib.sha1(seed).hexdigest()[:16]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_get_store`

**定义位置** `app/api/routes_kb.py:25`

**函数签名**
```python
def _get_store() -> KnowledgeBaseStore
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`KnowledgeBaseStore`。

**执行流程（按源码顺序）**
- 1. 赋值：`settings = get_settings()`。
- 2. 返回结果：`return KnowledgeBaseStore(settings.kb_storage_path)`。

**关键局部变量**
- `settings`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`KnowledgeBaseStore`, `get_settings`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _get_store() -> KnowledgeBaseStore:
    settings = get_settings()
    return KnowledgeBaseStore(settings.kb_storage_path)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `ingest_kb`

**定义位置** `app/api/routes_kb.py:31`

**函数签名**
```python
async def ingest_kb(payload: KBIngestRequest) -> KBIngestResponse
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `payload` | `KBIngestRequest` | `-` | 请求体对象，通常由 API 层传入。 |

**返回值说明**
- 函数声明返回类型：`KBIngestResponse`。

**执行流程（按源码顺序）**
- 1. 赋值：`settings = get_settings()`。
- 2. 条件分支：`if not settings.kb_enabled`，真分支 1 条语句，假分支 0 条语句。
- 3. 注解赋值：`documents: list[FetchedDocument] = []`。
- 4. 循环：遍历 `payload.documents`，当前变量为 `item`。
- 5. 赋值：`chunker = Chunker()`。
- 6. 赋值：`chunks = chunker.chunk_documents(documents)`。
- 7. 赋值：`store = _get_store()`。
- 8. 赋值：`persisted = store.upsert_chunks(chunks)`。
- 9. 条件分支：`if settings.vector_retrieval_enabled`，真分支 3 条语句，假分支 0 条语句。
- 10. 赋值：`stats = store.stats()`。
- 11. 返回结果：`return KBIngestResponse(status='success', ingestedDocuments=len(documents), persistedChunks=persisted, totalChunks=stats['totalChunks'], totalPa...`。

**关键局部变量**
- `chunker`、`chunks`、`documents`、`embedding_client`、`item`、`persisted`、`settings`、`stats`、`store`、`url`、`vector_store`、`vectors`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=1`、`return=1`。
- 主要调用：`Chunker`, `EmbeddingClient`, `FetchedDocument`, `HTTPException`, `KBIngestResponse`, `QdrantVectorStore`, `_build_paper_id`, `_get_store`, `append`, `chunk_documents`, `embed_texts`, `get_settings`, `is_enabled`, `len`。
- 可能抛出异常（源码中显式 `raise`）：`HTTPException`。

**源码片段（真实代码）**
```python
async def ingest_kb(payload: KBIngestRequest) -> KBIngestResponse:
    settings = get_settings()
    if not settings.kb_enabled:
        raise HTTPException(
            status_code=400,
            detail="KB is disabled by configuration. Set KB_ENABLED=true.",
        )

    documents: list[FetchedDocument] = []
    for item in payload.documents:
        url = item.url.strip() or f"kb://{_build_paper_id('', item.title)}"
        documents.append(
            FetchedDocument(
                paperId=_build_paper_id(url, item.title),
                title=item.title.strip(),
                url=url,
                doi=item.doi,
                year=item.year,
                source=item.source or "external",
                content=item.content.strip(),
                contentSource="kb_ingest",
                contentLength=len(item.content.strip()),
            )
        )

    chunker = Chunker()
    chunks = chunker.chunk_documents(documents)
    store = _get_store()
    persisted = store.upsert_chunks(chunks)

    if settings.vector_retrieval_enabled:
        embedding_client = EmbeddingClient()
        if not embedding_client.is_enabled():
            raise HTTPException(
                status_code=400,
                detail=(
                    "Vector retrieval is enabled but embedding config is missing. "
                    "Set QWEN_API_KEY and EMBEDDING_MODEL."
                ),
            )
        try:
            vectors = embedding_client.embed_texts([chunk.text for chunk in chunks])
            vector_store = QdrantVectorStore()
            vector_store.upsert_chunk_vectors(chunks=chunks, vectors=vectors)
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Vector ingest failed: {type(exc).__name__}: {str(exc)[:200]}",
            ) from exc

    stats = store.stats()

    return KBIngestResponse(
        status="success",
        ingestedDocuments=len(documents),
        persistedChunks=persisted,
        totalChunks=stats["totalChunks"],
        totalPapers=stats["totalPapers"],
        storagePath=settings.kb_storage_path,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `kb_stats`

**定义位置** `app/api/routes_kb.py:96`

**函数签名**
```python
async def kb_stats() -> KBStatsResponse
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`KBStatsResponse`。

**执行流程（按源码顺序）**
- 1. 赋值：`settings = get_settings()`。
- 2. 赋值：`store = _get_store()`。
- 3. 赋值：`stats = store.stats()`。
- 4. 返回结果：`return KBStatsResponse(status='success', totalChunks=stats['totalChunks'], totalPapers=stats['totalPapers'], storagePath=settings.kb_storage_path)`。

**关键局部变量**
- `settings`、`stats`、`store`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`KBStatsResponse`, `_get_store`, `get`, `get_settings`, `stats`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
async def kb_stats() -> KBStatsResponse:
    settings = get_settings()
    store = _get_store()
    stats = store.stats()
    return KBStatsResponse(
        status="success",
        totalChunks=stats["totalChunks"],
        totalPapers=stats["totalPapers"],
        storagePath=settings.kb_storage_path,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`router = APIRouter(tags=['kb'])`。

**模块级源码片段**
```python
import hashlib

from fastapi import APIRouter, HTTPException

from app.core.config import get_settings
from app.rag.chunker import Chunker
from app.rag.embedding_client import EmbeddingClient
from app.rag.kb_store import KnowledgeBaseStore
from app.rag.vector_store import QdrantVectorStore
from app.schemas.generate import (
    FetchedDocument,
    KBIngestRequest,
    KBIngestResponse,
    KBStatsResponse,
)

router = APIRouter(tags=["kb"])


def _build_paper_id(url: str, title: str) -> str:
    seed = f"{url}|{title}".encode("utf-8", errors="ignore")
    return hashlib.sha1(seed).hexdigest()[:16]


def _get_store() -> KnowledgeBaseStore:
    settings = get_settings()
    return KnowledgeBaseStore(settings.kb_storage_path)


@router.post("/kb/ingest", response_model=KBIngestResponse)
async def ingest_kb(payload: KBIngestRequest) -> KBIngestResponse:
    settings = get_settings()
    if not settings.kb_enabled:
        raise HTTPException(
            status_code=400,
            detail="KB is disabled by configuration. Set KB_ENABLED=true.",
        )

    documents: list[FetchedDocument] = []
    for item in payload.documents:
        url = item.url.strip() or f"kb://{_build_paper_id('', item.title)}"
        documents.append(
            FetchedDocument(
                paperId=_build_paper_id(url, item.title),
                title=item.title.strip(),
... # 省略 40 行 ...
        status="success",
        ingestedDocuments=len(documents),
        persistedChunks=persisted,
        totalChunks=stats["totalChunks"],
        totalPapers=stats["totalPapers"],
        storagePath=settings.kb_storage_path,
    )


@router.get("/kb/stats", response_model=KBStatsResponse)
async def kb_stats() -> KBStatsResponse:
    settings = get_settings()
    store = _get_store()
    stats = store.stats()
    return KBStatsResponse(
        status="success",
        totalChunks=stats["totalChunks"],
        totalPapers=stats["totalPapers"],
        storagePath=settings.kb_storage_path,
    )
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/api/routes_mcp.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `fastapi -> APIRouter, Depends, HTTPException`
- `app.core.config -> get_settings`
- `app.mcp.adapter -> MCPAdapter, MCPAdapterError, MCPResourceDescriptor`
- `app.orchestrator.runtime -> orchestrator`
- `app.rag.kb_store -> KnowledgeBaseStore`
- `app.schemas.mcp -> MCPCallRequest, MCPCallResponse, MCPListResourcesResponse, MCPListToolsResponse, MCPReadResourceRequest, MCPReadResourceResponse, MCPRPCError, MCPRPCRequest, MCPRPCResponse, MCPResourceDescriptor, MCPToolDescriptor`
- `app.skills.factory -> build_default_skill_registry`

**结构概览**
- 顶层函数数量：`6`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `get_mcp_adapter`

**定义位置** `app/api/routes_mcp.py:25`

**函数签名**
```python
def get_mcp_adapter() -> MCPAdapter
```

**作用说明**
获取器函数：返回对象或状态。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`MCPAdapter`。

**执行流程（按源码顺序）**
- 1. 赋值：`settings = get_settings()`。
- 2. 赋值：`kb_store = KnowledgeBaseStore(settings.kb_storage_path)`。
- 3. 赋值：`adapter = MCPAdapter(build_default_skill_registry(agent_runner=orchestrator.run))`。
- 4. 执行表达式：`adapter.register_resource(MCPResourceDescriptor(uri='resource://skills/catalog', name='skills.catalog', description='Reusable skill descr...`。
- 5. 执行表达式：`adapter.register_resource(MCPResourceDescriptor(uri='resource://kb/stats', name='kb.stats', description='Persistent external knowledge ba...`。
- 6. 执行表达式：`adapter.register_resource(MCPResourceDescriptor(uri='resource://tools/metrics', name='tools.metrics', description='Current tool runtime m...`。
- 7. 执行表达式：`adapter.register_resource(MCPResourceDescriptor(uri='resource://memory/stats', name='memory.stats', description='Episodic memory storage ...`。
- 8. 执行表达式：`adapter.register_resource(MCPResourceDescriptor(uri='resource://agent/capabilities', name='agent.capabilities', description='Single-agent...`。
- 9. 返回结果：`return adapter`。

**关键局部变量**
- `adapter`、`kb_store`、`settings`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`KnowledgeBaseStore`, `MCPAdapter`, `MCPResourceDescriptor`, `build_default_skill_registry`, `get_settings`, `get_tool_metrics`, `list`, `list_tools`, `register_resource`, `stats`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def get_mcp_adapter() -> MCPAdapter:
    settings = get_settings()
    kb_store = KnowledgeBaseStore(settings.kb_storage_path)
    adapter = MCPAdapter(build_default_skill_registry(agent_runner=orchestrator.run))

    adapter.register_resource(
        MCPResourceDescriptor(
            uri="resource://skills/catalog",
            name="skills.catalog",
            description="Reusable skill descriptors for retrieve/fetch/compose/validate.",
            tags=("skills", "catalog"),
        ),
        loader=lambda: {
            "skills": [
                {
                    "name": item.name,
                    "description": item.description,
                    "version": item.version,
                    "tags": list(item.tags),
                    "inputKeys": list(item.input_keys),
                }
                for item in adapter.list_tools()
            ]
        },
    )
    adapter.register_resource(
        MCPResourceDescriptor(
            uri="resource://kb/stats",
            name="kb.stats",
            description="Persistent external knowledge base stats.",
            tags=("kb", "stats"),
        ),
        loader=lambda: {
            "kbEnabled": settings.kb_enabled,
            "storagePath": settings.kb_storage_path,
            **kb_store.stats(),
        },
    )
    adapter.register_resource(
        MCPResourceDescriptor(
            uri="resource://tools/metrics",
            name="tools.metrics",
            description="Current tool runtime metrics from ToolRegistry v2.",
            tags=("tools", "metrics"),
        ),
... # 省略 17 行 ...
            uri="resource://agent/capabilities",
            name="agent.capabilities",
            description="Single-agent pipeline capabilities exposed through MCP.",
            tags=("agent", "capabilities"),
        ),
        loader=lambda: {
            "singleAgent": True,
            "mode": settings.agent_mode,
            "entrySkill": "agent.generate_report",
            "coreStages": [
                "planning",
                "retrieval",
                "summarization",
                "grounding",
                "quality_gate",
                "reporting",
            ],
        },
    )
    return adapter
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `list_mcp_tools`

**定义位置** `app/api/routes_mcp.py:110`

**函数签名**
```python
async def list_mcp_tools(adapter: MCPAdapter = Depends(get_mcp_adapter)) -> MCPListToolsResponse
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `adapter` | `MCPAdapter` | `Depends(get_mcp_adapter)` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`MCPListToolsResponse`。

**执行流程（按源码顺序）**
- 1. 赋值：`tools = [MCPToolDescriptor(name=item.name, description=item.description, version=item.version, tags=list(item.tags), inputKeys=list(item.input_ke...`。
- 2. 返回结果：`return MCPListToolsResponse(status='success', tools=tools)`。

**关键局部变量**
- `tools`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`Depends`, `MCPListToolsResponse`, `MCPToolDescriptor`, `get`, `list`, `list_tools`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
async def list_mcp_tools(adapter: MCPAdapter = Depends(get_mcp_adapter)) -> MCPListToolsResponse:
    tools = [
        MCPToolDescriptor(
            name=item.name,
            description=item.description,
            version=item.version,
            tags=list(item.tags),
            inputKeys=list(item.input_keys),
        )
        for item in adapter.list_tools()
    ]
    return MCPListToolsResponse(status="success", tools=tools)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `call_mcp_tool`

**定义位置** `app/api/routes_mcp.py:125`

**函数签名**
```python
async def call_mcp_tool(payload: MCPCallRequest, adapter: MCPAdapter = Depends(get_mcp_adapter)) -> MCPCallResponse
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `payload` | `MCPCallRequest` | `-` | 请求体对象，通常由 API 层传入。 |
| `adapter` | `MCPAdapter` | `Depends(get_mcp_adapter)` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`MCPCallResponse`。

**执行流程（按源码顺序）**
- 1. 赋值：`tool_name = payload.resolved_name()`。
- 2. 条件分支：`if not tool_name`，真分支 1 条语句，假分支 0 条语句。
- 3. 异常处理：try 语句（except=1，finally=no）。
- 4. 返回结果：`return MCPCallResponse(status='success', tool=tool_name, result=result)`。

**关键局部变量**
- `result`、`status_code`、`tool_name`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=1`、`return=1`。
- 主要调用：`Depends`, `HTTPException`, `MCPCallResponse`, `call_tool`, `post`, `resolved_name`。
- 可能抛出异常（源码中显式 `raise`）：`HTTPException`。

**源码片段（真实代码）**
```python
async def call_mcp_tool(
    payload: MCPCallRequest,
    adapter: MCPAdapter = Depends(get_mcp_adapter),
) -> MCPCallResponse:
    tool_name = payload.resolved_name()
    if not tool_name:
        raise HTTPException(status_code=422, detail="Tool name is empty.")

    try:
        result = adapter.call_tool(tool_name, arguments=payload.arguments)
    except MCPAdapterError as exc:
        status_code = 404 if exc.code == -32001 else 422
        raise HTTPException(status_code=status_code, detail=exc.message) from exc

    return MCPCallResponse(
        status="success",
        tool=tool_name,
        result=result,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `list_mcp_resources`

**定义位置** `app/api/routes_mcp.py:147`

**函数签名**
```python
async def list_mcp_resources(adapter: MCPAdapter = Depends(get_mcp_adapter)) -> MCPListResourcesResponse
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `adapter` | `MCPAdapter` | `Depends(get_mcp_adapter)` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`MCPListResourcesResponse`。

**执行流程（按源码顺序）**
- 1. 赋值：`resources = [MCPResourceDescriptorSchema(uri=item.uri, name=item.name, description=item.description, mimeType=item.mime_type, tags=list(item.tags)) f...`。
- 2. 返回结果：`return MCPListResourcesResponse(status='success', resources=resources)`。

**关键局部变量**
- `resources`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`Depends`, `MCPListResourcesResponse`, `MCPResourceDescriptorSchema`, `get`, `list`, `list_resources`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
async def list_mcp_resources(
    adapter: MCPAdapter = Depends(get_mcp_adapter),
) -> MCPListResourcesResponse:
    resources = [
        MCPResourceDescriptorSchema(
            uri=item.uri,
            name=item.name,
            description=item.description,
            mimeType=item.mime_type,
            tags=list(item.tags),
        )
        for item in adapter.list_resources()
    ]
    return MCPListResourcesResponse(status="success", resources=resources)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `read_mcp_resource`

**定义位置** `app/api/routes_mcp.py:164`

**函数签名**
```python
async def read_mcp_resource(payload: MCPReadResourceRequest, adapter: MCPAdapter = Depends(get_mcp_adapter)) -> MCPReadResourceResponse
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `payload` | `MCPReadResourceRequest` | `-` | 请求体对象，通常由 API 层传入。 |
| `adapter` | `MCPAdapter` | `Depends(get_mcp_adapter)` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`MCPReadResourceResponse`。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=1，finally=no）。
- 2. 返回结果：`return MCPReadResourceResponse(status='success', uri=payload.uri, content=content)`。

**关键局部变量**
- `content`、`status_code`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=1`、`return=1`。
- 主要调用：`Depends`, `HTTPException`, `MCPReadResourceResponse`, `post`, `read_resource`。
- 可能抛出异常（源码中显式 `raise`）：`HTTPException`。

**源码片段（真实代码）**
```python
async def read_mcp_resource(
    payload: MCPReadResourceRequest,
    adapter: MCPAdapter = Depends(get_mcp_adapter),
) -> MCPReadResourceResponse:
    try:
        content = adapter.read_resource(payload.uri)
    except MCPAdapterError as exc:
        status_code = 404 if exc.code == -32004 else 422
        raise HTTPException(status_code=status_code, detail=exc.message) from exc

    return MCPReadResourceResponse(status="success", uri=payload.uri, content=content)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `mcp_rpc`

**定义位置** `app/api/routes_mcp.py:178`

**函数签名**
```python
async def mcp_rpc(payload: MCPRPCRequest, adapter: MCPAdapter = Depends(get_mcp_adapter)) -> MCPRPCResponse
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `payload` | `MCPRPCRequest` | `-` | 请求体对象，通常由 API 层传入。 |
| `adapter` | `MCPAdapter` | `Depends(get_mcp_adapter)` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`MCPRPCResponse`。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=1，finally=no）。

**关键局部变量**
- `result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=1`、`return=2`。
- 主要调用：`Depends`, `MCPRPCError`, `MCPRPCResponse`, `call_rpc`, `post`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
async def mcp_rpc(
    payload: MCPRPCRequest,
    adapter: MCPAdapter = Depends(get_mcp_adapter),
) -> MCPRPCResponse:
    try:
        result = adapter.call_rpc(method=payload.method, params=payload.params)
        return MCPRPCResponse(
            jsonrpc="2.0",
            id=payload.id,
            result=result,
            error=None,
        )
    except MCPAdapterError as exc:
        return MCPRPCResponse(
            jsonrpc="2.0",
            id=payload.id,
            result=None,
            error=MCPRPCError(code=exc.code, message=exc.message),
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`router = APIRouter(tags=['mcp'])`。

**模块级源码片段**
```python
from fastapi import APIRouter, Depends, HTTPException

from app.core.config import get_settings
from app.mcp.adapter import MCPAdapter, MCPAdapterError, MCPResourceDescriptor
from app.orchestrator.runtime import orchestrator
from app.rag.kb_store import KnowledgeBaseStore
from app.schemas.mcp import (
    MCPCallRequest,
    MCPCallResponse,
    MCPListResourcesResponse,
    MCPListToolsResponse,
    MCPReadResourceRequest,
    MCPReadResourceResponse,
    MCPRPCError,
    MCPRPCRequest,
    MCPRPCResponse,
    MCPResourceDescriptor as MCPResourceDescriptorSchema,
    MCPToolDescriptor,
)
from app.skills.factory import build_default_skill_registry

router = APIRouter(tags=["mcp"])


def get_mcp_adapter() -> MCPAdapter:
    settings = get_settings()
    kb_store = KnowledgeBaseStore(settings.kb_storage_path)
    adapter = MCPAdapter(build_default_skill_registry(agent_runner=orchestrator.run))

    adapter.register_resource(
        MCPResourceDescriptor(
            uri="resource://skills/catalog",
            name="skills.catalog",
            description="Reusable skill descriptors for retrieve/fetch/compose/validate.",
            tags=("skills", "catalog"),
        ),
        loader=lambda: {
            "skills": [
                {
                    "name": item.name,
                    "description": item.description,
                    "version": item.version,
                    "tags": list(item.tags),
                    "inputKeys": list(item.input_keys),
                }
... # 省略 131 行 ...
@router.post("/mcp/rpc", response_model=MCPRPCResponse)
async def mcp_rpc(
    payload: MCPRPCRequest,
    adapter: MCPAdapter = Depends(get_mcp_adapter),
) -> MCPRPCResponse:
    try:
        result = adapter.call_rpc(method=payload.method, params=payload.params)
        return MCPRPCResponse(
            jsonrpc="2.0",
            id=payload.id,
            result=result,
            error=None,
        )
    except MCPAdapterError as exc:
        return MCPRPCResponse(
            jsonrpc="2.0",
            id=payload.id,
            result=None,
            error=MCPRPCError(code=exc.code, message=exc.message),
        )
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/api/routes_memory.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `fastapi -> APIRouter, Query`
- `app.core.config -> get_settings`
- `app.orchestrator.runtime -> orchestrator`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `memory_stats`

**定义位置** `app/api/routes_memory.py:10`

**函数签名**
```python
async def memory_stats(namespace: str | None = Query(default=None, min_length=1, max_length=120)) -> dict[str, object]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `namespace` | `str | None` | `Query(default=None, min_length=1, max_length=120)` | 命名空间，用于区分不同记忆域。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 赋值：`settings = get_settings()`。
- 2. 赋值：`scoped_namespace = namespace.strip() if namespace else None`。
- 3. 返回结果：`return {'status': 'success', 'enabled': settings.memory_enabled, 'storagePath': settings.memory_storage_path, 'namespace': scoped_namespace, 'st...`。

**关键局部变量**
- `scoped_namespace`、`settings`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`Query`, `get`, `get_settings`, `stats`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
async def memory_stats(
    namespace: str | None = Query(default=None, min_length=1, max_length=120),
) -> dict[str, object]:
    settings = get_settings()
    scoped_namespace = namespace.strip() if namespace else None
    return {
        "status": "success",
        "enabled": settings.memory_enabled,
        "storagePath": settings.memory_storage_path,
        "namespace": scoped_namespace,
        "stats": orchestrator.memory_manager.stats(namespace=scoped_namespace),
    }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `memory_recall`

**定义位置** `app/api/routes_memory.py:25`

**函数签名**
```python
async def memory_recall(topic: str = Query(..., min_length=3, max_length=300), language: str = Query(default='zh', pattern='^(zh|en)$'), namespace: str = Query(default='global', min_length=1, max_length=120), limit: int = Query(default=5, ge=1, le=20)) -> dict[str, object]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `Query(..., min_length=3, max_length=300)` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `Query(default='zh', pattern='^(zh|en)$')` | 语言参数（通常是 `zh` 或 `en`）。 |
| `namespace` | `str` | `Query(default='global', min_length=1, max_length=120)` | 命名空间，用于区分不同记忆域。 |
| `limit` | `int` | `Query(default=5, ge=1, le=20)` | 数量上限参数。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 赋值：`settings = get_settings()`。
- 2. 赋值：`(items, hints) = orchestrator.memory_manager.recall(topic=topic, language=language, namespace=namespace.strip() or 'global', limit=limit, min_score=settin...`。
- 3. 返回结果：`return {'status': 'success', 'enabled': settings.memory_enabled, 'namespace': namespace, 'topic': topic, 'recalledCount': len(items), 'queryHint...`。

**关键局部变量**
- `hints`、`items`、`settings`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`Query`, `get`, `get_settings`, `len`, `model_dump`, `recall`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
async def memory_recall(
    topic: str = Query(..., min_length=3, max_length=300),
    language: str = Query(default="zh", pattern="^(zh|en)$"),
    namespace: str = Query(default="global", min_length=1, max_length=120),
    limit: int = Query(default=5, ge=1, le=20),
) -> dict[str, object]:
    settings = get_settings()
    items, hints = orchestrator.memory_manager.recall(
        topic=topic,
        language=language,
        namespace=namespace.strip() or "global",
        limit=limit,
        min_score=settings.memory_recall_min_score,
        query_hint_limit=settings.memory_query_hint_limit,
    )
    return {
        "status": "success",
        "enabled": settings.memory_enabled,
        "namespace": namespace,
        "topic": topic,
        "recalledCount": len(items),
        "queryHintCount": len(hints),
        "queryHints": hints,
        "items": [item.model_dump() for item in items],
    }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`router = APIRouter(tags=['memory'])`。

**模块级源码片段**
```python
from fastapi import APIRouter, Query

from app.core.config import get_settings
from app.orchestrator.runtime import orchestrator

router = APIRouter(tags=["memory"])


@router.get("/memory/stats")
async def memory_stats(
    namespace: str | None = Query(default=None, min_length=1, max_length=120),
) -> dict[str, object]:
    settings = get_settings()
    scoped_namespace = namespace.strip() if namespace else None
    return {
        "status": "success",
        "enabled": settings.memory_enabled,
        "storagePath": settings.memory_storage_path,
        "namespace": scoped_namespace,
        "stats": orchestrator.memory_manager.stats(namespace=scoped_namespace),
    }


@router.get("/memory/recall")
async def memory_recall(
    topic: str = Query(..., min_length=3, max_length=300),
    language: str = Query(default="zh", pattern="^(zh|en)$"),
    namespace: str = Query(default="global", min_length=1, max_length=120),
    limit: int = Query(default=5, ge=1, le=20),
) -> dict[str, object]:
    settings = get_settings()
    items, hints = orchestrator.memory_manager.recall(
        topic=topic,
        language=language,
        namespace=namespace.strip() or "global",
        limit=limit,
        min_score=settings.memory_recall_min_score,
        query_hint_limit=settings.memory_query_hint_limit,
    )
    return {
        "status": "success",
        "enabled": settings.memory_enabled,
        "namespace": namespace,
        "topic": topic,
        "recalledCount": len(items),
        "queryHintCount": len(hints),
        "queryHints": hints,
        "items": [item.model_dump() for item in items],
    }
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/api/routes_tools.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `fastapi -> APIRouter`
- `app.orchestrator.runtime -> orchestrator`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `tool_metrics`

**定义位置** `app/api/routes_tools.py:9`

**函数签名**
```python
async def tool_metrics() -> dict[str, object]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return {'status': 'success', 'metrics': orchestrator.get_tool_metrics()}`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`get`, `get_tool_metrics`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
async def tool_metrics() -> dict[str, object]:
    return {
        "status": "success",
        "metrics": orchestrator.get_tool_metrics(),
    }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `reset_tool_metrics`

**定义位置** `app/api/routes_tools.py:17`

**函数签名**
```python
async def reset_tool_metrics() -> dict[str, str]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`dict[str, str]`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`orchestrator.reset_tool_metrics()`。
- 2. 返回结果：`return {'status': 'success'}`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`post`, `reset_tool_metrics`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
async def reset_tool_metrics() -> dict[str, str]:
    orchestrator.reset_tool_metrics()
    return {"status": "success"}
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`router = APIRouter(tags=['tools'])`。

**模块级源码片段**
```python
from fastapi import APIRouter

from app.orchestrator.runtime import orchestrator

router = APIRouter(tags=["tools"])


@router.get("/tools/metrics")
async def tool_metrics() -> dict[str, object]:
    return {
        "status": "success",
        "metrics": orchestrator.get_tool_metrics(),
    }


@router.post("/tools/metrics/reset")
async def reset_tool_metrics() -> dict[str, str]:
    orchestrator.reset_tool_metrics()
    return {"status": "success"}

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

## 本章实操建议
建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。
