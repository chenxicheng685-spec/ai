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
    settings = get_settings()
    store = _get_store()
    stats = store.stats()
    return KBStatsResponse(
        status="success",
        totalChunks=stats["totalChunks"],
        totalPapers=stats["totalPapers"],
        storagePath=settings.kb_storage_path,
    )
