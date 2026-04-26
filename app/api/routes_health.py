"""
模块说明：
- 职责：HTTP 路由与请求入口，负责参数接收、调用下游服务、返回响应。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - health_check
"""


from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check() -> dict[str, str]:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：dict[str, str]
    - 执行步骤：
      1. 表达式执行：'Business function "health_check".'
      2. 变量赋值：settings <- get_settings()
      3. 结果返回：return {'status': 'ok', 'env': settings.app_env}
    """


    settings = get_settings()
    return {"status": "ok", "env": settings.app_env}

