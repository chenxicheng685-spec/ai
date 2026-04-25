import pytest

from app.core.config import get_settings
from app.schemas.generate import EvidenceItem, ReferenceCandidate, ReferenceSummary
from app.services.quality_gate import QualityGate


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> None:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _summary(title: str, url: str) -> ReferenceSummary:
    return ReferenceSummary(
        title=title,
        method="method",
        contribution="contribution",
        conclusion="conclusion",
        limitation="limitation",
        citation=f"{title} (2024)",
        url=url,
        doi=None,
        year=2024,
        source="mock",
    )


def test_quality_gate_filters_unrelated_medical_evidence(monkeypatch) -> None:
    monkeypatch.setenv("QUALITY_MIN_REFERENCES_KEEP", "1")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_KEEP", "1")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_SCORE", "0.1")

    ranked = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            abstract="Clinical diagnosis and healthcare workflows.",
            score=3.1,
        ),
        ReferenceCandidate(
            title="A Survey of AIOps in the Era of Large Language Models",
            url="https://example.org/aiops-1",
            abstract="IT operations automation with LLM.",
            score=2.9,
        ),
    ]
    summaries = [_summary(item.title, item.url) for item in ranked]
    evidence = [
        EvidenceItem(
            chunkId="c-med",
            paperId="p-med",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            query="large language model medical diagnosis",
            score=0.81,
            snippet="Clinical diagnosis support in healthcare and hospital triage.",
        ),
        EvidenceItem(
            chunkId="c-aiops",
            paperId="p-aiops",
            title="A Survey of AIOps in the Era of Large Language Models",
            url="https://example.org/aiops-1",
            query="large language model medical diagnosis",
            score=0.9,
            snippet="AIOps automation for incident routing and observability.",
        ),
    ]

    result = QualityGate().apply(
        topic="large language model medical diagnosis",
        ranked=ranked,
        summaries=summaries,
        evidence=evidence,
    )

    ranked_titles = [item.title for item in result["ranked"]]
    evidence_titles = [item.title for item in result["evidence"]]
    assert "Large Language Models for Clinical Decision Support: A Review" in ranked_titles
    assert "A Survey of AIOps in the Era of Large Language Models" not in evidence_titles


def test_quality_gate_fallback_keeps_minimum_counts(monkeypatch) -> None:
    monkeypatch.setenv("QUALITY_MIN_REFERENCES_KEEP", "2")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_KEEP", "1")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_SCORE", "0.95")

    ranked = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            abstract="Clinical diagnosis and healthcare workflows.",
            score=3.1,
        ),
        ReferenceCandidate(
            title="Clinical NLP with Foundation Models: Benchmarks and Trends",
            url="https://example.org/medical-2",
            abstract="Clinical NLP for diagnosis tasks.",
            score=2.7,
        ),
    ]
    summaries = [_summary(item.title, item.url) for item in ranked]
    evidence = [
        EvidenceItem(
            chunkId="c-low",
            paperId="p-low",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            query="large language model medical diagnosis",
            score=0.2,
            snippet="Clinical diagnosis support in healthcare and hospital triage.",
        )
    ]

    result = QualityGate().apply(
        topic="large language model medical diagnosis",
        ranked=ranked,
        summaries=summaries,
        evidence=evidence,
    )
    stats = result["stats"]

    assert len(result["ranked"]) >= 2
    assert len(result["summaries"]) >= 1
    assert len(result["evidence"]) >= 1
    assert stats["fallbackUsed"] is True
