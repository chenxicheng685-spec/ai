from __future__ import annotations

from collections import defaultdict

from app.core.config import get_settings
from app.schemas.generate import EvidenceItem


def _normalize_scores(items: list[EvidenceItem]) -> dict[str, float]:
    if not items:
        return {}
    max_score = max(item.score for item in items)
    if max_score <= 0:
        return {item.chunkId: 0.0 for item in items}
    return {item.chunkId: item.score / max_score for item in items}


class HybridRanker:
    """Blend lexical and vector evidence scores with paper-level diversity."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def merge(
        self,
        *,
        lexical: list[EvidenceItem],
        vector: list[EvidenceItem],
    ) -> list[EvidenceItem]:
        mode = self.settings.retrieval_mode.strip().lower()
        if mode == "lexical":
            return self._limit_per_paper(lexical, top_k=self.settings.rag_top_k)
        if mode == "vector":
            if not vector and lexical:
                return self._limit_per_paper(lexical, top_k=self.settings.rag_top_k)
            return self._limit_per_paper(vector, top_k=self.settings.rag_top_k)

        alpha = min(1.0, max(0.0, self.settings.hybrid_alpha))
        lexical_norm = _normalize_scores(lexical)
        vector_norm = _normalize_scores(vector)
        by_chunk: dict[str, EvidenceItem] = {}
        blended_scores: dict[str, float] = {}

        for item in lexical:
            by_chunk[item.chunkId] = item
            blended_scores[item.chunkId] = (1 - alpha) * lexical_norm.get(item.chunkId, 0.0)

        for item in vector:
            if item.chunkId not in by_chunk:
                by_chunk[item.chunkId] = item
                blended_scores[item.chunkId] = 0.0
            blended_scores[item.chunkId] += alpha * vector_norm.get(item.chunkId, 0.0)

        merged = []
        for chunk_id, item in by_chunk.items():
            merged.append(
                item.model_copy(
                    update={
                        "score": round(blended_scores.get(chunk_id, 0.0), 4),
                        "retrievalMethod": "hybrid",
                    }
                )
            )
        merged.sort(key=lambda item: item.score, reverse=True)
        return self._limit_per_paper(merged, top_k=self.settings.rag_top_k)

    def _limit_per_paper(self, items: list[EvidenceItem], top_k: int) -> list[EvidenceItem]:
        per_paper_limit = max(1, self.settings.rag_per_paper_limit)
        counts: dict[str, int] = defaultdict(int)
        selected: list[EvidenceItem] = []
        for item in items:
            if counts[item.paperId] >= per_paper_limit:
                continue
            counts[item.paperId] += 1
            selected.append(item)
            if len(selected) >= max(1, top_k):
                break
        return selected
