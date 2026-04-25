from app.core.config import get_settings
from app.rag.hybrid_ranker import HybridRanker
from app.schemas.generate import EvidenceItem


def _evidence(chunk_id: str, paper_id: str, score: float, method: str) -> EvidenceItem:
    return EvidenceItem(
        chunkId=chunk_id,
        paperId=paper_id,
        title=f"title-{chunk_id}",
        url=f"https://example.org/{chunk_id}",
        doi=None,
        year=2024,
        source="mock",
        query="medical llm diagnosis",
        score=score,
        snippet=f"snippet-{chunk_id}",
        retrievalMethod=method,
    )


def _reset_settings() -> None:
    get_settings.cache_clear()


def test_hybrid_ranker_lexical_mode(monkeypatch) -> None:
    monkeypatch.setenv("RETRIEVAL_MODE", "lexical")
    monkeypatch.setenv("RAG_TOP_K", "3")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "1")
    _reset_settings()

    ranker = HybridRanker()
    lexical = [
        _evidence("c1", "p1", 0.9, "lexical"),
        _evidence("c2", "p1", 0.8, "lexical"),
        _evidence("c3", "p2", 0.7, "lexical"),
    ]
    vector = [_evidence("v1", "p3", 0.95, "vector")]

    merged = ranker.merge(lexical=lexical, vector=vector)
    assert [item.chunkId for item in merged] == ["c1", "c3"]
    _reset_settings()


def test_hybrid_ranker_hybrid_mode_prefers_combined_signal(monkeypatch) -> None:
    monkeypatch.setenv("RETRIEVAL_MODE", "hybrid")
    monkeypatch.setenv("HYBRID_ALPHA", "0.6")
    monkeypatch.setenv("RAG_TOP_K", "5")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "2")
    _reset_settings()

    ranker = HybridRanker()
    lexical = [
        _evidence("c1", "p1", 0.9, "lexical"),
        _evidence("c2", "p2", 0.5, "lexical"),
    ]
    vector = [
        _evidence("c2", "p2", 0.95, "vector"),
        _evidence("c3", "p3", 0.7, "vector"),
    ]
    merged = ranker.merge(lexical=lexical, vector=vector)

    assert merged[0].chunkId == "c2"
    assert all(item.retrievalMethod == "hybrid" for item in merged)
    _reset_settings()

