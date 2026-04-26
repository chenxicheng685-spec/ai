"""
模块说明：
- 职责：工具层模块，提供检索、摘要、写作等可调用能力。
- 数据结构：
  - SearchTool，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - SearchTool
"""


from app.core.config import get_settings
from app.schemas.generate import ReferenceCandidate
from app.tools.providers.arxiv_provider import ArxivSearchProvider
from app.tools.providers.base import SearchProvider
from app.tools.providers.mock_provider import MockSearchProvider


class SearchTool:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self, providers: list[SearchProvider] | None = None) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - providers: list[SearchProvider] | None，默认=None，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/search_tool.py".'
          2. 变量赋值：self.settings <- get_settings()
          3. 变量赋值：self.providers <- providers or self._build_default_providers()
        """


        self.settings = get_settings()
        self.providers = providers or self._build_default_providers()

    def _build_default_providers(self) -> list[SearchProvider]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：list[SearchProvider]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/search_tool.py".'
          2. 变量赋值：mode <- self.settings.search_mode.strip().lower()
          3. AnnAssign 语句
          4. 条件判断：if mode in {'arxiv', 'hybrid'}
          5. 条件判断：if mode in {'mock', 'hybrid'}
          6. 条件判断：if not providers
        """


        mode = self.settings.search_mode.strip().lower()
        providers: list[SearchProvider] = []

        if mode in {"arxiv", "hybrid"}:
            providers.append(ArxivSearchProvider())
        if mode in {"mock", "hybrid"}:
            providers.append(MockSearchProvider())

        if not providers:
            providers.append(MockSearchProvider())
        return providers

    @staticmethod
    def _normalize_url(url: str) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - url: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/search_tool.py".'
          2. 变量赋值：normalized <- url.strip().lower()
          3. 条件判断：if not normalized
          4. 结果返回：return normalized.rstrip('/')
        """


        normalized = url.strip().lower()
        if not normalized:
            return ""
        return normalized.rstrip("/")

    def _candidate_key(self, item: ReferenceCandidate) -> str:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - item: ReferenceCandidate，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：str
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/search_tool.py".'
          2. 条件判断：if item.doi
          3. 变量赋值：normalized_url <- self._normalize_url(item.url)
          4. 条件判断：if normalized_url
          5. 变量赋值：normalized_title <- ''.join((ch for ch in item.title.lower().strip() if ch.isalnum()))
          6. 结果返回：return f'title:{normalized_title}'
        """


        if item.doi:
            return f"doi:{item.doi.strip().lower()}"
        normalized_url = self._normalize_url(item.url)
        if normalized_url:
            return f"url:{normalized_url}"
        normalized_title = "".join(ch for ch in item.title.lower().strip() if ch.isalnum())
        return f"title:{normalized_title}"

    @staticmethod
    def _prefer_candidate(current: ReferenceCandidate, incoming: ReferenceCandidate) -> bool:
        # In hybrid mode, prefer real sources over mock when they collide on the same paper key.
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - current: ReferenceCandidate，默认=无默认值，说明：由调用方提供的业务参数。
          - incoming: ReferenceCandidate，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：bool
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/search_tool.py".'
          2. 条件判断：if current.source == 'mock' and incoming.source != 'mock'
          3. 条件判断：if current.source != 'mock' and incoming.source == 'mock'
          4. 条件判断：if incoming.score != current.score
          5. 结果返回：return (incoming.year or 0) > (current.year or 0)
        """


        if current.source == "mock" and incoming.source != "mock":
            return True
        if current.source != "mock" and incoming.source == "mock":
            return False
        if incoming.score != current.score:
            return incoming.score > current.score
        return (incoming.year or 0) > (current.year or 0)

    def _dedup_candidates(self, items: list[ReferenceCandidate]) -> list[ReferenceCandidate]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - items: list[ReferenceCandidate]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[ReferenceCandidate]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/search_tool.py".'
          2. AnnAssign 语句
          3. 循环处理：for item in items
          4. 结果返回：return list(merged.values())
        """


        merged: dict[str, ReferenceCandidate] = {}
        for item in items:
            key = self._candidate_key(item)
            existed = merged.get(key)
            if existed is None or self._prefer_candidate(existed, item):
                merged[key] = item
        return list(merged.values())

    def _split_providers(self) -> tuple[list[SearchProvider], list[SearchProvider]]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：tuple[list[SearchProvider], list[SearchProvider]]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/search_tool.py".'
          2. 变量赋值：mode <- self.settings.search_mode.strip().lower()
          3. 条件判断：if mode == 'hybrid'
          4. 变量赋值：primary <- list(self.providers)
          5. AnnAssign 语句
          6. 条件判断：if mode == 'arxiv'
        """


        mode = self.settings.search_mode.strip().lower()
        if mode == "hybrid":
            primary = [provider for provider in self.providers if provider.name != "mock"]
            fallback = [provider for provider in self.providers if provider.name == "mock"]
            if not primary:
                primary = list(self.providers)
                fallback = []
            return primary, fallback

        primary = list(self.providers)
        fallback: list[SearchProvider] = []
        if mode == "arxiv":
            fallback = [MockSearchProvider()]
        return primary, fallback

    def search(self, queries: list[str], depth: int) -> list[ReferenceCandidate]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - queries: list[str]，默认=无默认值，说明：查询语句集合，用于批量检索。
          - depth: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[ReferenceCandidate]
        - 执行步骤：
          1. 表达式执行：'Method "search" of class "SearchTool".'
          2. AnnAssign 语句
          3. 变量赋值：per_query_limit <- max(1, depth)
          4. 变量赋值：(primary_providers, fallback_providers) <- self._split_providers()
          5. 循环处理：for query in queries
          6. 结果返回：return collected
        """


        collected: list[ReferenceCandidate] = []
        per_query_limit = max(1, depth)
        primary_providers, fallback_providers = self._split_providers()

        for query in queries:
            query_results: list[ReferenceCandidate] = []
            if primary_providers:
                per_provider_depth = max(1, per_query_limit // max(1, len(primary_providers)))
            else:
                per_provider_depth = per_query_limit

            for provider in primary_providers:
                try:
                    provider_results = provider.search(query=query, depth=per_provider_depth)
                except Exception:
                    provider_results = []
                query_results.extend(provider_results)

            query_results = self._dedup_candidates(query_results)

            if (
                len(query_results) < per_query_limit
                and self.settings.search_fallback_to_mock
                and fallback_providers
            ):
                missing = per_query_limit - len(query_results)
                for provider in fallback_providers:
                    if missing <= 0:
                        break
                    try:
                        fallback_results = provider.search(query=query, depth=missing)
                    except Exception:
                        fallback_results = []
                    query_results = self._dedup_candidates(query_results + fallback_results)
                    missing = per_query_limit - len(query_results)

            strong_results = [
                item for item in query_results if item.score >= self.settings.search_min_score
            ]
            if strong_results:
                query_results = strong_results

            query_results.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
            collected.extend(query_results[:per_query_limit])

        return collected
