from app.data.mock_corpus import MOCK_PAPERS
from app.schemas.generate import ReferenceCandidate
from app.tools.search_utils import score_document


class MockSearchProvider:
    name = "mock"

    def search(self, query: str, depth: int) -> list[ReferenceCandidate]:
        scored: list[ReferenceCandidate] = []
        for row in MOCK_PAPERS:
            score = score_document(query, str(row["title"]), str(row["abstract"]))
            if score <= 0:
                continue
            scored.append(
                ReferenceCandidate(
                    title=str(row["title"]),
                    url=str(row["url"]),
                    doi=row.get("doi"),
                    year=row.get("year"),
                    source=str(row.get("source", self.name)),
                    abstract=str(row.get("abstract", "")),
                    score=score,
                    matchedQuery=query,
                )
            )

        scored.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
        return scored[: max(1, depth)]

