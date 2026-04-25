import re

from app.schemas.generate import ReferenceCandidate


def _normalize_text(value: str) -> str:
    lowered = value.lower().strip()
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", lowered)


def _build_key(candidate: ReferenceCandidate) -> str:
    if candidate.doi:
        return f"doi:{candidate.doi.lower().strip()}"
    if candidate.url:
        return f"url:{candidate.url.lower().strip()}"
    return f"title:{_normalize_text(candidate.title)}"


def rank_and_dedup(candidates: list[ReferenceCandidate], limit: int) -> list[ReferenceCandidate]:
    best_by_key: dict[str, ReferenceCandidate] = {}

    for candidate in candidates:
        key = _build_key(candidate)
        existing = best_by_key.get(key)
        if existing is None:
            best_by_key[key] = candidate
            continue
        if (candidate.score, candidate.year or 0) > (existing.score, existing.year or 0):
            best_by_key[key] = candidate

    ranked = sorted(
        best_by_key.values(),
        key=lambda item: (item.score, item.year or 0, item.title.lower()),
        reverse=True,
    )
    return ranked[:limit]

