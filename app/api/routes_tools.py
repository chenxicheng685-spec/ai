"""
模块说明：
- 职责：HTTP 路由与请求入口，负责参数接收、调用下游服务、返回响应。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - tool_metrics
  - reset_tool_metrics
"""


from fastapi import APIRouter

from app.orchestrator.runtime import orchestrator

router = APIRouter(tags=["tools"])


@router.get("/tools/metrics")
async def tool_metrics() -> dict[str, object]:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：dict[str, object]
    - 执行步骤：
      1. 表达式执行：'Business function "tool_metrics".'
      2. 结果返回：return {'status': 'success', 'metrics': orchestrator.get_tool_metrics()}
    """


    return {
        "status": "success",
        "metrics": orchestrator.get_tool_metrics(),
    }


@router.post("/tools/metrics/reset")
async def reset_tool_metrics() -> dict[str, str]:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：dict[str, str]
    - 执行步骤：
      1. 表达式执行：'Business function "reset_tool_metrics".'
      2. 表达式执行：orchestrator.reset_tool_metrics()
      3. 结果返回：return {'status': 'success'}
    """


    orchestrator.reset_tool_metrics()
    return {"status": "success"}

