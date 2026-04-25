from __future__ import annotations

import json
from pathlib import Path
from threading import Lock

from app.schemas.generate import DocumentChunk


class KnowledgeBaseStore:
    """Simple JSONL-based persistent store for external knowledge chunks."""

    def __init__(self, storage_path: str) -> None:
        self.path = Path(storage_path)
        self._lock = Lock()

    def _ensure_parent_dir(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _read_existing_chunk_ids(self) -> set[str]:
        if not self.path.exists():
            return set()

        chunk_ids: set[str] = set()
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    payload = json.loads(line)
                except json.JSONDecodeError:
                    continue
                chunk_id = payload.get("chunkId")
                if isinstance(chunk_id, str) and chunk_id:
                    chunk_ids.add(chunk_id)
        return chunk_ids

    def upsert_chunks(self, chunks: list[DocumentChunk]) -> int:
        """Append new chunks that are not already present by chunkId."""
        if not chunks:
            return 0

        with self._lock:
            self._ensure_parent_dir()
            existing_ids = self._read_existing_chunk_ids()
            added = 0
            with self.path.open("a", encoding="utf-8") as handle:
                for chunk in chunks:
                    if chunk.chunkId in existing_ids:
                        continue
                    handle.write(json.dumps(chunk.model_dump(), ensure_ascii=False) + "\n")
                    existing_ids.add(chunk.chunkId)
                    added += 1
            return added

    def load_chunks(self, limit: int | None = None) -> list[DocumentChunk]:
        if not self.path.exists():
            return []

        capped_limit = None if limit is None else max(1, limit)
        chunks: list[DocumentChunk] = []
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    payload = json.loads(line)
                    chunks.append(DocumentChunk.model_validate(payload))
                except Exception:
                    continue
        if capped_limit is None:
            return chunks
        if len(chunks) <= capped_limit:
            return chunks
        # Keep the newest subset by tail slicing because JSONL appends in order.
        return chunks[-capped_limit:]

    def stats(self) -> dict[str, int]:
        chunks = self.load_chunks()
        return {
            "totalChunks": len(chunks),
            "totalPapers": len({chunk.paperId for chunk in chunks}),
        }

