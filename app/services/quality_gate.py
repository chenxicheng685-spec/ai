import re

from app.core.config import get_settings
from app.schemas.generate import EvidenceItem, ReferenceCandidate, ReferenceSummary
from app.tools.search_utils import matches_domain_constraint, matches_topic_anchors


def _title_key(text: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", text.lower().strip())


def _dedup_evidence(items: list[EvidenceItem]) -> list[EvidenceItem]:
    seen: set[str] = set()
    output: list[EvidenceItem] = []
    for item in items:
        if item.chunkId in seen:
            continue
        seen.add(item.chunkId)
        output.append(item)
    return output


class QualityGate:
    """Apply post-retrieval quality constraints before report writing."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def apply(
        self,
        *,
        topic: str,
        ranked: list[ReferenceCandidate],
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem],
    ) -> dict[str, object]:
        if not self.settings.quality_gate_enabled:
            return {
                "ranked": ranked,
                "summaries": summaries,
                "evidence": evidence,
                "stats": {
                    "enabled": False,
                    "rankedBefore": len(ranked),
                    "rankedAfter": len(ranked),
                    "summariesBefore": len(summaries),
                    "summariesAfter": len(summaries),
                    "evidenceBefore": len(evidence),
                    "evidenceAfter": len(evidence),
                },
            }

        ranked_before = len(ranked)
        summaries_before = len(summaries)
        evidence_before = len(evidence)

        evidence_sorted = sorted(evidence, key=lambda item: item.score, reverse=True)
        evidence_after_score = [
            item
            for item in evidence_sorted
            if item.score >= max(0.0, self.settings.quality_min_evidence_score)
        ]
        fallback_used = False
        if not evidence_after_score and evidence_sorted:
            keep = max(1, self.settings.quality_min_evidence_keep)
            evidence_after_score = evidence_sorted[:keep]
            fallback_used = True

        evidence_after_topic = [
            item
            for item in evidence_after_score
            if matches_topic_anchors(topic, item.title, item.snippet)
            and matches_domain_constraint(topic, item.title, item.snippet)
        ]
        if evidence_after_topic:
            evidence_kept = evidence_after_topic
        else:
            evidence_kept = evidence_after_score
            fallback_used = True

        evidence_kept = _dedup_evidence(evidence_kept)
        evidence_limit = max(1, self.settings.rag_top_k)
        evidence_kept = evidence_kept[:evidence_limit]

        paper_title_keys = {_title_key(item.title) for item in evidence_kept}
        ranked_kept = [item for item in ranked if _title_key(item.title) in paper_title_keys]

        min_refs = max(1, min(self.settings.quality_min_references_keep, len(ranked)))
        if len(ranked_kept) < min_refs:
            existing_keys = {_title_key(item.title) for item in ranked_kept}
            fillers = [
                item
                for item in ranked
                if _title_key(item.title) not in existing_keys
                and matches_topic_anchors(topic, item.title, item.abstract)
                and matches_domain_constraint(topic, item.title, item.abstract)
            ]
            for item in fillers:
                ranked_kept.append(item)
                existing_keys.add(_title_key(item.title))
                if len(ranked_kept) >= min_refs:
                    break
            if len(ranked_kept) < min_refs:
                for item in ranked:
                    key = _title_key(item.title)
                    if key in existing_keys:
                        continue
                    ranked_kept.append(item)
                    existing_keys.add(key)
                    if len(ranked_kept) >= min_refs:
                        break

        if not ranked_kept and ranked:
            ranked_kept = ranked[:1]
            fallback_used = True

        ranked_keys = {_title_key(item.title) for item in ranked_kept}
        summaries_kept = [item for item in summaries if _title_key(item.title) in ranked_keys]
        if not summaries_kept and summaries:
            summaries_kept = summaries[: max(1, min(len(summaries), len(ranked_kept)))]
            fallback_used = True

        summary_keys = {_title_key(item.title) for item in summaries_kept}
        evidence_final = [item for item in evidence_kept if _title_key(item.title) in summary_keys]
        if not evidence_final and evidence_kept:
            keep = max(1, self.settings.quality_min_evidence_keep)
            evidence_final = evidence_kept[:keep]
            fallback_used = True
        evidence_final = evidence_final[:evidence_limit]

        return {
            "ranked": ranked_kept,
            "summaries": summaries_kept,
            "evidence": evidence_final,
            "stats": {
                "enabled": True,
                "fallbackUsed": fallback_used,
                "rankedBefore": ranked_before,
                "rankedAfter": len(ranked_kept),
                "summariesBefore": summaries_before,
                "summariesAfter": len(summaries_kept),
                "evidenceBefore": evidence_before,
                "evidenceAfter": len(evidence_final),
                "evidenceAfterScore": len(evidence_after_score),
            },
        }
