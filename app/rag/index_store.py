import math
from collections import Counter

from app.schemas.generate import DocumentChunk
from app.tools.search_utils import expand_query


def _tokenize(text: str) -> list[str]:
    lowered = text.lower()
    tokens: list[str] = []
    current = []
    for char in lowered:
        if char.isalnum() or "\u4e00" <= char <= "\u9fff":
            current.append(char)
        else:
            if current:
                token = "".join(current)
                if len(token) >= 2:
                    tokens.append(token)
                current = []
    if current:
        token = "".join(current)
        if len(token) >= 2:
            tokens.append(token)
    return tokens


def _cosine_similarity(lhs: Counter[str], rhs: Counter[str]) -> float:
    if not lhs or not rhs:
        return 0.0
    dot = sum(lhs[token] * rhs[token] for token in lhs.keys() & rhs.keys())
    if dot == 0:
        return 0.0
    lhs_norm = math.sqrt(sum(value * value for value in lhs.values()))
    rhs_norm = math.sqrt(sum(value * value for value in rhs.values()))
    if lhs_norm == 0 or rhs_norm == 0:
        return 0.0
    return dot / (lhs_norm * rhs_norm)


class ChunkIndexStore:
    """In-memory lexical vector index for chunk retrieval."""

    def __init__(self, chunks: list[DocumentChunk]) -> None:
        self.chunks = chunks
        self.chunk_vectors = [Counter(_tokenize(chunk.text)) for chunk in chunks]

    def search(self, query: str, top_k: int) -> list[tuple[DocumentChunk, float]]:
        expanded_query = expand_query(query)
        query_vector = Counter(_tokenize(f"{query} {expanded_query}"))
        scored: list[tuple[DocumentChunk, float]] = []
        for chunk, vector in zip(self.chunks, self.chunk_vectors, strict=False):
            score = _cosine_similarity(query_vector, vector)
            if score <= 0:
                continue
            # Small title bonus when query tokens overlap paper title.
            title_vector = Counter(_tokenize(chunk.title))
            score += _cosine_similarity(query_vector, title_vector) * 0.15
            scored.append((chunk, score))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[: max(1, top_k)]
