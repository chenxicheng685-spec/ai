"""
模块说明：
- 职责：HTTP 路由与请求入口，负责参数接收、调用下游服务、返回响应。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - _build_paper_id
  - _get_store
  - ingest_kb
  - kb_stats
"""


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
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - url: str，默认=无默认值，说明：由调用方提供的业务参数。
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/api/routes_kb.py".'
      2. 变量赋值：seed <- f'{url}|{title}'.encode('utf-8', errors='ignore')
      3. 结果返回：return hashlib.sha1(seed).hexdigest()[:16]
    """


    seed = f"{url}|{title}".encode("utf-8", errors="ignore")
    return hashlib.sha1(seed).hexdigest()[:16]


def _get_store() -> KnowledgeBaseStore:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：KnowledgeBaseStore
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/api/routes_kb.py".'
      2. 变量赋值：settings <- get_settings()
      3. 结果返回：return KnowledgeBaseStore(settings.kb_storage_path)
    """


    settings = get_settings()
    return KnowledgeBaseStore(settings.kb_storage_path)


@router.post("/kb/ingest", response_model=KBIngestResponse)
async def ingest_kb(payload: KBIngestRequest) -> KBIngestResponse:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - payload: KBIngestRequest，默认=无默认值，说明：请求体或业务载荷对象，通常来自 API 层输入。
    - 输出数据结构：KBIngestResponse
    - 执行步骤：
      1. 表达式执行：'Business function "ingest_kb".'
      2. 变量赋值：settings <- get_settings()
      3. 条件判断：if not settings.kb_enabled
      4. AnnAssign 语句
      5. 循环处理：for item in payload.documents
      6. 变量赋值：chunker <- Chunker()
    """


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


@router.get("/kb/stats", response_model=KBStatsResponse)
async def kb_stats() -> KBStatsResponse:
    """
    函数说明：
    - 作用：API 路由处理函数，接收请求参数并返回结构化响应。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：KBStatsResponse
    - 执行步骤：
      1. 表达式执行：'Business function "kb_stats".'
      2. 变量赋值：settings <- get_settings()
      3. 变量赋值：store <- _get_store()
      4. 变量赋值：stats <- store.stats()
      5. 结果返回：return KBStatsResponse(status='success', totalChunks=stats['totalChunks'], totalPapers=stats['totalPapers'], storagePath=settings.kb_storage_path)
    """


    settings = get_settings()
    store = _get_store()
    stats = store.stats()
    return KBStatsResponse(
        status="success",
        totalChunks=stats["totalChunks"],
        totalPapers=stats["totalPapers"],
        storagePath=settings.kb_storage_path,
    )
