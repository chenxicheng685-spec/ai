"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _reset_settings_cache
  - _candidate
  - test_search_tool_mock_mode
  - test_search_tool_arxiv_fallback_to_mock
  - test_search_tool_hybrid_prefers_arxiv_when_enough
  - test_search_tool_hybrid_backfills_with_mock_when_arxiv_insufficient
  - test_search_tool_hybrid_dedup_prefers_real_source_on_collision
"""


from app.core.config import get_settings
from app.schemas.generate import ReferenceCandidate
from app.tools.providers.arxiv_provider import ArxivSearchProvider
from app.tools.providers.mock_provider import MockSearchProvider
from app.tools.search_tool import SearchTool


def _reset_settings_cache() -> None:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_search_tool.py".'
      2. 表达式执行：get_settings.cache_clear()
    """


    get_settings.cache_clear()


def _candidate(
    *,
    title: str,
    source: str,
    score: float,
    url: str | None = None,
    year: int | None = 2025,
) -> ReferenceCandidate:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
      - source: str，默认=无默认值，说明：由调用方提供的业务参数。
      - score: float，默认=无默认值，说明：由调用方提供的业务参数。
      - url: str | None，默认=无默认值，说明：由调用方提供的业务参数。
      - year: int | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：ReferenceCandidate
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_search_tool.py".'
      2. 变量赋值：safe_url <- url or f"https://example.org/paper/{title.lower().replace(' ', '-')}"
      3. 结果返回：return ReferenceCandidate(title=title, url=safe_url, doi=None, year=year, source=source, abstract=f'abstract of {title}', score=score, matchedQuery='query')
    """


    safe_url = url or f"https://example.org/paper/{title.lower().replace(' ', '-')}"
    return ReferenceCandidate(
        title=title,
        url=safe_url,
        doi=None,
        year=year,
        source=source,
        abstract=f"abstract of {title}",
        score=score,
        matchedQuery="query",
    )


def test_search_tool_mock_mode(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('SEARCH_MODE', 'mock')
      3. 表达式执行：_reset_settings_cache()
      4. 变量赋值：tool <- SearchTool()
      5. 变量赋值：results <- tool.search(queries=['大语言模型 医疗 诊断'], depth=5)
      6. Assert 语句
    """


    monkeypatch.setenv("SEARCH_MODE", "mock")
    _reset_settings_cache()

    tool = SearchTool()
    results = tool.search(queries=["大语言模型 医疗 诊断"], depth=5)

    assert results
    assert all(item.source == "mock" for item in results)
    _reset_settings_cache()


def test_search_tool_arxiv_fallback_to_mock(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('SEARCH_MODE', 'arxiv')
      3. 表达式执行：monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')
      4. 表达式执行：_reset_settings_cache()
      5. FunctionDef 语句
      6. 表达式执行：monkeypatch.setattr(ArxivSearchProvider, 'search', _no_result)
    """


    monkeypatch.setenv("SEARCH_MODE", "arxiv")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    _reset_settings_cache()

    def _no_result(self, query: str, depth: int):  # noqa: ANN001
        return []

    monkeypatch.setattr(ArxivSearchProvider, "search", _no_result)
    tool = SearchTool()
    results = tool.search(queries=["large language model diagnosis"], depth=5)

    assert results
    assert any(item.source == "mock" for item in results)
    _reset_settings_cache()


def test_search_tool_hybrid_prefers_arxiv_when_enough(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('SEARCH_MODE', 'hybrid')
      3. 表达式执行：monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')
      4. 表达式执行：_reset_settings_cache()
      5. 变量赋值：call_count <- {'mock': 0}
      6. FunctionDef 语句
    """


    monkeypatch.setenv("SEARCH_MODE", "hybrid")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    _reset_settings_cache()

    call_count = {"mock": 0}

    def _arxiv_enough(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(title=f"arxiv-paper-{idx}", source="arxiv", score=9.0 - idx)
            for idx in range(depth)
        ]

    def _mock_should_not_be_called(self, query: str, depth: int):  # noqa: ANN001
        call_count["mock"] += 1
        return [_candidate(title="mock-fallback", source="mock", score=8.0)]

    monkeypatch.setattr(ArxivSearchProvider, "search", _arxiv_enough)
    monkeypatch.setattr(MockSearchProvider, "search", _mock_should_not_be_called)

    tool = SearchTool()
    results = tool.search(queries=["large language model diagnosis"], depth=5)

    assert len(results) == 5
    assert all(item.source == "arxiv" for item in results)
    assert call_count["mock"] == 0
    _reset_settings_cache()


def test_search_tool_hybrid_backfills_with_mock_when_arxiv_insufficient(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('SEARCH_MODE', 'hybrid')
      3. 表达式执行：monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')
      4. 表达式执行：monkeypatch.setenv('SEARCH_MIN_SCORE', '0.0')
      5. 表达式执行：_reset_settings_cache()
      6. FunctionDef 语句
    """


    monkeypatch.setenv("SEARCH_MODE", "hybrid")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    monkeypatch.setenv("SEARCH_MIN_SCORE", "0.0")
    _reset_settings_cache()

    def _arxiv_partial(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(title="arxiv-a", source="arxiv", score=8.8),
            _candidate(title="arxiv-b", source="arxiv", score=8.4),
        ]

    def _mock_fill(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(title=f"mock-{idx}", source="mock", score=7.5 - idx * 0.1)
            for idx in range(depth)
        ]

    monkeypatch.setattr(ArxivSearchProvider, "search", _arxiv_partial)
    monkeypatch.setattr(MockSearchProvider, "search", _mock_fill)

    tool = SearchTool()
    results = tool.search(queries=["large language model diagnosis"], depth=5)

    assert len(results) == 5
    assert sum(1 for item in results if item.source == "arxiv") == 2
    assert sum(1 for item in results if item.source == "mock") == 3
    _reset_settings_cache()


def test_search_tool_hybrid_dedup_prefers_real_source_on_collision(monkeypatch) -> None:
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
      2. 表达式执行：monkeypatch.setenv('SEARCH_MODE', 'hybrid')
      3. 表达式执行：monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')
      4. 表达式执行：monkeypatch.setenv('SEARCH_MIN_SCORE', '0.0')
      5. 表达式执行：_reset_settings_cache()
      6. 变量赋值：shared_url <- 'https://example.org/paper/medical-llm'
    """


    monkeypatch.setenv("SEARCH_MODE", "hybrid")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    monkeypatch.setenv("SEARCH_MIN_SCORE", "0.0")
    _reset_settings_cache()

    shared_url = "https://example.org/paper/medical-llm"

    def _arxiv_one(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(
                title="Medical LLM Paper",
                source="arxiv",
                score=4.5,
                url=shared_url,
            )
        ]

    def _mock_duplicate(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(
                title="Medical LLM Paper",
                source="mock",
                score=9.5,
                url=shared_url,
            ),
            _candidate(title="another-mock", source="mock", score=7.0),
        ][:depth]

    monkeypatch.setattr(ArxivSearchProvider, "search", _arxiv_one)
    monkeypatch.setattr(MockSearchProvider, "search", _mock_duplicate)

    tool = SearchTool()
    results = tool.search(queries=["medical llm"], depth=3)

    assert len(results) >= 2
    kept = [item for item in results if item.url == shared_url]
    assert kept
    assert kept[0].source == "arxiv"
    _reset_settings_cache()
