import hashlib
import html
import io
import re
from urllib.parse import urlparse

import httpx

from app.core.config import get_settings
from app.schemas.generate import FetchedDocument, ReferenceCandidate

_ARXIV_ID_PATTERN = re.compile(
    r"(?:https?://)?(?:www\.)?arxiv\.org/(?:abs|pdf)/(?P<id>\d{4}\.\d{4,5}(?:v\d+)?)",
    flags=re.IGNORECASE,
)
_TAG_PATTERN = re.compile(r"(?is)<[^>]+>")
_COMMENT_PATTERN = re.compile(r"(?is)<!--.*?-->")
_SCRIPT_STYLE_PATTERN = re.compile(r"(?is)<(script|style|noscript).*?>.*?</\1>")
_PLACEHOLDER_HOSTS = {
    "example.org",
    "www.example.org",
    "example.com",
    "www.example.com",
    "localhost",
    "127.0.0.1",
}
_EN_SECTION_HEADINGS = {
    "abstract",
    "introduction",
    "background",
    "related work",
    "method",
    "methods",
    "experiments",
    "results",
    "discussion",
    "conclusion",
    "limitations",
    "references",
}
_ZH_SECTION_HEADINGS = {
    "摘要",
    "引言",
    "背景",
    "相关工作",
    "方法",
    "实验",
    "结果",
    "讨论",
    "结论",
    "局限性",
    "参考文献",
}


def _normalize_text(text: str) -> str:
    cleaned = text.replace("\r", " ").replace("\n", " ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _truncate_text(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + " ..."


def _build_paper_id(url: str, title: str) -> str:
    seed = f"{url}|{title}".encode("utf-8", errors="ignore")
    return hashlib.sha1(seed).hexdigest()[:16]


def _extract_arxiv_id(url: str) -> str | None:
    match = _ARXIV_ID_PATTERN.search(url)
    if not match:
        return None
    return match.group("id")


def _build_arxiv_fulltext_urls(arxiv_id: str) -> list[str]:
    clean_id = arxiv_id.strip()
    without_version = clean_id.split("v")[0]
    return [
        f"https://arxiv.org/html/{clean_id}",
        f"https://ar5iv.org/html/{without_version}",
    ]


def _build_arxiv_pdf_urls(arxiv_id: str) -> list[str]:
    clean_id = arxiv_id.strip()
    return [f"https://arxiv.org/pdf/{clean_id}.pdf", f"https://export.arxiv.org/pdf/{clean_id}.pdf"]


def _html_to_text_fallback(raw_html: str) -> str:
    if not raw_html:
        return ""
    text = _COMMENT_PATTERN.sub(" ", raw_html)
    text = _SCRIPT_STYLE_PATTERN.sub(" ", text)
    text = _TAG_PATTERN.sub(" ", text)
    text = html.unescape(text)
    return _normalize_text(text)


def _is_placeholder_or_local(url: str) -> bool:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme in {"kb"}:
        return True
    return host in _PLACEHOLDER_HOSTS


def _looks_like_section_heading(line: str) -> bool:
    stripped = line.strip()
    if len(stripped) < 2 or len(stripped) > 120:
        return False
    lower = stripped.lower().strip(":： ")
    if lower in _EN_SECTION_HEADINGS:
        return True
    if stripped.strip(":： ") in _ZH_SECTION_HEADINGS:
        return True
    if re.match(r"^\d+(\.\d+){0,3}[\)\.]?\s+.{2,}$", stripped):
        return True
    if re.match(r"^[一二三四五六七八九十]+[、.]\s?.{2,}$", stripped):
        return True
    return bool(stripped.isupper() and len(stripped.split()) <= 8 and len(stripped) >= 4)


def _build_structured_sections(raw_text: str) -> str:
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    if not lines:
        return ""

    sections: list[tuple[str, list[str]]] = []
    current_title = "Body"
    current_body: list[str] = []

    def flush() -> None:
        if not current_body:
            return
        body_text = _normalize_text(" ".join(current_body))
        if len(body_text) < 120:
            return
        sections.append((current_title, [body_text]))

    for line in lines:
        if _looks_like_section_heading(line):
            flush()
            current_title = line.strip(":： ")
            current_body = []
            continue
        current_body.append(line)
    flush()

    if not sections:
        return _normalize_text(" ".join(lines))

    rendered: list[str] = []
    for title, body_parts in sections:
        body_text = _normalize_text(" ".join(body_parts))
        if not body_text:
            continue
        rendered.append(f"[SECTION] {title}\n{body_text}")
    return "\n\n".join(rendered)


class FetchTool:
    """Fetch content from selected references (full-text-first, abstract fallback)."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def fetch(self, candidates: list[ReferenceCandidate]) -> list[FetchedDocument]:
        documents: list[FetchedDocument] = []
        for candidate in candidates:
            content, content_source = self._resolve_content(candidate)
            documents.append(
                FetchedDocument(
                    paperId=_build_paper_id(candidate.url, candidate.title),
                    title=candidate.title,
                    url=candidate.url,
                    doi=candidate.doi,
                    year=candidate.year,
                    source=candidate.source,
                    content=content,
                    contentSource=content_source,
                    contentLength=len(content),
                )
            )
        return documents

    def _resolve_content(self, candidate: ReferenceCandidate) -> tuple[str, str]:
        if (
            self.settings.fetch_fulltext_enabled
            and candidate.url.strip()
            and not _is_placeholder_or_local(candidate.url)
        ):
            full_text, full_text_source = self._fetch_full_text(candidate.url)
            if full_text:
                return full_text, full_text_source

        abstract = _normalize_text(candidate.abstract or "")
        if abstract:
            return _truncate_text(abstract, self.settings.fetch_max_chars), "abstract"
        fallback = f"{candidate.title}. Content unavailable in source metadata."
        return _truncate_text(_normalize_text(fallback), self.settings.fetch_max_chars), "fallback"

    def _fetch_full_text(self, url: str) -> tuple[str, str]:
        arxiv_id = _extract_arxiv_id(url)
        if arxiv_id:
            for full_url in _build_arxiv_fulltext_urls(arxiv_id):
                fetched = self._fetch_html_url(full_url)
                if self._looks_like_full_text(fetched):
                    return _truncate_text(fetched, self.settings.fetch_max_chars), "arxiv_html"
            for pdf_url in _build_arxiv_pdf_urls(arxiv_id):
                fetched_pdf = self._fetch_pdf_url(pdf_url)
                if self._looks_like_full_text(fetched_pdf):
                    return _truncate_text(fetched_pdf, self.settings.fetch_max_chars), "arxiv_pdf"

        fetched_html = self._fetch_html_url(url)
        if self._looks_like_full_text(fetched_html):
            return _truncate_text(fetched_html, self.settings.fetch_max_chars), "html"

        fetched_pdf = self._fetch_pdf_url(url)
        if self._looks_like_full_text(fetched_pdf):
            return _truncate_text(fetched_pdf, self.settings.fetch_max_chars), "pdf"
        return "", ""

    def _fetch_html_url(self, url: str) -> str:
        headers = {"User-Agent": self.settings.fetch_user_agent}
        try:
            response = httpx.get(
                url,
                timeout=self.settings.fetch_timeout_seconds,
                headers=headers,
                follow_redirects=True,
            )
            response.raise_for_status()
        except Exception:
            return ""

        content_type = response.headers.get("content-type", "").lower()
        if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
            return ""
        return self._extract_html_text(response.text)

    def _extract_html_text(self, raw_html: str) -> str:
        if self.settings.fetch_html_use_trafilatura:
            try:
                import trafilatura  # type: ignore

                extracted = trafilatura.extract(
                    raw_html,
                    include_comments=False,
                    include_tables=False,
                    include_formatting=False,
                    no_fallback=False,
                )
                if extracted:
                    return _normalize_text(extracted)
            except Exception:
                pass
        return _html_to_text_fallback(raw_html)

    def _fetch_pdf_url(self, url: str) -> str:
        if not self.settings.fetch_pdf_enabled:
            return ""
        headers = {"User-Agent": self.settings.fetch_user_agent}
        try:
            response = httpx.get(
                url,
                timeout=self.settings.fetch_timeout_seconds,
                headers=headers,
                follow_redirects=True,
            )
            response.raise_for_status()
        except Exception:
            return ""

        content_type = response.headers.get("content-type", "").lower()
        is_pdf = "application/pdf" in content_type or url.lower().endswith(".pdf")
        if not is_pdf:
            return ""

        pdf_bytes = bytes(response.content or b"")
        if not pdf_bytes:
            return ""
        if len(pdf_bytes) > self.settings.fetch_pdf_max_bytes:
            pdf_bytes = pdf_bytes[: self.settings.fetch_pdf_max_bytes]
        return self._extract_pdf_text(pdf_bytes)

    def _extract_pdf_text(self, pdf_bytes: bytes) -> str:
        try:
            from pypdf import PdfReader  # type: ignore
        except Exception:
            return ""

        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
        except Exception:
            return ""

        max_pages = max(1, self.settings.fetch_pdf_max_pages)
        page_texts: list[str] = []
        for page_index, page in enumerate(reader.pages):
            if page_index >= max_pages:
                break
            try:
                text = page.extract_text() or ""
            except Exception:
                continue
            if text.strip():
                page_texts.append(text)

        if not page_texts:
            return ""
        structured = _build_structured_sections("\n".join(page_texts))
        return _normalize_text(structured)

    def _looks_like_full_text(self, text: str) -> bool:
        normalized = _normalize_text(text)
        if not normalized:
            return False

        if len(normalized) >= self.settings.fetch_min_fulltext_chars:
            return True

        lower = normalized.lower()
        marker_hits = sum(
            marker in lower
            for marker in ("introduction", "method", "results", "conclusion", "references")
        )
        return len(normalized) >= max(800, self.settings.fetch_min_fulltext_chars // 2) and marker_hits >= 2
