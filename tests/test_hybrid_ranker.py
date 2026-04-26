"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _evidence
  - _reset_settings
  - test_hybrid_ranker_lexical_mode
  - test_hybrid_ranker_hybrid_mode_prefers_combined_signal
"""


from app.core.config import get_settings
from app.rag.hybrid_ranker import HybridRanker
from app.schemas.generate import EvidenceItem


def _evidence(chunk_id: str, paper_id: str, score: float, method: str) -> EvidenceItem:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - chunk_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - paper_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - score: float，默认=无默认值，说明：由调用方提供的业务参数。
      - method: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：EvidenceItem
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_hybrid_ranker.py".'
      2. 结果返回：return EvidenceItem(chunkId=chunk_id, paperId=paper_id, title=f'title-{chunk_id}', url=f'https://example.org/{chunk_id}', doi=None, year=2024, source='mock', query='medical llm diagnosis', score=score, snippet=f'snippet-{chunk_id}', retrievalMethod=method)
    """


    return EvidenceItem(
        chunkId=chunk_id,
        paperId=paper_id,
        title=f"title-{chunk_id}",
        url=f"https://example.org/{chunk_id}",
        doi=None,
        year=2024,
        source="mock",
        query="medical llm diagnosis",
        score=score,
        snippet=f"snippet-{chunk_id}",
        retrievalMethod=method,
    )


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
      1. 表达式执行：'Internal helper for "tests/test_hybrid_ranker.py".'
      2. 表达式执行：get_settings.cache_clear()
    """


    get_settings.cache_clear()


def test_hybrid_ranker_lexical_mode(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('RETRIEVAL_MODE', 'lexical')
      3. 表达式执行：monkeypatch.setenv('RAG_TOP_K', '3')
      4. 表达式执行：monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '1')
      5. 表达式执行：_reset_settings()
      6. 变量赋值：ranker <- HybridRanker()
    """


    monkeypatch.setenv("RETRIEVAL_MODE", "lexical")
    monkeypatch.setenv("RAG_TOP_K", "3")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "1")
    _reset_settings()

    ranker = HybridRanker()
    lexical = [
        _evidence("c1", "p1", 0.9, "lexical"),
        _evidence("c2", "p1", 0.8, "lexical"),
        _evidence("c3", "p2", 0.7, "lexical"),
    ]
    vector = [_evidence("v1", "p3", 0.95, "vector")]

    merged = ranker.merge(lexical=lexical, vector=vector)
    assert [item.chunkId for item in merged] == ["c1", "c3"]
    _reset_settings()


def test_hybrid_ranker_hybrid_mode_prefers_combined_signal(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('RETRIEVAL_MODE', 'hybrid')
      3. 表达式执行：monkeypatch.setenv('HYBRID_ALPHA', '0.6')
      4. 表达式执行：monkeypatch.setenv('RAG_TOP_K', '5')
      5. 表达式执行：monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '2')
      6. 表达式执行：_reset_settings()
    """


    monkeypatch.setenv("RETRIEVAL_MODE", "hybrid")
    monkeypatch.setenv("HYBRID_ALPHA", "0.6")
    monkeypatch.setenv("RAG_TOP_K", "5")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "2")
    _reset_settings()

    ranker = HybridRanker()
    lexical = [
        _evidence("c1", "p1", 0.9, "lexical"),
        _evidence("c2", "p2", 0.5, "lexical"),
    ]
    vector = [
        _evidence("c2", "p2", 0.95, "vector"),
        _evidence("c3", "p3", 0.7, "vector"),
    ]
    merged = ranker.merge(lexical=lexical, vector=vector)

    assert merged[0].chunkId == "c2"
    assert all(item.retrievalMethod == "hybrid" for item in merged)
    _reset_settings()

