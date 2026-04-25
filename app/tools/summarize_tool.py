from app.schemas.generate import ReferenceCandidate, ReferenceSummary


def _first_sentence(text: str) -> str:
    cleaned = text.strip().replace("\n", " ")
    if not cleaned:
        return ""
    for marker in [". ", "。", "; ", "；"]:
        parts = cleaned.split(marker)
        if parts and parts[0]:
            return parts[0].strip()
    return cleaned


class SummarizeTool:
    """Rule-based summarizer for MVP baseline."""

    def summarize(self, candidate: ReferenceCandidate) -> ReferenceSummary:
        sentence = _first_sentence(candidate.abstract)
        method = sentence or "Method details are not explicitly available in the current source."
        contribution = (
            f"This work contributes evidence related to '{candidate.matchedQuery or 'the target topic'}'."
        )
        conclusion = "The paper supports the current review direction and should be compared with peer methods."
        limitation = "Findings are summarized from metadata/abstract only in Week 1 MVP."

        citation = f"{candidate.title} ({candidate.year if candidate.year else 'n.d.'})"
        return ReferenceSummary(
            title=candidate.title,
            method=method,
            contribution=contribution,
            conclusion=conclusion,
            limitation=limitation,
            citation=citation,
            url=candidate.url,
            doi=candidate.doi,
            year=candidate.year,
            source=candidate.source,
        )

    def batch_summarize(self, candidates: list[ReferenceCandidate]) -> list[ReferenceSummary]:
        return [self.summarize(candidate) for candidate in candidates]

