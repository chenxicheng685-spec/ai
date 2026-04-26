"""
模块说明：
- 职责：HTTP 路由与请求入口，负责参数接收、调用下游服务、返回响应。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：包含 FastAPI `Depends`，使用依赖注入装配服务对象。；通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - get_mcp_adapter
  - list_mcp_tools
  - call_mcp_tool
  - list_mcp_resources
  - read_mcp_resource
  - mcp_rpc
"""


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
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：MCPAdapter
    - 执行步骤：
      1. 表达式执行：'Business function "get_mcp_adapter".'
      2. 变量赋值：settings <- get_settings()
      3. 变量赋值：kb_store <- KnowledgeBaseStore(settings.kb_storage_path)
      4. 变量赋值：adapter <- MCPAdapter(build_default_skill_registry(agent_runner=orchestrator.run))
      5. 表达式执行：adapter.register_resource(MCPResourceDescriptor(uri='resource://skills/catalog', name='skills.catalog', description='Reusable skill descriptors for retrieve/fetch/compose/validate.', tags=('skills', 'catalog')), loader=lambda: {'skills': [{'name': item.name, 'description': item.description, 'version': item.version, 'tags': list(item.tags), 'inputKeys': list(item.input_keys)} for item in adapter.list_tools()]})
      6. 表达式执行：adapter.register_resource(MCPResourceDescriptor(uri='resource://kb/stats', name='kb.stats', description='Persistent external knowledge base stats.', tags=('kb', 'stats')), loader=lambda: {'kbEnabled': settings.kb_enabled, 'storagePath': settings.kb_storage_path, **kb_store.stats()})
    """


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
        loader=lambda: {"metrics": orchestrator.get_tool_metrics()},
    )
    adapter.register_resource(
        MCPResourceDescriptor(
            uri="resource://memory/stats",
            name="memory.stats",
            description="Episodic memory storage stats for single-agent runs.",
            tags=("memory", "stats"),
        ),
        loader=lambda: {
            "enabled": settings.memory_enabled,
            "storagePath": settings.memory_storage_path,
            **orchestrator.memory_manager.stats(),
        },
    )
    adapter.register_resource(
        MCPResourceDescriptor(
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


@router.get("/mcp/tools", response_model=MCPListToolsResponse)
async def list_mcp_tools(adapter: MCPAdapter = Depends(get_mcp_adapter)) -> MCPListToolsResponse:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - adapter 通过 FastAPI Depends 注入：Depends(get_mcp_adapter)
    - 输入数据结构：
      - adapter: MCPAdapter，默认=Depends(get_mcp_adapter)，说明：由调用方提供的业务参数。
    - 输出数据结构：MCPListToolsResponse
    - 执行步骤：
      1. 表达式执行：'Business function "list_mcp_tools".'
      2. 变量赋值：tools <- [MCPToolDescriptor(name=item.name, description=item.description, version=item.version, tags=list(item.tags), inputKeys=list(item.input_keys)) for item in adapter.list_tools()]
      3. 结果返回：return MCPListToolsResponse(status='success', tools=tools)
    """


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


@router.post("/mcp/call", response_model=MCPCallResponse)
async def call_mcp_tool(
    payload: MCPCallRequest,
    adapter: MCPAdapter = Depends(get_mcp_adapter),
) -> MCPCallResponse:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - adapter 通过 FastAPI Depends 注入：Depends(get_mcp_adapter)
    - 输入数据结构：
      - payload: MCPCallRequest，默认=无默认值，说明：请求体或业务载荷对象，通常来自 API 层输入。
      - adapter: MCPAdapter，默认=Depends(get_mcp_adapter)，说明：由调用方提供的业务参数。
    - 输出数据结构：MCPCallResponse
    - 执行步骤：
      1. 表达式执行：'Business function "call_mcp_tool".'
      2. 变量赋值：tool_name <- payload.resolved_name()
      3. 条件判断：if not tool_name
      4. 异常处理：try/except 分支控制
      5. 结果返回：return MCPCallResponse(status='success', tool=tool_name, result=result)
    """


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


@router.get("/mcp/resources", response_model=MCPListResourcesResponse)
async def list_mcp_resources(
    adapter: MCPAdapter = Depends(get_mcp_adapter),
) -> MCPListResourcesResponse:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - adapter 通过 FastAPI Depends 注入：Depends(get_mcp_adapter)
    - 输入数据结构：
      - adapter: MCPAdapter，默认=Depends(get_mcp_adapter)，说明：由调用方提供的业务参数。
    - 输出数据结构：MCPListResourcesResponse
    - 执行步骤：
      1. 表达式执行：'Business function "list_mcp_resources".'
      2. 变量赋值：resources <- [MCPResourceDescriptorSchema(uri=item.uri, name=item.name, description=item.description, mimeType=item.mime_type, tags=list(item.tags)) for item in adapter.list_resources()]
      3. 结果返回：return MCPListResourcesResponse(status='success', resources=resources)
    """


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


@router.post("/mcp/resources/read", response_model=MCPReadResourceResponse)
async def read_mcp_resource(
    payload: MCPReadResourceRequest,
    adapter: MCPAdapter = Depends(get_mcp_adapter),
) -> MCPReadResourceResponse:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - adapter 通过 FastAPI Depends 注入：Depends(get_mcp_adapter)
    - 输入数据结构：
      - payload: MCPReadResourceRequest，默认=无默认值，说明：请求体或业务载荷对象，通常来自 API 层输入。
      - adapter: MCPAdapter，默认=Depends(get_mcp_adapter)，说明：由调用方提供的业务参数。
    - 输出数据结构：MCPReadResourceResponse
    - 执行步骤：
      1. 表达式执行：'Business function "read_mcp_resource".'
      2. 异常处理：try/except 分支控制
      3. 结果返回：return MCPReadResourceResponse(status='success', uri=payload.uri, content=content)
    """


    try:
        content = adapter.read_resource(payload.uri)
    except MCPAdapterError as exc:
        status_code = 404 if exc.code == -32004 else 422
        raise HTTPException(status_code=status_code, detail=exc.message) from exc

    return MCPReadResourceResponse(status="success", uri=payload.uri, content=content)


@router.post("/mcp/rpc", response_model=MCPRPCResponse)
async def mcp_rpc(
    payload: MCPRPCRequest,
    adapter: MCPAdapter = Depends(get_mcp_adapter),
) -> MCPRPCResponse:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - adapter 通过 FastAPI Depends 注入：Depends(get_mcp_adapter)
    - 输入数据结构：
      - payload: MCPRPCRequest，默认=无默认值，说明：请求体或业务载荷对象，通常来自 API 层输入。
      - adapter: MCPAdapter，默认=Depends(get_mcp_adapter)，说明：由调用方提供的业务参数。
    - 输出数据结构：MCPRPCResponse
    - 执行步骤：
      1. 表达式执行：'Business function "mcp_rpc".'
      2. 异常处理：try/except 分支控制
    """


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
