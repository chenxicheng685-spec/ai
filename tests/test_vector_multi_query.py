"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _evidence
  - test_vector_search_multi_query_fusion
"""


from app.core.config import get_settings
from app.orchestrator.pipeline import AgentOrchestrator
from app.schemas.generate import EvidenceItem


def _evidence(
    *,
    chunk_id: str,
    paper_id: str,
    title: str,
    query: str,
    score: float,
) -> EvidenceItem:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - chunk_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - paper_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
      - query: str，默认=无默认值，说明：单条查询语句。
      - score: float，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：EvidenceItem
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_vector_multi_query.py".'
      2. 结果返回：return EvidenceItem(chunkId=chunk_id, paperId=paper_id, title=title, url=f'https://example.org/{paper_id}', doi=None, year=2024, source='arxiv', query=query, score=score, snippet=f'snippet for {title}', retrievalMethod='vector')
    """


    return EvidenceItem(
        chunkId=chunk_id,
        paperId=paper_id,
        title=title,
        url=f"https://example.org/{paper_id}",
        doi=None,
        year=2024,
        source="arxiv",
        query=query,
        score=score,
        snippet=f"snippet for {title}",
        retrievalMethod="vector",
    )


def test_vector_search_multi_query_fusion(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('VECTOR_RETRIEVAL_ENABLED', 'true')
      3. 表达式执行：monkeypatch.setenv('QWEN_API_KEY', 'dummy-key')
      4. 表达式执行：monkeypatch.setenv('RAG_MULTI_QUERY_ENABLED', 'true')
      5. 表达式执行：monkeypatch.setenv('RAG_MULTI_QUERY_MAX_QUERIES', '3')
      6. 表达式执行：monkeypatch.setenv('VECTOR_TOP_K', '6')
    """


    monkeypatch.setenv("VECTOR_RETRIEVAL_ENABLED", "true")
    monkeypatch.setenv("QWEN_API_KEY", "dummy-key")
    monkeypatch.setenv("RAG_MULTI_QUERY_ENABLED", "true")
    monkeypatch.setenv("RAG_MULTI_QUERY_MAX_QUERIES", "3")
    monkeypatch.setenv("VECTOR_TOP_K", "6")
    monkeypatch.setenv("RAG_MIN_SCORE", "0.0")
    get_settings.cache_clear()

    orchestrator = AgentOrchestrator()

    monkeypatch.setattr(
        orchestrator.embedding_client,
        "embed_texts",
        lambda texts: [[float(index + 1)] for index, _ in enumerate(texts)],
    )

    def _fake_search(*, query: str, query_vector: list[float], limit: int):
        if "clinical" in query.lower():
            return [
                _evidence(
                    chunk_id="chunk-1",
                    paper_id="paper-1",
                    title="Clinical Decision Support",
                    query=query,
                    score=0.95,
                ),
                _evidence(
                    chunk_id="chunk-3",
                    paper_id="paper-3",
                    title="Evaluation Methods",
                    query=query,
                    score=0.5,
                ),
            ][:limit]
        if "hallucination" in query.lower():
            return [
                _evidence(
                    chunk_id="chunk-2",
                    paper_id="paper-2",
                    title="Hallucination Mitigation",
                    query=query,
                    score=0.92,
                ),
                _evidence(
                    chunk_id="chunk-1",
                    paper_id="paper-1",
                    title="Clinical Decision Support",
                    query=query,
                    score=0.45,
                ),
            ][:limit]
        return [
            _evidence(
                chunk_id="chunk-1",
                paper_id="paper-1",
                title="Clinical Decision Support",
                query=query,
                score=0.85,
            ),
            _evidence(
                chunk_id="chunk-2",
                paper_id="paper-2",
                title="Hallucination Mitigation",
                query=query,
                score=0.63,
            ),
        ][:limit]

    monkeypatch.setattr(orchestrator.vector_store, "search", _fake_search)

    results = orchestrator._vector_search(
        query="medical llm diagnosis",
        queries=["clinical decision support", "hallucination mitigation"],
    )

    assert len(results) >= 2
    assert all(item.retrievalMethod == "vector_multi" for item in results)
    assert results[0].score >= results[1].score

    by_chunk = {item.chunkId: item for item in results}
    assert by_chunk["chunk-1"].query == "clinical decision support"
    assert by_chunk["chunk-2"].query == "hallucination mitigation"

