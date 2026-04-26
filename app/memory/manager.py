"""
模块说明：
- 职责：记忆模块，负责历史上下文写入、检索与命名空间隔离。
- 数据结构：
  - MemoryManager，以方法行为为主。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _tokenize
  - _safe_ratio
  - _recency_score
  - MemoryManager
"""


from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone

from app.memory.store import MemoryRecord, MemoryStore
from app.schemas.generate import MemoryRecallItem


def _tokenize(text: str) -> set[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：set[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/memory/manager.py".'
      2. 变量赋值：tokens <- re.findall('[a-zA-Z][a-zA-Z0-9\\-]{2,}|[\\u4e00-\\u9fff]{2,}', text.lower())
      3. 结果返回：return set(tokens)
    """


    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9\-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())
    return set(tokens)


def _safe_ratio(numerator: int, denominator: int) -> float:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - numerator: int，默认=无默认值，说明：由调用方提供的业务参数。
      - denominator: int，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：float
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/memory/manager.py".'
      2. 条件判断：if denominator <= 0
      3. 结果返回：return numerator / denominator
    """


    if denominator <= 0:
        return 0.0
    return numerator / denominator


def _recency_score(created_at_iso: str) -> float:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - created_at_iso: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：float
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/memory/manager.py".'
      2. 异常处理：try/except 分支控制
      3. 变量赋值：age_days <- max(0.0, (datetime.now(timezone.utc) - created_at.astimezone(timezone.utc)).total_seconds() / 86400.0)
      4. 条件判断：if age_days <= 3
      5. 条件判断：if age_days <= 14
      6. 条件判断：if age_days <= 30
    """


    try:
        created_at = datetime.fromisoformat(created_at_iso.replace("Z", "+00:00"))
    except Exception:
        return 0.0
    age_days = max(
        0.0,
        (datetime.now(timezone.utc) - created_at.astimezone(timezone.utc)).total_seconds()
        / 86400.0,
    )
    if age_days <= 3:
        return 1.0
    if age_days <= 14:
        return 0.8
    if age_days <= 30:
        return 0.6
    if age_days <= 90:
        return 0.4
    return 0.2


class MemoryManager:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self, storage_path: str) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - storage_path: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/memory/manager.py".'
          2. 变量赋值：self.store <- MemoryStore(storage_path)
        """


        self.store = MemoryStore(storage_path)

    def recall(
        self,
        *,
        topic: str,
        language: str,
        namespace: str,
        limit: int,
        min_score: float,
        query_hint_limit: int,
    ) -> tuple[list[MemoryRecallItem], list[str]]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - language: str，默认=无默认值，说明：由调用方提供的业务参数。
          - namespace: str，默认=无默认值，说明：命名空间标识，用于隔离记忆或索引数据。
          - limit: int，默认=无默认值，说明：数量上限控制参数。
          - min_score: float，默认=无默认值，说明：由调用方提供的业务参数。
          - query_hint_limit: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：tuple[list[MemoryRecallItem], list[str]]
        - 执行步骤：
          1. 表达式执行：'Method "recall" of class "MemoryManager".'
          2. 变量赋值：topic_tokens <- _tokenize(topic)
          3. 条件判断：if not topic_tokens
          4. 变量赋值：candidates <- self.store.load_records(limit=max(100, limit * 10), namespace=namespace)
          5. AnnAssign 语句
          6. 循环处理：for record in candidates
        """


        topic_tokens = _tokenize(topic)
        if not topic_tokens:
            return [], []

        candidates = self.store.load_records(limit=max(100, limit * 10), namespace=namespace)
        scored: list[tuple[MemoryRecord, float]] = []
        for record in candidates:
            record_tokens = _tokenize(f"{record.topic} {record.summary}")
            overlap = len(topic_tokens & record_tokens)
            overlap_ratio = _safe_ratio(overlap, len(topic_tokens))
            recency = _recency_score(record.createdAt)
            language_bonus = 1.0 if record.language == language else 0.7
            score = 0.7 * overlap_ratio + 0.2 * recency + 0.1 * language_bonus
            if score >= min_score:
                scored.append((record, round(score, 4)))
        scored.sort(key=lambda item: item[1], reverse=True)

        selected = scored[: max(1, limit)]
        recall_items = [
            MemoryRecallItem(
                memoryId=record.memoryId,
                namespace=record.namespace,
                topic=record.topic,
                language=record.language,
                summary=record.summary,
                queryHints=record.queryHints,
                score=score,
                createdAt=record.createdAt,
            )
            for record, score in selected
        ]
        hints: list[str] = []
        seen: set[str] = set()
        for item in recall_items:
            for hint in item.queryHints:
                normalized = hint.strip().lower()
                if not normalized or normalized in seen:
                    continue
                seen.add(normalized)
                hints.append(hint.strip())
                if len(hints) >= max(1, query_hint_limit):
                    return recall_items, hints
        return recall_items, hints

    def write_run_memory(
        self,
        *,
        namespace: str,
        topic: str,
        language: str,
        report: str,
        queries: list[str],
        reference_titles: list[str],
        evidence_count: int,
        grounded_ratio: float,
    ) -> int:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - namespace: str，默认=无默认值，说明：命名空间标识，用于隔离记忆或索引数据。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - language: str，默认=无默认值，说明：由调用方提供的业务参数。
          - report: str，默认=无默认值，说明：由调用方提供的业务参数。
          - queries: list[str]，默认=无默认值，说明：查询语句集合，用于批量检索。
          - reference_titles: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - evidence_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - grounded_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：int
        - 执行步骤：
          1. 表达式执行：'Method "write_run_memory" of class "MemoryManager".'
          2. 变量赋值：normalized_topic <- ' '.join(topic.split()).strip()
          3. 条件判断：if not normalized_topic
          4. 变量赋值：report_summary <- ' '.join(report.split())[:480]
          5. 变量赋值：created_at <- datetime.now(timezone.utc).isoformat()
          6. 变量赋值：identity_seed <- f"{namespace}|{normalized_topic}|{language}|{'|'.join(reference_titles[:5])}|{len(report_summary)}"
        """


        normalized_topic = " ".join(topic.split()).strip()
        if not normalized_topic:
            return 0

        report_summary = " ".join(report.split())[:480]
        created_at = datetime.now(timezone.utc).isoformat()
        identity_seed = (
            f"{namespace}|{normalized_topic}|{language}|"
            f"{'|'.join(reference_titles[:5])}|{len(report_summary)}"
        )
        memory_id = hashlib.sha1(identity_seed.encode("utf-8", errors="ignore")).hexdigest()[:24]

        record = MemoryRecord(
            memoryId=memory_id,
            namespace=namespace,
            topic=normalized_topic,
            language=language,
            summary=report_summary,
            queryHints=queries[:8],
            referenceTitles=reference_titles[:12],
            evidenceCount=max(0, evidence_count),
            groundedRatio=max(0.0, min(1.0, grounded_ratio)),
            createdAt=created_at,
        )
        return self.store.append_records([record])

    def stats(self, namespace: str | None = None) -> dict[str, int]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - namespace: str | None，默认=None，说明：命名空间标识，用于隔离记忆或索引数据。
        - 输出数据结构：dict[str, int]
        - 执行步骤：
          1. 表达式执行：'Method "stats" of class "MemoryManager".'
          2. 结果返回：return self.store.stats(namespace=namespace)
        """


        return self.store.stats(namespace=namespace)
