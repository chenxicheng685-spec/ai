"""
模块说明：
- 职责：HTTP 路由与请求入口，负责参数接收、调用下游服务、返回响应。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - memory_stats
  - memory_recall
"""


from fastapi import APIRouter, Query

from app.core.config import get_settings
from app.orchestrator.runtime import orchestrator

router = APIRouter(tags=["memory"])


@router.get("/memory/stats")
async def memory_stats(
    namespace: str | None = Query(default=None, min_length=1, max_length=120),
) -> dict[str, object]:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - namespace: str | None，默认=Query(default=None, min_length=1, max_length=120)，说明：命名空间标识，用于隔离记忆或索引数据。
    - 输出数据结构：dict[str, object]
    - 执行步骤：
      1. 表达式执行：'Business function "memory_stats".'
      2. 变量赋值：settings <- get_settings()
      3. 变量赋值：scoped_namespace <- namespace.strip() if namespace else None
      4. 结果返回：return {'status': 'success', 'enabled': settings.memory_enabled, 'storagePath': settings.memory_storage_path, 'namespace': scoped_namespace, 'stats': orchestrator.memory_manager.stats(namespace=scoped_namespace)}
    """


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
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - topic: str，默认=Query(..., min_length=3, max_length=300)，说明：用户主题输入，用于检索和写作主线。
      - language: str，默认=Query(default='zh', pattern='^(zh|en)$')，说明：由调用方提供的业务参数。
      - namespace: str，默认=Query(default='global', min_length=1, max_length=120)，说明：命名空间标识，用于隔离记忆或索引数据。
      - limit: int，默认=Query(default=5, ge=1, le=20)，说明：数量上限控制参数。
    - 输出数据结构：dict[str, object]
    - 执行步骤：
      1. 表达式执行：'Business function "memory_recall".'
      2. 变量赋值：settings <- get_settings()
      3. 变量赋值：(items, hints) <- orchestrator.memory_manager.recall(topic=topic, language=language, namespace=namespace.strip() or 'global', limit=limit, min_score=settings.memory_recall_min_score, query_hint_limit=settings.memory_query_hint_limit)
      4. 结果返回：return {'status': 'success', 'enabled': settings.memory_enabled, 'namespace': namespace, 'topic': topic, 'recalledCount': len(items), 'queryHintCount': len(hints), 'queryHints': hints, 'items': [item.model_dump() for item in items]}
    """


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
