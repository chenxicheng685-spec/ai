"""
模块说明：
- 职责：工具层模块，提供检索、摘要、写作等可调用能力。
- 数据结构：
  - ArxivSearchProvider，字段示例：name: 未显式类型
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - _safe_text
  - _extract_year
  - ArxivSearchProvider
"""


import html
from datetime import datetime
from xml.etree import ElementTree as ET

import httpx

from app.core.config import get_settings
from app.schemas.generate import ReferenceCandidate
from app.tools.search_utils import score_document

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def _safe_text(element: ET.Element | None) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - element: ET.Element | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/tools/providers/arxiv_provider.py".'
      2. 条件判断：if element is None or element.text is None
      3. 结果返回：return html.unescape(element.text.strip())
    """


    if element is None or element.text is None:
        return ""
    return html.unescape(element.text.strip())


def _extract_year(published_text: str) -> int | None:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - published_text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：int | None
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/tools/providers/arxiv_provider.py".'
      2. 条件判断：if not published_text
      3. 异常处理：try/except 分支控制
    """


    if not published_text:
        return None
    try:
        return datetime.fromisoformat(published_text.replace("Z", "+00:00")).year
    except ValueError:
        return None


class ArxivSearchProvider:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - name: 未显式类型
    - 参数注入：实例化参数由调用方构造并传入。
    """


    name = "arxiv"

    def __init__(self) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/providers/arxiv_provider.py".'
          2. 变量赋值：self.settings <- get_settings()
        """


        self.settings = get_settings()

    def search(self, query: str, depth: int) -> list[ReferenceCandidate]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - query: str，默认=无默认值，说明：单条查询语句。
          - depth: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[ReferenceCandidate]
        - 执行步骤：
          1. 表达式执行：'Method "search" of class "ArxivSearchProvider".'
          2. 变量赋值：limit <- min(max(1, depth), self.settings.arxiv_max_results_per_query)
          3. 变量赋值：params <- {'search_query': f'all:{query}', 'start': 0, 'max_results': limit, 'sortBy': 'relevance', 'sortOrder': 'descending'}
          4. 异常处理：try/except 分支控制
          5. 结果返回：return self._parse_feed(query=query, xml_text=response.text)
        """


        limit = min(max(1, depth), self.settings.arxiv_max_results_per_query)
        params = {
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": limit,
            "sortBy": "relevance",
            "sortOrder": "descending",
        }
        try:
            response = httpx.get(
                self.settings.arxiv_base_url,
                params=params,
                timeout=self.settings.request_timeout_seconds,
            )
            response.raise_for_status()
        except Exception:
            return []

        return self._parse_feed(query=query, xml_text=response.text)

    def _parse_feed(self, query: str, xml_text: str) -> list[ReferenceCandidate]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - query: str，默认=无默认值，说明：单条查询语句。
          - xml_text: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[ReferenceCandidate]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/tools/providers/arxiv_provider.py".'
          2. 异常处理：try/except 分支控制
          3. AnnAssign 语句
          4. 循环处理：for entry in root.findall('atom:entry', ATOM_NS)
          5. 表达式执行：candidates.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
          6. 结果返回：return candidates
        """


        try:
            root = ET.fromstring(xml_text)
        except ET.ParseError:
            return []

        candidates: list[ReferenceCandidate] = []
        for entry in root.findall("atom:entry", ATOM_NS):
            title = _safe_text(entry.find("atom:title", ATOM_NS))
            abstract = _safe_text(entry.find("atom:summary", ATOM_NS))
            url = _safe_text(entry.find("atom:id", ATOM_NS))
            published = _safe_text(entry.find("atom:published", ATOM_NS))
            doi = _safe_text(entry.find("arxiv:doi", ATOM_NS)) or None
            year = _extract_year(published)

            if not title or not url:
                continue

            candidates.append(
                ReferenceCandidate(
                    title=title,
                    url=url,
                    doi=doi,
                    year=year,
                    source=self.name,
                    abstract=abstract,
                    score=score_document(query, title, abstract),
                    matchedQuery=query,
                )
            )
        candidates.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
        return candidates

