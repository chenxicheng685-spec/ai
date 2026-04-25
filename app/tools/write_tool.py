import re
from dataclasses import dataclass
from urllib.parse import urlparse

from app.core.config import get_settings
from app.schemas.generate import ClaimEvidenceLink, EvidenceItem, ReferenceSummary


@dataclass
class PendingClaim:
    section: str
    claim_text: str
    evidence_indices: list[int]
    line_index: int


class WriteTool:
    """Compose a structured Markdown review from summaries."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def write(
        self,
        topic: str,
        language: str,
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem] | None = None,
    ) -> dict[str, object]:
        if language == "en":
            return self._write_en(topic, summaries, evidence or [])
        return self._write_zh(topic, summaries, evidence or [])

    @staticmethod
    def _normalize(text: str) -> str:
        return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", text.lower().strip())

    @staticmethod
    def _tokens(text: str) -> list[str]:
        return re.findall(r"[a-zA-Z][a-zA-Z0-9\-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())

    @staticmethod
    def _normalize_url(url: str) -> str:
        normalized = url.strip().lower()
        if not normalized:
            return ""
        parsed = urlparse(normalized)
        if not parsed.netloc:
            return normalized.rstrip("/")
        result = f"{parsed.netloc}{parsed.path}".rstrip("/")
        if parsed.query:
            result = f"{result}?{parsed.query}"
        return result

    def _summary_paper_key(self, summary: ReferenceSummary) -> str:
        if summary.doi:
            return f"doi:{summary.doi.strip().lower()}"
        normalized_url = self._normalize_url(summary.url)
        if normalized_url:
            return f"url:{normalized_url}"
        return f"title:{self._normalize(summary.title)}"

    def _evidence_paper_key(self, item: EvidenceItem) -> str:
        if item.doi:
            return f"doi:{str(item.doi).strip().lower()}"
        normalized_url = self._normalize_url(item.url)
        if normalized_url:
            return f"url:{normalized_url}"
        return f"title:{self._normalize(item.title)}"

    def _is_same_paper(self, summary: ReferenceSummary, item: EvidenceItem) -> bool:
        summary_key = self._summary_paper_key(summary)
        evidence_key = self._evidence_paper_key(item)
        if summary_key and evidence_key and summary_key == evidence_key:
            return True
        return self._normalize(summary.title) == self._normalize(item.title)

    def _match_evidence_indices(
        self,
        summary: ReferenceSummary,
        evidence: list[EvidenceItem],
        max_per_claim: int = 2,
    ) -> list[int]:
        if not evidence:
            return []

        title_norm = self._normalize(summary.title)
        title_tokens = set(self._tokens(summary.title))
        strong_matches: list[tuple[int, float]] = []
        for idx, item in enumerate(evidence):
            if self._is_same_paper(summary, item):
                # Exact paper match should not be blocked by retrieval score threshold.
                strong_matches.append((idx, item.score))
        if strong_matches:
            strong_matches.sort(key=lambda pair: pair[1], reverse=True)
            return [idx for idx, _ in strong_matches[:max_per_claim]]

        if self.settings.claim_match_strict_paper:
            return []

        scored: list[tuple[int, float]] = []
        for idx, item in enumerate(evidence):
            if item.score < self.settings.claim_match_min_score:
                continue
            item_title_norm = self._normalize(item.title)
            score = 0.0
            if title_norm and (title_norm == item_title_norm):
                score += 6.0
            elif title_norm and (title_norm in item_title_norm or item_title_norm in title_norm):
                score += 4.0
            item_tokens = set(self._tokens(item.title))
            overlap = len(title_tokens & item_tokens)
            overlap_ratio = (
                overlap / max(1, len(title_tokens))
                if title_tokens
                else 0.0
            )
            if overlap_ratio < self.settings.claim_match_min_token_overlap_ratio:
                continue
            score += overlap * 1.2
            score += item.score * 0.3
            if score >= self.settings.claim_match_fuzzy_min_score:
                scored.append((idx, score))
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return [idx for idx, _ in scored[:max_per_claim]]

    @staticmethod
    def _build_evidence_tags(evidence_indices: list[int]) -> str:
        return " ".join([f"[E{idx + 1}]" for idx in evidence_indices])

    def _append_grounded_claim(
        self,
        *,
        lines: list[str],
        pending_claims: list[PendingClaim],
        section: str,
        claim_text: str,
        evidence_indices: list[int],
        display_index: int,
    ) -> None:
        tags = self._build_evidence_tags(evidence_indices)
        claim_line = f"- [{display_index}] {claim_text} {tags}".strip()
        lines.append(claim_line)
        pending_claims.append(
            PendingClaim(
                section=section,
                claim_text=claim_text,
                evidence_indices=evidence_indices,
                line_index=len(lines) - 1,
            )
        )

    def _build_claim_link(
        self,
        *,
        claim_serial: int,
        section: str,
        claim_text: str,
        evidence_indices: list[int],
        evidence: list[EvidenceItem],
        line_number: int,
        span_start: int,
        span_end: int,
    ) -> ClaimEvidenceLink:
        evidence_ids = list(dict.fromkeys([evidence[idx].chunkId for idx in evidence_indices]))
        return ClaimEvidenceLink(
            claimId=f"C{claim_serial:03d}",
            section=section,
            claimText=claim_text,
            evidenceIds=evidence_ids,
            lineNumber=line_number,
            spanStart=span_start,
            spanEnd=span_end,
        )

    def _finalize_claim_links(
        self,
        *,
        lines: list[str],
        pending_claims: list[PendingClaim],
        evidence: list[EvidenceItem],
    ) -> list[ClaimEvidenceLink]:
        line_offsets: list[int] = []
        offset = 0
        for line in lines:
            line_offsets.append(offset)
            offset += len(line) + 1  # +1 for '\n'

        claim_links: list[ClaimEvidenceLink] = []
        for claim_serial, pending in enumerate(pending_claims, start=1):
            line = lines[pending.line_index]
            line_start = line_offsets[pending.line_index]
            in_line_start = line.find(pending.claim_text)
            if in_line_start < 0:
                in_line_start = 0
            span_start = line_start + in_line_start
            span_end = span_start + len(pending.claim_text)
            claim_links.append(
                self._build_claim_link(
                    claim_serial=claim_serial,
                    section=pending.section,
                    claim_text=pending.claim_text,
                    evidence_indices=pending.evidence_indices,
                    evidence=evidence,
                    line_number=pending.line_index + 1,
                    span_start=span_start,
                    span_end=span_end,
                )
            )
        return claim_links

    def _write_zh(
        self, topic: str, summaries: list[ReferenceSummary], evidence: list[EvidenceItem]
    ) -> dict[str, object]:
        if not summaries:
            report = (
                f"# 文献综述：{topic}\n\n"
                "## 摘要\n当前可用文献不足，建议缩小研究范围或补充更明确关键词。\n\n"
                "## 参考文献\n暂无。"
            )
            return {
                "report": report,
                "claimEvidenceMap": [],
                "claimsTotal": 0,
                "groundedClaims": 0,
            }

        lines: list[str] = [
            f"# 文献综述：{topic}",
            "",
            "## 摘要",
            f"本综述基于 {len(summaries)} 篇候选文献进行整理，聚焦研究现状、方法对比与挑战分析。",
            "",
            "## 1. 背景与研究意义",
            f"{topic} 正在快速发展，研究关注点集中在方法有效性、落地可靠性与可解释性。",
            "",
            "## 2. 研究现状",
        ]

        pending_claims: list[PendingClaim] = []
        used_summaries = 0

        for index, summary in enumerate(summaries[:8], start=1):
            evidence_indices = self._match_evidence_indices(summary, evidence)
            if not evidence_indices:
                continue
            claim_text = f"{summary.title}: {summary.contribution}"
            self._append_grounded_claim(
                lines=lines,
                pending_claims=pending_claims,
                section="研究现状",
                claim_text=claim_text,
                evidence_indices=evidence_indices,
                display_index=index,
            )
            used_summaries += 1

        if used_summaries == 0:
            lines.append("- 当前阶段证据不足，暂不输出未经证据支持的现状论点。")

        lines.extend(
            [
                "",
                "## 3. 主要方法与技术对比",
            ]
        )

        used_method_claims = 0
        for index, summary in enumerate(summaries[:8], start=1):
            evidence_indices = self._match_evidence_indices(summary, evidence)
            if not evidence_indices:
                continue
            claim_text = f"方法：{summary.method}"
            self._append_grounded_claim(
                lines=lines,
                pending_claims=pending_claims,
                section="主要方法与技术对比",
                claim_text=claim_text,
                evidence_indices=evidence_indices,
                display_index=index,
            )
            used_method_claims += 1

        if used_method_claims == 0:
            lines.append("- 当前阶段证据不足，暂不输出未经证据支持的方法比较论点。")

        lines.extend(
            [
                "",
                "## 4. 挑战与局限",
                "基于上述证据可见，当前工作仍面临数据偏差、评估标准不统一与跨场景泛化不足等问题。",
                "",
                "## 5. 未来展望",
                "后续应继续强化事实约束、跨模态融合与可追溯评估体系，以提升落地可靠性。",
                "",
                "## 证据索引",
            ]
        )
        if evidence:
            for idx, item in enumerate(evidence, start=1):
                lines.append(
                    f"- [E{idx}] {item.title} | score={item.score} | chunkId={item.chunkId} | {item.url}"
                )
        else:
            lines.append("- 暂无可用证据。")

        lines.extend(
            [
                "",
                "## 参考文献",
            ]
        )

        for index, summary in enumerate(summaries, start=1):
            doi_or_url = summary.doi if summary.doi else summary.url
            lines.append(f"[{index}] {summary.citation}. {doi_or_url}")

        report = "\n".join(lines)
        claim_links = self._finalize_claim_links(
            lines=lines,
            pending_claims=pending_claims,
            evidence=evidence,
        )
        grounded_claims = len(claim_links)
        return {
            "report": report,
            "claimEvidenceMap": [item.model_dump() for item in claim_links],
            "claimsTotal": grounded_claims,
            "groundedClaims": grounded_claims,
        }

    def _write_en(
        self, topic: str, summaries: list[ReferenceSummary], evidence: list[EvidenceItem]
    ) -> dict[str, object]:
        if not summaries:
            report = (
                f"# Literature Review: {topic}\n\n"
                "## Abstract\nInsufficient relevant papers were retrieved. Please refine the topic.\n\n"
                "## References\nNone."
            )
            return {
                "report": report,
                "claimEvidenceMap": [],
                "claimsTotal": 0,
                "groundedClaims": 0,
            }

        lines: list[str] = [
            f"# Literature Review: {topic}",
            "",
            "## Abstract",
            f"This review synthesizes {len(summaries)} candidate papers and highlights methods, findings, and open issues.",
            "",
            "## 1. Background and Motivation",
            "The topic is rapidly evolving, with emphasis on effectiveness, reliability, and practical deployment.",
            "",
            "## 2. Current Research Landscape",
        ]

        pending_claims: list[PendingClaim] = []

        for index, summary in enumerate(summaries[:8], start=1):
            evidence_indices = self._match_evidence_indices(summary, evidence)
            if not evidence_indices:
                continue
            claim_text = f"{summary.title}: {summary.contribution}"
            self._append_grounded_claim(
                lines=lines,
                pending_claims=pending_claims,
                section="Current Research Landscape",
                claim_text=claim_text,
                evidence_indices=evidence_indices,
                display_index=index,
            )

        lines.extend(
            [
                "",
                "## 3. Methods and Technical Comparison",
            ]
        )
        for index, summary in enumerate(summaries[:8], start=1):
            evidence_indices = self._match_evidence_indices(summary, evidence)
            if not evidence_indices:
                continue
            claim_text = f"Method: {summary.method}"
            self._append_grounded_claim(
                lines=lines,
                pending_claims=pending_claims,
                section="Methods and Technical Comparison",
                claim_text=claim_text,
                evidence_indices=evidence_indices,
                display_index=index,
            )

        lines.extend(
            [
                "",
                "## 4. Challenges and Limitations",
                "Based on the evidence above, key risks include data bias, benchmark inconsistency, and weak cross-domain generalization.",
                "",
                "## 5. Future Directions",
                "Future work should improve evidence grounding, multimodal integration, and robust evaluation protocols.",
                "",
                "## Evidence Index",
            ]
        )
        if evidence:
            for idx, item in enumerate(evidence, start=1):
                lines.append(
                    f"- [E{idx}] {item.title} | score={item.score} | chunkId={item.chunkId} | {item.url}"
                )
        else:
            lines.append("- No evidence chunks available.")

        lines.extend(
            [
                "",
                "## References",
            ]
        )
        for index, summary in enumerate(summaries, start=1):
            doi_or_url = summary.doi if summary.doi else summary.url
            lines.append(f"[{index}] {summary.citation}. {doi_or_url}")

        report = "\n".join(lines)
        claim_links = self._finalize_claim_links(
            lines=lines,
            pending_claims=pending_claims,
            evidence=evidence,
        )
        grounded_claims = len(claim_links)
        return {
            "report": report,
            "claimEvidenceMap": [item.model_dump() for item in claim_links],
            "claimsTotal": grounded_claims,
            "groundedClaims": grounded_claims,
        }
