"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - _DummyResponse，以方法行为为主。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _clear_settings_cache
  - test_fetch_tool_builds_documents
  - _DummyResponse
  - test_fetch_tool_prefers_arxiv_full_text
  - test_fetch_tool_falls_back_to_abstract_when_full_text_short
  - test_fetch_tool_extracts_pdf_full_text
  - test_chunk_and_retrieve_evidence
  - test_retrieve_evidence_with_multi_query_fusion
"""


import pytest

from app.core.config import get_settings
from app.rag.chunker import Chunker
from app.rag.retriever import EvidenceRetriever
from app.schemas.generate import ReferenceCandidate
from app.tools.fetch_tool import FetchTool


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> None:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_rag_components.py".'
      2. 表达式执行：get_settings.cache_clear()
      3. 表达式执行：(yield)
      4. 表达式执行：get_settings.cache_clear()
    """


    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_fetch_tool_builds_documents(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. FunctionDef 语句
      3. 表达式执行：monkeypatch.setattr('app.tools.fetch_tool.httpx.get', _fail_if_called)
      4. 变量赋值：candidates <- [ReferenceCandidate(title='Large Language Models for Clinical Decision Support', url='http://example.org/paper-1', abstract='Clinical support with language models.', source='mock', score=2.0)]
      5. 变量赋值：docs <- FetchTool().fetch(candidates)
      6. Assert 语句
    """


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
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(
        self,
        text: str,
        content_type: str = "text/html; charset=utf-8",
        content: bytes | None = None,
    ) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - text: str，默认=无默认值，说明：由调用方提供的业务参数。
          - content_type: str，默认='text/html; charset=utf-8'，说明：由调用方提供的业务参数。
          - content: bytes | None，默认=None，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "tests/test_rag_components.py".'
          2. 变量赋值：self.text <- text
          3. 变量赋值：self.headers <- {'content-type': content_type}
          4. 变量赋值：self.content <- content or text.encode('utf-8', errors='ignore')
        """


        self.text = text
        self.headers = {"content-type": content_type}
        self.content = content or text.encode("utf-8", errors="ignore")

    def raise_for_status(self) -> None:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Method "raise_for_status" of class "_DummyResponse".'
          2. 结果返回：return None
        """


        return None


def test_fetch_tool_prefers_arxiv_full_text(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('FETCH_MIN_FULLTEXT_CHARS', '200')
      3. 变量赋值：long_body <- 'Introduction Clinical diagnostic workflow evidence. ' * 120 + 'References'
      4. FunctionDef 语句
      5. 表达式执行：monkeypatch.setattr('app.tools.fetch_tool.httpx.get', _fake_get)
      6. 变量赋值：candidate <- ReferenceCandidate(title='PediatricsGPT', url='https://arxiv.org/abs/2405.19266v4', abstract='short abstract', source='arxiv')
    """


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
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('FETCH_MIN_FULLTEXT_CHARS', '500')
      3. FunctionDef 语句
      4. 表达式执行：monkeypatch.setattr('app.tools.fetch_tool.httpx.get', _fake_get)
      5. 变量赋值：candidate <- ReferenceCandidate(title='Some paper', url='https://arxiv.org/abs/2401.00001v1', abstract='This abstract should be used.', source='arxiv')
      6. 变量赋值：docs <- FetchTool().fetch([candidate])
    """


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
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('FETCH_MIN_FULLTEXT_CHARS', '120')
      3. 表达式执行：monkeypatch.setenv('FETCH_PDF_ENABLED', 'true')
      4. FunctionDef 语句
      5. 表达式执行：monkeypatch.setattr('app.tools.fetch_tool.httpx.get', _fake_get)
      6. 表达式执行：monkeypatch.setattr('app.tools.fetch_tool.FetchTool._extract_pdf_text', lambda self, _: 'Introduction ' * 60 + 'Method Results Conclusion')
    """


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
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：candidates <- [ReferenceCandidate(title='Large Language Models for Clinical Decision Support', url='http://example.org/paper-1', abstract='Large language models are used for diagnosis support in clinical workflows. The method improves evidence-grounded drafting in healthcare.', source='mock', score=2.0)]
      3. 变量赋值：docs <- FetchTool().fetch(candidates)
      4. 变量赋值：chunks <- Chunker().chunk_documents(docs)
      5. Assert 语句
      6. 变量赋值：evidence <- EvidenceRetriever().retrieve(query='大语言模型 医疗 诊断', chunks=chunks)
    """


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


def test_retrieve_evidence_with_multi_query_fusion(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('RAG_MULTI_QUERY_ENABLED', 'true')
      3. 表达式执行：monkeypatch.setenv('RAG_MULTI_QUERY_MAX_QUERIES', '4')
      4. 表达式执行：monkeypatch.setenv('RAG_RRF_K', '40')
      5. 表达式执行：monkeypatch.setenv('RAG_TOP_K', '6')
      6. 表达式执行：monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '2')
    """


    monkeypatch.setenv("RAG_MULTI_QUERY_ENABLED", "true")
    monkeypatch.setenv("RAG_MULTI_QUERY_MAX_QUERIES", "4")
    monkeypatch.setenv("RAG_RRF_K", "40")
    monkeypatch.setenv("RAG_TOP_K", "6")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "2")

    candidates = [
        ReferenceCandidate(
            title="Clinical Decision Support with LLM",
            url="http://example.org/paper-medical-core",
            abstract=(
                "Large language models support medical diagnosis and clinical decision workflows."
            ),
            source="mock",
            score=2.2,
        ),
        ReferenceCandidate(
            title="Hallucination Mitigation in Medical Assistants",
            url="http://example.org/paper-medical-hallucination",
            abstract=(
                "The paper studies hallucination mitigation and factual consistency in medical AI assistants."
            ),
            source="mock",
            score=2.1,
        ),
    ]
    docs = FetchTool().fetch(candidates)
    chunks = Chunker().chunk_documents(docs)

    evidence = EvidenceRetriever().retrieve(
        query="medical diagnosis llm",
        queries=[
            "clinical decision support large language model",
            "hallucination mitigation medical assistant",
        ],
        chunks=chunks,
    )

    assert len(evidence) >= 2
    assert all(item.retrievalMethod == "lexical_multi" for item in evidence)
    assert any("hallucination mitigation" in item.query.lower() for item in evidence)
