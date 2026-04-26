"""
模块说明：
- 职责：服务策略模块，承载校验、重排、质量门禁等业务规则。
- 数据结构：
  - QualityGate，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - _title_key
  - _dedup_evidence
  - QualityGate
"""


import re

from app.core.config import get_settings
from app.schemas.generate import EvidenceItem, ReferenceCandidate, ReferenceSummary
from app.tools.search_utils import matches_domain_constraint, matches_topic_anchors


def _title_key(text: str) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/quality_gate.py".'
      2. 结果返回：return re.sub('[^a-z0-9\\u4e00-\\u9fff]+', '', text.lower().strip())
    """


    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", text.lower().strip())


def _dedup_evidence(items: list[EvidenceItem]) -> list[EvidenceItem]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - items: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[EvidenceItem]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/services/quality_gate.py".'
      2. AnnAssign 语句
      3. AnnAssign 语句
      4. 循环处理：for item in items
      5. 结果返回：return output
    """


    seen: set[str] = set()
    output: list[EvidenceItem] = []
    for item in items:
        if item.chunkId in seen:
            continue
        seen.add(item.chunkId)
        output.append(item)
    return output


class QualityGate:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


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
          1. 表达式执行：'Internal helper for "app/services/quality_gate.py".'
          2. 变量赋值：self.settings <- get_settings()
        """


        self.settings = get_settings()

    def apply(
        self,
        *,
        topic: str,
        ranked: list[ReferenceCandidate],
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem],
    ) -> dict[str, object]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - ranked: list[ReferenceCandidate]，默认=无默认值，说明：排序后的候选结果。
          - summaries: list[ReferenceSummary]，默认=无默认值，说明：结构化摘要集合。
          - evidence: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：dict[str, object]
        - 执行步骤：
          1. 表达式执行：'Method "apply" of class "QualityGate".'
          2. 条件判断：if not self.settings.quality_gate_enabled
          3. 变量赋值：ranked_before <- len(ranked)
          4. 变量赋值：summaries_before <- len(summaries)
          5. 变量赋值：evidence_before <- len(evidence)
          6. 变量赋值：evidence_sorted <- sorted(evidence, key=lambda item: item.score, reverse=True)
        """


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
