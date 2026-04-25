import hashlib

from app.core.config import get_settings
from app.schemas.generate import DocumentChunk, FetchedDocument


def _build_chunk_id(paper_id: str, order: int, text: str) -> str:
    seed = f"{paper_id}|{order}|{text[:80]}".encode("utf-8", errors="ignore")
    return hashlib.sha1(seed).hexdigest()[:20]


class Chunker:
    """Split fetched documents into overlapping text chunks."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def chunk_documents(self, documents: list[FetchedDocument]) -> list[DocumentChunk]:
        chunks: list[DocumentChunk] = []
        max_chars = max(120, self.settings.rag_chunk_max_chars)
        overlap = max(0, min(self.settings.rag_chunk_overlap_chars, max_chars // 2))
        stride = max(1, max_chars - overlap)

        for document in documents:
            content = document.content.strip()
            if not content:
                continue
            if len(content) <= max_chars:
                chunks.append(
                    DocumentChunk(
                        chunkId=_build_chunk_id(document.paperId, 0, content),
                        paperId=document.paperId,
                        title=document.title,
                        url=document.url,
                        doi=document.doi,
                        year=document.year,
                        source=document.source,
                        text=content,
                        order=0,
                    )
                )
                continue

            order = 0
            start = 0
            while start < len(content):
                end = min(len(content), start + max_chars)
                text = content[start:end].strip()
                if text:
                    chunks.append(
                        DocumentChunk(
                            chunkId=_build_chunk_id(document.paperId, order, text),
                            paperId=document.paperId,
                            title=document.title,
                            url=document.url,
                            doi=document.doi,
                            year=document.year,
                            source=document.source,
                            text=text,
                            order=order,
                        )
                    )
                    order += 1
                if end >= len(content):
                    break
                start += stride
        return chunks

