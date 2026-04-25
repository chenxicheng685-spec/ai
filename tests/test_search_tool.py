from app.core.config import get_settings
from app.tools.providers.arxiv_provider import ArxivSearchProvider
from app.tools.search_tool import SearchTool


def _reset_settings_cache() -> None:
    get_settings.cache_clear()


def test_search_tool_mock_mode(monkeypatch) -> None:
    monkeypatch.setenv("SEARCH_MODE", "mock")
    _reset_settings_cache()

    tool = SearchTool()
    results = tool.search(queries=["大语言模型 医疗 诊断"], depth=5)

    assert results
    assert all(item.source == "mock" for item in results)
    _reset_settings_cache()


def test_search_tool_arxiv_fallback_to_mock(monkeypatch) -> None:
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

