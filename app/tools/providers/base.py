from typing import Protocol

from app.schemas.generate import ReferenceCandidate


class SearchProvider(Protocol):
    name: str

    def search(self, query: str, depth: int) -> list[ReferenceCandidate]:
        """Return candidate papers for one query."""

