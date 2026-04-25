from collections import defaultdict

from app.core.config import get_settings
from app.rag.index_store import ChunkIndexStore
from app.schemas.generate import DocumentChunk, EvidenceItem


def _short_snippet(text: str, max_len: int = 260) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= max_len:
        return normalized
    return normalized[: max_len - 3].rstrip() + "..."


class EvidenceRetriever:
    """Retrieve top evidence chunks with paper-level diversity control."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def retrieve(
        self,
        *,
        query: str,
        chunks: list[DocumentChunk],
    ) -> list[EvidenceItem]:
        if not chunks:
            return []
        index = ChunkIndexStore(chunks)
        scored = index.search(query=query, top_k=max(self.settings.rag_top_k * 3, 12))

        per_paper_limit = max(1, self.settings.rag_per_paper_limit)
        counts_by_paper: dict[str, int] = defaultdict(int)
        evidence: list[EvidenceItem] = []
        for chunk, score in scored:
            if score < self.settings.rag_min_score:
                continue
            if counts_by_paper[chunk.paperId] >= per_paper_limit:
                continue
            counts_by_paper[chunk.paperId] += 1
            evidence.append(
                EvidenceItem(
                    chunkId=chunk.chunkId,
                    paperId=chunk.paperId,
                    title=chunk.title,
                    url=chunk.url,
                    doi=chunk.doi,
                    year=chunk.year,
                    source=chunk.source,
                    query=query,
                    score=round(score, 4),
                    snippet=_short_snippet(chunk.text),
                    retrievalMethod="lexical",
                )
            )
            if len(evidence) >= self.settings.rag_top_k:
                break
        return evidence
