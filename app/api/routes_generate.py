"""
模块说明：
- 职责：HTTP 路由与请求入口，负责参数接收、调用下游服务、返回响应。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - generate_report
"""


from fastapi import APIRouter, HTTPException

from app.orchestrator.runtime import orchestrator
from app.schemas.generate import GenerateRequest, GenerateResponse

router = APIRouter(tags=["generate"])


@router.post("/generate", response_model=GenerateResponse)
async def generate_report(payload: GenerateRequest) -> GenerateResponse:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - payload: GenerateRequest，默认=无默认值，说明：请求体或业务载荷对象，通常来自 API 层输入。
    - 输出数据结构：GenerateResponse
    - 执行步骤：
      1. 表达式执行：'Business function "generate_report".'
      2. 异常处理：try/except 分支控制
    """


    try:
        return orchestrator.run(payload)
    except Exception as exc:  # pragma: no cover - defensive fallback
        raise HTTPException(status_code=500, detail=f"Generation failed: {exc}") from exc
