from fastapi import APIRouter, HTTPException

from app.orchestrator.pipeline import AgentOrchestrator
from app.schemas.generate import GenerateRequest, GenerateResponse

router = APIRouter(tags=["generate"])
orchestrator = AgentOrchestrator()


@router.post("/generate", response_model=GenerateResponse)
async def generate_report(payload: GenerateRequest) -> GenerateResponse:
    try:
        return orchestrator.run(payload)
    except Exception as exc:  # pragma: no cover - defensive fallback
        raise HTTPException(status_code=500, detail=f"Generation failed: {exc}") from exc

