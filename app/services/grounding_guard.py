"""
模块说明：
- 职责：服务策略模块，承载校验、重排、质量门禁等业务规则。
- 数据结构：
  - GroundingHardGateResult，字段示例：hard_pass: bool, claims_total: int, grounded_claims: int, ungrounded_claims: int
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - GroundingHardGateResult
  - run_grounding_hard_gate
"""


from __future__ import annotations

import re
from dataclasses import dataclass

from app.schemas.generate import EvidenceItem

_CLAIM_LINE_PATTERN = re.compile(r"^\s*-\s*\[\d+\]")
_EVIDENCE_TAG_PATTERN = re.compile(r"\[E\d+\]")


@dataclass
class GroundingHardGateResult:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - hard_pass: bool
      - claims_total: int
      - grounded_claims: int
      - ungrounded_claims: int
      - grounded_ratio: float
      - invalid_evidence_links: int
      - report_claim_lines: int
      - report_claim_lines_without_evidence_tag: int
    - 参数注入：实例化参数由调用方构造并传入。
    """


    hard_pass: bool
    claims_total: int
    grounded_claims: int
    ungrounded_claims: int
    grounded_ratio: float
    invalid_evidence_links: int
    report_claim_lines: int
    report_claim_lines_without_evidence_tag: int
    evidence_coverage_ratio: float
    violations: list[str]
    filtered_claim_evidence_map: list[dict]


def run_grounding_hard_gate(
    *,
    report: str,
    claim_evidence_map: list[dict],
    evidence: list[EvidenceItem],
    min_evidence_coverage_ratio: float = 0.95,
    require_evidence_tag: bool = True,
) -> GroundingHardGateResult:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - report: str，默认=无默认值，说明：由调用方提供的业务参数。
      - claim_evidence_map: list[dict]，默认=无默认值，说明：由调用方提供的业务参数。
      - evidence: list[EvidenceItem]，默认=无默认值，说明：由调用方提供的业务参数。
      - min_evidence_coverage_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
      - require_evidence_tag: bool，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：GroundingHardGateResult
    - 执行步骤：
      1. 表达式执行：'Business function "run_grounding_hard_gate".'
      2. 变量赋值：evidence_ids <- {item.chunkId for item in evidence}
      3. AnnAssign 语句
      4. AnnAssign 语句
      5. 变量赋值：ungrounded_claims <- 0
      6. 变量赋值：invalid_links <- 0
    """


    evidence_ids = {item.chunkId for item in evidence}
    used_ids: set[str] = set()
    valid_claims: list[dict] = []
    ungrounded_claims = 0
    invalid_links = 0

    for claim in claim_evidence_map:
        if not isinstance(claim, dict):
            ungrounded_claims += 1
            continue
        ids = claim.get("evidenceIds", [])
        if not isinstance(ids, list) or not ids:
            ungrounded_claims += 1
            continue
        local_valid_ids: list[str] = []
        for evidence_id in ids:
            if isinstance(evidence_id, str) and evidence_id.strip():
                normalized = evidence_id.strip()
                if normalized in evidence_ids:
                    local_valid_ids.append(normalized)
                    used_ids.add(normalized)
                else:
                    invalid_links += 1
        if not local_valid_ids:
            ungrounded_claims += 1
            continue
        normalized_claim = dict(claim)
        normalized_claim["evidenceIds"] = list(dict.fromkeys(local_valid_ids))
        valid_claims.append(normalized_claim)

    report_claim_lines = 0
    report_claim_lines_without_tag = 0
    for line in report.splitlines():
        if not _CLAIM_LINE_PATTERN.match(line):
            continue
        report_claim_lines += 1
        if require_evidence_tag and _EVIDENCE_TAG_PATTERN.search(line) is None:
            report_claim_lines_without_tag += 1

    claims_total = len(claim_evidence_map)
    grounded_claims = len(valid_claims)
    grounded_ratio = round((grounded_claims / claims_total), 4) if claims_total > 0 else 1.0
    evidence_coverage_ratio = (
        round(len(used_ids) / len(evidence_ids), 4) if evidence_ids else 1.0
    )

    violations: list[str] = []
    if ungrounded_claims > 0:
        violations.append(f"ungrounded_claims={ungrounded_claims}")
    if invalid_links > 0:
        violations.append(f"invalid_evidence_links={invalid_links}")
    if report_claim_lines_without_tag > 0:
        violations.append(
            f"report_claim_lines_without_evidence_tag={report_claim_lines_without_tag}"
        )
    if evidence_coverage_ratio < max(0.0, min(1.0, min_evidence_coverage_ratio)):
        violations.append(
            f"evidence_coverage_ratio={evidence_coverage_ratio}"
            f"<{round(min_evidence_coverage_ratio, 4)}"
        )

    hard_pass = len(violations) == 0
    return GroundingHardGateResult(
        hard_pass=hard_pass,
        claims_total=claims_total,
        grounded_claims=grounded_claims,
        ungrounded_claims=claims_total - grounded_claims,
        grounded_ratio=grounded_ratio,
        invalid_evidence_links=invalid_links,
        report_claim_lines=report_claim_lines,
        report_claim_lines_without_evidence_tag=report_claim_lines_without_tag,
        evidence_coverage_ratio=evidence_coverage_ratio,
        violations=violations,
        filtered_claim_evidence_map=valid_claims,
    )

