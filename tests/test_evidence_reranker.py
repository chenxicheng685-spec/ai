"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _reset_settings
  - _evidence
  - test_evidence_reranker_boosts_query_topic_match
  - test_evidence_reranker_respects_per_paper_limit
  - test_evidence_reranker_can_be_disabled
"""


from app.core.config import get_settings
from app.schemas.generate import EvidenceItem
from app.services.evidence_reranker import EvidenceReranker


def _reset_settings() -> None:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_evidence_reranker.py".'
      2. 表达式执行：get_settings.cache_clear()
    """


    get_settings.cache_clear()


def _evidence(
    *,
    chunk_id: str,
    title: str,
    snippet: str,
    score: float,
    source: str,
    year: int | None = 2024,
    paper_id: str | None = None,
) -> EvidenceItem:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - chunk_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
      - snippet: str，默认=无默认值，说明：由调用方提供的业务参数。
      - score: float，默认=无默认值，说明：由调用方提供的业务参数。
      - source: str，默认=无默认值，说明：由调用方提供的业务参数。
      - year: int | None，默认=无默认值，说明：由调用方提供的业务参数。
      - paper_id: str | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：EvidenceItem
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_evidence_reranker.py".'
      2. 变量赋值：pid <- paper_id or f'p-{chunk_id}'
      3. 结果返回：return EvidenceItem(chunkId=chunk_id, paperId=pid, title=title, url=f'https://example.org/{chunk_id}', doi=None, year=year, source=source, query='medical llm diagnosis', score=score, snippet=snippet, retrievalMethod='hybrid')
    """


    pid = paper_id or f"p-{chunk_id}"
    return EvidenceItem(
        chunkId=chunk_id,
        paperId=pid,
        title=title,
        url=f"https://example.org/{chunk_id}",
        doi=None,
        year=year,
        source=source,
        query="medical llm diagnosis",
        score=score,
        snippet=snippet,
        retrievalMethod="hybrid",
    )


def test_evidence_reranker_boosts_query_topic_match(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('RAG_TOP_K', '4')
      3. 表达式执行：monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '2')
      4. 表达式执行：monkeypatch.setenv('EVIDENCE_RERANK_ENABLED', 'true')
      5. 表达式执行：_reset_settings()
      6. 变量赋值：reranker <- EvidenceReranker()
    """


    monkeypatch.setenv("RAG_TOP_K", "4")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "2")
    monkeypatch.setenv("EVIDENCE_RERANK_ENABLED", "true")
    _reset_settings()

    reranker = EvidenceReranker()
    topic = "大语言模型在医疗诊断中的应用"
    evidence = [
        _evidence(
            chunk_id="c-unrelated",
            title="A Survey of AIOps in the Era of Large Language Models",
            snippet="IT operations, observability, and incident routing.",
            score=0.95,
            source="mock",
        ),
        _evidence(
            chunk_id="c-related",
            title="Large Language Models for Clinical Decision Support",
            snippet="medical diagnosis and clinical workflow evidence.",
            score=0.65,
            source="arxiv",
        ),
    ]
    ranked = reranker.rerank(topic=topic, query=topic, evidence=evidence)

    assert ranked[0].chunkId == "c-related"
    assert ranked[0].score > ranked[1].score


def test_evidence_reranker_respects_per_paper_limit(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('RAG_TOP_K', '3')
      3. 表达式执行：monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '1')
      4. 表达式执行：monkeypatch.setenv('EVIDENCE_RERANK_ENABLED', 'true')
      5. 表达式执行：_reset_settings()
      6. 变量赋值：reranker <- EvidenceReranker()
    """


    monkeypatch.setenv("RAG_TOP_K", "3")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "1")
    monkeypatch.setenv("EVIDENCE_RERANK_ENABLED", "true")
    _reset_settings()

    reranker = EvidenceReranker()
    topic = "medical llm diagnosis"
    evidence = [
        _evidence(
            chunk_id="c1",
            paper_id="paper-a",
            title="Medical LLM A",
            snippet="medical diagnosis",
            score=0.9,
            source="arxiv",
        ),
        _evidence(
            chunk_id="c2",
            paper_id="paper-a",
            title="Medical LLM A",
            snippet="medical diagnosis",
            score=0.85,
            source="arxiv",
        ),
        _evidence(
            chunk_id="c3",
            paper_id="paper-b",
            title="Medical LLM B",
            snippet="medical diagnosis",
            score=0.8,
            source="arxiv",
        ),
    ]
    ranked = reranker.rerank(topic=topic, query=topic, evidence=evidence)

    assert len(ranked) == 2
    assert len({item.paperId for item in ranked}) == 2


def test_evidence_reranker_can_be_disabled(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('EVIDENCE_RERANK_ENABLED', 'false')
      3. 表达式执行：monkeypatch.setenv('RAG_TOP_K', '2')
      4. 表达式执行：_reset_settings()
      5. 变量赋值：reranker <- EvidenceReranker()
      6. 变量赋值：topic <- 'medical llm diagnosis'
    """


    monkeypatch.setenv("EVIDENCE_RERANK_ENABLED", "false")
    monkeypatch.setenv("RAG_TOP_K", "2")
    _reset_settings()

    reranker = EvidenceReranker()
    topic = "medical llm diagnosis"
    evidence = [
        _evidence(
            chunk_id="c1",
            title="A",
            snippet="x",
            score=0.7,
            source="mock",
        ),
        _evidence(
            chunk_id="c2",
            title="B",
            snippet="y",
            score=0.6,
            source="arxiv",
        ),
        _evidence(
            chunk_id="c3",
            title="C",
            snippet="z",
            score=0.5,
            source="arxiv",
        ),
    ]

    ranked = reranker.rerank(topic=topic, query=topic, evidence=evidence)
    assert [item.chunkId for item in ranked] == ["c1", "c2"]
