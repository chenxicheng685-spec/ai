import html
from datetime import datetime
from xml.etree import ElementTree as ET

import httpx

from app.core.config import get_settings
from app.schemas.generate import ReferenceCandidate
from app.tools.search_utils import score_document

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def _safe_text(element: ET.Element | None) -> str:
    if element is None or element.text is None:
        return ""
    return html.unescape(element.text.strip())


def _extract_year(published_text: str) -> int | None:
    if not published_text:
        return None
    try:
        return datetime.fromisoformat(published_text.replace("Z", "+00:00")).year
    except ValueError:
        return None


class ArxivSearchProvider:
    name = "arxiv"

    def __init__(self) -> None:
        self.settings = get_settings()

    def search(self, query: str, depth: int) -> list[ReferenceCandidate]:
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

