"""
模块说明：
- 职责：业务模块，承担项目中的特定职责。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - 无显式顶层入口。
"""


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
