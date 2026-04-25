from app.core.config import get_settings
from app.schemas.generate import ReferenceCandidate
from app.tools.providers.arxiv_provider import ArxivSearchProvider
from app.tools.providers.base import SearchProvider
from app.tools.providers.mock_provider import MockSearchProvider


class SearchTool:
    """Provider-based search tool with fallback support."""

    def __init__(self, providers: list[SearchProvider] | None = None) -> None:
        self.settings = get_settings()
        self.providers = providers or self._build_default_providers()

    def _build_default_providers(self) -> list[SearchProvider]:
        mode = self.settings.search_mode.strip().lower()
        providers: list[SearchProvider] = []

        if mode in {"arxiv", "hybrid"}:
            providers.append(ArxivSearchProvider())
        if mode in {"mock", "hybrid"}:
            providers.append(MockSearchProvider())

        if not providers:
            providers.append(MockSearchProvider())
        return providers

    def search(self, queries: list[str], depth: int) -> list[ReferenceCandidate]:
        collected: list[ReferenceCandidate] = []
        per_query_limit = max(1, depth)

        for query in queries:
            query_results: list[ReferenceCandidate] = []
            per_provider_depth = max(1, per_query_limit // max(1, len(self.providers)))

            for provider in self.providers:
                provider_results = provider.search(query=query, depth=per_provider_depth)
                query_results.extend(provider_results)

            if not query_results and self.settings.search_fallback_to_mock:
                query_results.extend(MockSearchProvider().search(query=query, depth=per_query_limit))

            strong_results = [
                item for item in query_results if item.score >= self.settings.search_min_score
            ]
            if strong_results:
                query_results = strong_results

            query_results.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
            collected.extend(query_results[:per_query_limit])

        return collected
