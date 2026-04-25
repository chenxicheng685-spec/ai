import pytest

from app.core.config import get_settings
from app.rag.chunker import Chunker
from app.rag.retriever import EvidenceRetriever
from app.schemas.generate import ReferenceCandidate
from app.tools.fetch_tool import FetchTool


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> None:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_fetch_tool_builds_documents(monkeypatch) -> None:
    def _fail_if_called(*args, **kwargs):  # pragma: no cover - defensive
        raise AssertionError("network should be skipped for placeholder hosts")

    monkeypatch.setattr("app.tools.fetch_tool.httpx.get", _fail_if_called)

    candidates = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support",
            url="http://example.org/paper-1",
            abstract="Clinical support with language models.",
            source="mock",
            score=2.0,
        )
    ]
    docs = FetchTool().fetch(candidates)
    assert len(docs) == 1
    assert docs[0].paperId
    assert "Clinical support" in docs[0].content
    assert docs[0].contentSource == "abstract"
    assert docs[0].contentLength == len(docs[0].content)


class _DummyResponse:
    def __init__(
        self,
        text: str,
        content_type: str = "text/html; charset=utf-8",
        content: bytes | None = None,
    ) -> None:
        self.text = text
        self.headers = {"content-type": content_type}
        self.content = content or text.encode("utf-8", errors="ignore")

    def raise_for_status(self) -> None:
        return None


def test_fetch_tool_prefers_arxiv_full_text(monkeypatch) -> None:
    monkeypatch.setenv("FETCH_MIN_FULLTEXT_CHARS", "200")
    long_body = ("Introduction Clinical diagnostic workflow evidence. " * 120) + "References"

    def _fake_get(url: str, **kwargs):
        if "arxiv.org/html/2405.19266v4" in url:
            return _DummyResponse(f"<html><body><article>{long_body}</article></body></html>")
        return _DummyResponse("<html><body>short page</body></html>")

    monkeypatch.setattr("app.tools.fetch_tool.httpx.get", _fake_get)
    candidate = ReferenceCandidate(
        title="PediatricsGPT",
        url="https://arxiv.org/abs/2405.19266v4",
        abstract="short abstract",
        source="arxiv",
    )

    docs = FetchTool().fetch([candidate])
    assert len(docs) == 1
    assert docs[0].contentSource == "arxiv_html"
    assert len(docs[0].content) >= 200


def test_fetch_tool_falls_back_to_abstract_when_full_text_short(monkeypatch) -> None:
    monkeypatch.setenv("FETCH_MIN_FULLTEXT_CHARS", "500")

    def _fake_get(url: str, **kwargs):
        return _DummyResponse("<html><body>Introduction short content only.</body></html>")

    monkeypatch.setattr("app.tools.fetch_tool.httpx.get", _fake_get)
    candidate = ReferenceCandidate(
        title="Some paper",
        url="https://arxiv.org/abs/2401.00001v1",
        abstract="This abstract should be used.",
        source="arxiv",
    )

    docs = FetchTool().fetch([candidate])
    assert len(docs) == 1
    assert docs[0].contentSource == "abstract"
    assert docs[0].content.startswith("This abstract should be used.")


def test_fetch_tool_extracts_pdf_full_text(monkeypatch) -> None:
    monkeypatch.setenv("FETCH_MIN_FULLTEXT_CHARS", "120")
    monkeypatch.setenv("FETCH_PDF_ENABLED", "true")

    def _fake_get(url: str, **kwargs):
        return _DummyResponse(
            text="",
            content_type="application/pdf",
            content=b"%PDF-1.4 fake content",
        )

    monkeypatch.setattr("app.tools.fetch_tool.httpx.get", _fake_get)
    monkeypatch.setattr(
        "app.tools.fetch_tool.FetchTool._extract_pdf_text",
        lambda self, _: ("Introduction " * 60) + "Method Results Conclusion",
    )

    candidate = ReferenceCandidate(
        title="PDF paper",
        url="https://papers.example.net/sample.pdf",
        abstract="short abstract",
        source="arxiv",
    )
    docs = FetchTool().fetch([candidate])
    assert len(docs) == 1
    assert docs[0].contentSource == "pdf"
    assert "Introduction" in docs[0].content


def test_chunk_and_retrieve_evidence() -> None:
    candidates = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support",
            url="http://example.org/paper-1",
            abstract=(
                "Large language models are used for diagnosis support in clinical workflows. "
                "The method improves evidence-grounded drafting in healthcare."
            ),
            source="mock",
            score=2.0,
        )
    ]
    docs = FetchTool().fetch(candidates)
    chunks = Chunker().chunk_documents(docs)
    assert len(chunks) >= 1

    evidence = EvidenceRetriever().retrieve(
        query="大语言模型 医疗 诊断",
        chunks=chunks,
    )
    assert len(evidence) >= 1
    assert evidence[0].chunkId
    assert evidence[0].score > 0
