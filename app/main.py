from fastapi import FastAPI

from app.api.routes_generate import router as generate_router
from app.api.routes_health import router as health_router
from app.api.routes_kb import router as kb_router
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
