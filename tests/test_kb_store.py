from app.rag.kb_store import KnowledgeBaseStore
from app.schemas.generate import DocumentChunk


def _chunk(chunk_id: str, paper_id: str, text: str) -> DocumentChunk:
    return DocumentChunk(
        chunkId=chunk_id,
        paperId=paper_id,
        title=f"title-{paper_id}",
        url=f"https://example.org/{paper_id}",
        doi=None,
        year=2024,
        source="external",
        text=text,
        order=0,
    )


def test_kb_store_upsert_load_and_stats(tmp_path) -> None:
    store_path = tmp_path / "kb" / "chunks.jsonl"
    store = KnowledgeBaseStore(str(store_path))

    added = store.upsert_chunks(
        [
            _chunk("c-1", "p-1", "first chunk text"),
            _chunk("c-2", "p-2", "second chunk text"),
        ]
    )
    assert added == 2

    added_again = store.upsert_chunks([_chunk("c-1", "p-1", "first chunk text")])
    assert added_again == 0

    loaded = store.load_chunks()
    assert len(loaded) == 2
    assert {item.chunkId for item in loaded} == {"c-1", "c-2"}

    loaded_limited = store.load_chunks(limit=1)
    assert len(loaded_limited) == 1

    stats = store.stats()
    assert stats["totalChunks"] == 2
    assert stats["totalPapers"] == 2

