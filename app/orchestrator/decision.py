"""
模块说明：
- 职责：Agent 主流程编排模块，负责多步骤决策与执行串联。
- 数据结构：
  - DecisionResult，字段示例：decision: str, action: str, reason: str, refined_queries: list[str]
  - EvidenceDecisionResult，字段示例：action: str, reason: str, source: str, confidence: float
  - ReactDecisionEngine，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - DecisionResult
  - EvidenceDecisionResult
  - _extract_json_object
  - _safe_confidence
  - ReactDecisionEngine
"""


import json
from dataclasses import dataclass

import httpx

from app.core.config import get_settings
from app.orchestrator.planner import QueryPlanner


@dataclass
class DecisionResult:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - decision: str
      - action: str
      - reason: str
      - refined_queries: list[str]
      - source: str
      - next_search_depth: int | None
      - confidence: float
      - strategy: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    decision: str
    action: str
    reason: str
    refined_queries: list[str]
    source: str
    next_search_depth: int | None = None
    confidence: float = 0.0
    strategy: str = "default"


@dataclass
class EvidenceDecisionResult:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - action: str
      - reason: str
      - source: str
      - confidence: float
    - 参数注入：实例化参数由调用方构造并传入。
    """


    action: str
    reason: str
    source: str
    confidence: float = 0.0


def _extract_json_object(text: str) -> dict:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：dict
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/orchestrator/decision.py".'
      2. 变量赋值：raw <- text.strip()
      3. 条件判断：if raw.startswith('```')
      4. 变量赋值：start <- raw.find('{')
      5. 变量赋值：end <- raw.rfind('}')
      6. 条件判断：if start == -1 or end == -1 or end <= start
    """


    raw = text.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if "\n" in raw:
            raw = raw.split("\n", 1)[1]
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in LLM output.")
    return json.loads(raw[start : end + 1])


def _safe_confidence(value: object) -> float:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - value: object，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：float
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/orchestrator/decision.py".'
      2. 异常处理：try/except 分支控制
      3. 结果返回：return round(min(1.0, max(0.0, score)), 3)
    """


    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0
    return round(min(1.0, max(0.0, score)), 3)


class ReactDecisionEngine:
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
          1. 表达式执行：'Internal helper for "app/orchestrator/decision.py".'
          2. 变量赋值：self.settings <- get_settings()
          3. 变量赋值：self.planner <- QueryPlanner()
        """


        self.settings = get_settings()
        self.planner = QueryPlanner()

    def decide_next_step(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        target_references: int,
        current_references: int,
        deficit: int,
        top_titles: list[str],
        current_search_depth: int,
        source_distribution: dict[str, int],
        relevance_ratio: float,
        grounding_signal: float,
    ) -> DecisionResult:
        """
        函数说明：
        - 作用：编排函数，负责衔接工具调用与状态推进。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - language: str，默认=无默认值，说明：由调用方提供的业务参数。
          - current_queries: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - iteration: int，默认=无默认值，说明：当前循环/策略迭代轮次。
          - max_iterations: int，默认=无默认值，说明：允许的最大迭代轮次。
          - target_references: int，默认=无默认值，说明：由调用方提供的业务参数。
          - current_references: int，默认=无默认值，说明：由调用方提供的业务参数。
          - deficit: int，默认=无默认值，说明：由调用方提供的业务参数。
          - top_titles: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - current_search_depth: int，默认=无默认值，说明：由调用方提供的业务参数。
          - source_distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
          - relevance_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
          - grounding_signal: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：DecisionResult
        - 执行步骤：
          1. 表达式执行：'Method "decide_next_step" of class "ReactDecisionEngine".'
          2. 变量赋值：mode <- self.settings.react_decider_mode.strip().lower()
          3. 条件判断：if mode not in {'rule', 'qwen', 'auto'}
          4. 条件判断：if mode == 'rule'
          5. 条件判断：if mode == 'auto' and (not self.settings.qwen_api_key.strip())
          6. 变量赋值：(llm_result, llm_error) <- self._qwen_decide(topic=topic, language=language, current_queries=current_queries, iteration=iteration, max_iterations=max_iterations, target_references=target_references, current_references=current_references, deficit=deficit, top_titles=top_titles, current_search_depth=current_search_depth, source_distribution=source_distribution, relevance_ratio=relevance_ratio, grounding_signal=grounding_signal)
        """


        mode = self.settings.react_decider_mode.strip().lower()
        if mode not in {"rule", "qwen", "auto"}:
            mode = "rule"

        if mode == "rule":
            return self._rule_decide(
                topic=topic,
                language=language,
                current_queries=current_queries,
                iteration=iteration,
                max_iterations=max_iterations,
                target_references=target_references,
                current_references=current_references,
                deficit=deficit,
                current_search_depth=current_search_depth,
                source_distribution=source_distribution,
                relevance_ratio=relevance_ratio,
                grounding_signal=grounding_signal,
            )

        if mode == "auto" and not self.settings.qwen_api_key.strip():
            return self._rule_decide(
                topic=topic,
                language=language,
                current_queries=current_queries,
                iteration=iteration,
                max_iterations=max_iterations,
                target_references=target_references,
                current_references=current_references,
                deficit=deficit,
                current_search_depth=current_search_depth,
                source_distribution=source_distribution,
                relevance_ratio=relevance_ratio,
                grounding_signal=grounding_signal,
            )

        llm_result, llm_error = self._qwen_decide(
            topic=topic,
            language=language,
            current_queries=current_queries,
            iteration=iteration,
            max_iterations=max_iterations,
            target_references=target_references,
            current_references=current_references,
            deficit=deficit,
            top_titles=top_titles,
            current_search_depth=current_search_depth,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
            grounding_signal=grounding_signal,
        )
        if llm_result is not None:
            return llm_result

        fallback = self._rule_decide(
            topic=topic,
            language=language,
            current_queries=current_queries,
            iteration=iteration,
            max_iterations=max_iterations,
            target_references=target_references,
            current_references=current_references,
            deficit=deficit,
            current_search_depth=current_search_depth,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
            grounding_signal=grounding_signal,
        )
        if llm_error:
            fallback.source = "rule_fallback"
            fallback.reason = f"{fallback.reason} (Qwen fallback: {llm_error})"
        return fallback

    def decide_evidence_strategy(
        self,
        *,
        topic: str,
        query: str,
        iteration: int,
        retrieval_mode: str,
        lexical_count: int,
        vector_count: int,
        merged_count: int,
        avg_score: float,
        source_distribution: dict[str, int],
        relevance_ratio: float,
    ) -> EvidenceDecisionResult:
        """
        函数说明：
        - 作用：编排函数，负责衔接工具调用与状态推进。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - query: str，默认=无默认值，说明：单条查询语句。
          - iteration: int，默认=无默认值，说明：当前循环/策略迭代轮次。
          - retrieval_mode: str，默认=无默认值，说明：由调用方提供的业务参数。
          - lexical_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - vector_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - merged_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - avg_score: float，默认=无默认值，说明：由调用方提供的业务参数。
          - source_distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
          - relevance_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：EvidenceDecisionResult
        - 执行步骤：
          1. 表达式执行：'Method "decide_evidence_strategy" of class "ReactDecisionEngine".'
          2. 变量赋值：mode <- self.settings.react_decider_mode.strip().lower()
          3. 条件判断：if mode not in {'rule', 'qwen', 'auto'}
          4. 条件判断：if mode == 'rule'
          5. 条件判断：if mode == 'auto' and (not self.settings.qwen_api_key.strip())
          6. 变量赋值：(llm_result, llm_error) <- self._qwen_decide_evidence(topic=topic, query=query, iteration=iteration, retrieval_mode=retrieval_mode, lexical_count=lexical_count, vector_count=vector_count, merged_count=merged_count, avg_score=avg_score, source_distribution=source_distribution, relevance_ratio=relevance_ratio)
        """


        mode = self.settings.react_decider_mode.strip().lower()
        if mode not in {"rule", "qwen", "auto"}:
            mode = "rule"

        if mode == "rule":
            return self._rule_evidence_decide(
                retrieval_mode=retrieval_mode,
                lexical_count=lexical_count,
                vector_count=vector_count,
                merged_count=merged_count,
                avg_score=avg_score,
                source_distribution=source_distribution,
                relevance_ratio=relevance_ratio,
            )

        if mode == "auto" and not self.settings.qwen_api_key.strip():
            return self._rule_evidence_decide(
                retrieval_mode=retrieval_mode,
                lexical_count=lexical_count,
                vector_count=vector_count,
                merged_count=merged_count,
                avg_score=avg_score,
                source_distribution=source_distribution,
                relevance_ratio=relevance_ratio,
            )

        llm_result, llm_error = self._qwen_decide_evidence(
            topic=topic,
            query=query,
            iteration=iteration,
            retrieval_mode=retrieval_mode,
            lexical_count=lexical_count,
            vector_count=vector_count,
            merged_count=merged_count,
            avg_score=avg_score,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
        )
        if llm_result is not None:
            return llm_result

        fallback = self._rule_evidence_decide(
            retrieval_mode=retrieval_mode,
            lexical_count=lexical_count,
            vector_count=vector_count,
            merged_count=merged_count,
            avg_score=avg_score,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
        )
        if llm_error:
            fallback.source = "rule_fallback"
            fallback.reason = f"{fallback.reason} (Qwen fallback: {llm_error})"
        return fallback

    @staticmethod
    def _dominant_source(source_distribution: dict[str, int]) -> tuple[str, float]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - source_distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：tuple[str, float]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/decision.py".'
          2. 条件判断：if not source_distribution
          3. 变量赋值：total <- sum((max(0, count) for count in source_distribution.values()))
          4. 条件判断：if total <= 0
          5. 变量赋值：(source, count) <- max(source_distribution.items(), key=lambda item: item[1])
          6. 结果返回：return (source, round(count / total, 4))
        """


        if not source_distribution:
            return "", 0.0
        total = sum(max(0, count) for count in source_distribution.values())
        if total <= 0:
            return "", 0.0
        source, count = max(source_distribution.items(), key=lambda item: item[1])
        return source, round(count / total, 4)

    def _rule_decide(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        target_references: int,
        current_references: int,
        deficit: int,
        current_search_depth: int,
        source_distribution: dict[str, int],
        relevance_ratio: float,
        grounding_signal: float,
    ) -> DecisionResult:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - language: str，默认=无默认值，说明：由调用方提供的业务参数。
          - current_queries: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - iteration: int，默认=无默认值，说明：当前循环/策略迭代轮次。
          - max_iterations: int，默认=无默认值，说明：允许的最大迭代轮次。
          - target_references: int，默认=无默认值，说明：由调用方提供的业务参数。
          - current_references: int，默认=无默认值，说明：由调用方提供的业务参数。
          - deficit: int，默认=无默认值，说明：由调用方提供的业务参数。
          - current_search_depth: int，默认=无默认值，说明：由调用方提供的业务参数。
          - source_distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
          - relevance_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
          - grounding_signal: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：DecisionResult
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/decision.py".'
          2. 变量赋值：coverage_ratio <- current_references / max(1, target_references)
          3. 变量赋值：(dominant_source, dominant_ratio) <- self._dominant_source(source_distribution)
          4. 条件判断：if deficit <= 0 and relevance_ratio >= self.settings.react_min_relevance_ratio and (grounding_signal >= self.settings.react_min_grounding_signal)
          5. 条件判断：if iteration >= max_iterations
          6. 条件判断：if coverage_ratio < 0.55 and current_search_depth < self.settings.react_max_search_depth
        """


        coverage_ratio = current_references / max(1, target_references)
        dominant_source, dominant_ratio = self._dominant_source(source_distribution)

        if (
            deficit <= 0
            and relevance_ratio >= self.settings.react_min_relevance_ratio
            and grounding_signal >= self.settings.react_min_grounding_signal
        ):
            return DecisionResult(
                decision="stop",
                action="stop",
                reason="Coverage, relevance, and grounding signals are sufficient.",
                refined_queries=current_queries,
                source="rule",
                next_search_depth=current_search_depth,
                confidence=0.95,
                strategy="coverage_satisfied",
            )
        if iteration >= max_iterations:
            return DecisionResult(
                decision="stop",
                action="stop",
                reason="Reached maximum iteration budget.",
                refined_queries=current_queries,
                source="rule",
                next_search_depth=current_search_depth,
                confidence=0.9,
                strategy="budget_stop",
            )
        if (
            coverage_ratio < 0.55
            and current_search_depth < self.settings.react_max_search_depth
        ):
            next_depth = min(
                current_search_depth + self.settings.react_depth_step,
                self.settings.react_max_search_depth,
            )
            return DecisionResult(
                decision="refine",
                action="expand_depth",
                reason=(
                    f"Coverage ratio {coverage_ratio:.2f} is low; expand search depth "
                    f"from {current_search_depth} to {next_depth}."
                ),
                refined_queries=current_queries,
                source="rule",
                next_search_depth=next_depth,
                confidence=0.82,
                strategy="expand_depth",
            )

        if (
            dominant_source == "mock"
            and dominant_ratio >= self.settings.react_mock_source_threshold
        ):
            rebalanced = self.planner.rebalance_queries(
                topic=topic,
                language=language,
                current_queries=current_queries,
                dominant_source=dominant_source,
            )
            return DecisionResult(
                decision="refine",
                action="rebalance_sources",
                reason=(
                    f"Source distribution is skewed to {dominant_source} ({dominant_ratio:.2f}); "
                    "rebalance retrieval queries."
                ),
                refined_queries=rebalanced,
                source="rule",
                next_search_depth=current_search_depth,
                confidence=0.8,
                strategy="rebalance_sources",
            )

        refined = self.planner.refine_queries(
            topic=topic,
            language=language,
            current_queries=current_queries,
            iteration=iteration,
            deficit=deficit,
        )
        return DecisionResult(
            decision="refine",
            action="refine_queries",
            reason=f"Current references insufficient by {deficit}; refine retrieval queries.",
            refined_queries=refined,
            source="rule",
            next_search_depth=current_search_depth,
            confidence=0.78,
            strategy="refine_queries",
        )

    def _rule_evidence_decide(
        self,
        *,
        retrieval_mode: str,
        lexical_count: int,
        vector_count: int,
        merged_count: int,
        avg_score: float,
        source_distribution: dict[str, int],
        relevance_ratio: float,
    ) -> EvidenceDecisionResult:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - retrieval_mode: str，默认=无默认值，说明：由调用方提供的业务参数。
          - lexical_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - vector_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - merged_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - avg_score: float，默认=无默认值，说明：由调用方提供的业务参数。
          - source_distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
          - relevance_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：EvidenceDecisionResult
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/decision.py".'
          2. 变量赋值：(dominant_source, dominant_ratio) <- self._dominant_source(source_distribution)
          3. 变量赋值：mode <- retrieval_mode.strip().lower()
          4. 条件判断：if merged_count <= 0
          5. 条件判断：if merged_count <= 1
          6. 条件判断：if mode != 'lexical' and vector_count > 0 and (lexical_count > 0) and (avg_score < self.settings.react_evidence_low_score_threshold or relevance_ratio < self.settings.react_evidence_low_relevance_threshold or (dominant_source == 'mock' and dominant_ratio >= self.settings.react_mock_source_threshold))
        """


        dominant_source, dominant_ratio = self._dominant_source(source_distribution)
        mode = retrieval_mode.strip().lower()

        if merged_count <= 0:
            return EvidenceDecisionResult(
                action="skip_rerank",
                reason="No evidence chunks available.",
                source="rule",
                confidence=0.95,
            )
        if merged_count <= 1:
            return EvidenceDecisionResult(
                action="skip_rerank",
                reason="Evidence count is too small for meaningful reranking.",
                source="rule",
                confidence=0.9,
            )

        if (
            mode != "lexical"
            and vector_count > 0
            and lexical_count > 0
            and (
                avg_score < self.settings.react_evidence_low_score_threshold
                or relevance_ratio < self.settings.react_evidence_low_relevance_threshold
                or (
                    dominant_source == "mock"
                    and dominant_ratio >= self.settings.react_mock_source_threshold
                )
            )
        ):
            return EvidenceDecisionResult(
                action="degrade_to_lexical",
                reason=(
                    f"Evidence quality is unstable (avg={avg_score:.3f}, relevance={relevance_ratio:.3f}); "
                    "degrade to lexical evidence before reranking."
                ),
                source="rule",
                confidence=0.83,
            )

        return EvidenceDecisionResult(
            action="apply_rerank",
            reason="Evidence set is adequate; apply evidence reranker.",
            source="rule",
            confidence=0.8,
        )

    def _qwen_decide(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        target_references: int,
        current_references: int,
        deficit: int,
        top_titles: list[str],
        current_search_depth: int,
        source_distribution: dict[str, int],
        relevance_ratio: float,
        grounding_signal: float,
    ) -> tuple[DecisionResult | None, str | None]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - language: str，默认=无默认值，说明：由调用方提供的业务参数。
          - current_queries: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - iteration: int，默认=无默认值，说明：当前循环/策略迭代轮次。
          - max_iterations: int，默认=无默认值，说明：允许的最大迭代轮次。
          - target_references: int，默认=无默认值，说明：由调用方提供的业务参数。
          - current_references: int，默认=无默认值，说明：由调用方提供的业务参数。
          - deficit: int，默认=无默认值，说明：由调用方提供的业务参数。
          - top_titles: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
          - current_search_depth: int，默认=无默认值，说明：由调用方提供的业务参数。
          - source_distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
          - relevance_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
          - grounding_signal: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：tuple[DecisionResult | None, str | None]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/decision.py".'
          2. 条件判断：if not self.settings.qwen_api_key.strip()
          3. 变量赋值：payload <- {'model': self.settings.qwen_model, 'temperature': self.settings.qwen_temperature, 'max_tokens': self.settings.qwen_max_output_tokens, 'response_format': {'type': 'json_object'}, 'messages': [{'role': 'system', 'content': 'You are a retrieval strategy decider in a ReAct pipeline. Return strict JSON with keys: action, reason, refined_queries, next_search_depth, confidence. action must be one of: stop, refine_queries, expand_depth, rebalance_sources. If action is refine_queries or rebalance_sources, provide 3-10 concise queries.'}, {'role': 'user', 'content': json.dumps({'topic': topic, 'language': language, 'iteration': iteration, 'max_iterations': max_iterations, 'target_references': target_references, 'current_references': current_references, 'deficit': deficit, 'current_queries': current_queries, 'top_titles': top_titles[:6], 'current_search_depth': current_search_depth, 'source_distribution': source_distribution, 'relevance_ratio': relevance_ratio, 'grounding_signal': grounding_signal}, ensure_ascii=False)}]}
          4. 变量赋值：url <- f"{self.settings.qwen_base_url.rstrip('/')}/chat/completions"
          5. 变量赋值：headers <- {'Authorization': f'Bearer {self.settings.qwen_api_key}'}
          6. 异常处理：try/except 分支控制
        """


        if not self.settings.qwen_api_key.strip():
            return None, "missing_api_key"

        payload = {
            "model": self.settings.qwen_model,
            "temperature": self.settings.qwen_temperature,
            "max_tokens": self.settings.qwen_max_output_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a retrieval strategy decider in a ReAct pipeline. "
                        "Return strict JSON with keys: action, reason, refined_queries, "
                        "next_search_depth, confidence. "
                        "action must be one of: stop, refine_queries, expand_depth, rebalance_sources. "
                        "If action is refine_queries or rebalance_sources, provide 3-10 concise queries."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "topic": topic,
                            "language": language,
                            "iteration": iteration,
                            "max_iterations": max_iterations,
                            "target_references": target_references,
                            "current_references": current_references,
                            "deficit": deficit,
                            "current_queries": current_queries,
                            "top_titles": top_titles[:6],
                            "current_search_depth": current_search_depth,
                            "source_distribution": source_distribution,
                            "relevance_ratio": relevance_ratio,
                            "grounding_signal": grounding_signal,
                        },
                        ensure_ascii=False,
                    ),
                },
            ],
        }

        url = f"{self.settings.qwen_base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.settings.qwen_api_key}"}
        try:
            response = httpx.post(
                url,
                headers=headers,
                json=payload,
                timeout=self.settings.request_timeout_seconds,
            )
            response.raise_for_status()
            body = response.json()
            content = body["choices"][0]["message"]["content"]
            if isinstance(content, list):
                parts: list[str] = []
                for item in content:
                    if isinstance(item, dict) and "text" in item:
                        parts.append(str(item.get("text", "")))
                    else:
                        parts.append(str(item))
                content = "\n".join(parts)
            elif not isinstance(content, str):
                content = str(content)

            parsed = _extract_json_object(content)
            action = str(parsed.get("action", "")).strip().lower()
            if action not in {"stop", "refine_queries", "expand_depth", "rebalance_sources"}:
                return None, f"invalid_action:{action or 'empty'}"
            refined_queries = parsed.get("refined_queries", [])
            if not isinstance(refined_queries, list):
                refined_queries = []
            refined_queries = [str(item).strip() for item in refined_queries if str(item).strip()]
            reason = str(parsed.get("reason", "")).strip() or "Decided by Qwen."

            next_depth_raw = parsed.get("next_search_depth", current_search_depth)
            try:
                next_depth = int(next_depth_raw)
            except (TypeError, ValueError):
                next_depth = current_search_depth
            next_depth = max(1, next_depth)

            if action in {"refine_queries", "rebalance_sources"} and not refined_queries:
                return None, f"{action}_without_queries"

            if action == "expand_depth" and next_depth <= current_search_depth:
                next_depth = min(
                    current_search_depth + self.settings.react_depth_step,
                    self.settings.react_max_search_depth,
                )

            return DecisionResult(
                decision="stop" if action == "stop" else "refine",
                action=action,
                reason=reason,
                refined_queries=refined_queries if refined_queries else current_queries,
                source="qwen",
                next_search_depth=next_depth,
                confidence=_safe_confidence(parsed.get("confidence", 0.0)),
                strategy=action,
            ), None
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            return None, f"http_status:{status}"
        except Exception as exc:
            return None, f"{type(exc).__name__}:{str(exc)[:120]}"

    def _qwen_decide_evidence(
        self,
        *,
        topic: str,
        query: str,
        iteration: int,
        retrieval_mode: str,
        lexical_count: int,
        vector_count: int,
        merged_count: int,
        avg_score: float,
        source_distribution: dict[str, int],
        relevance_ratio: float,
    ) -> tuple[EvidenceDecisionResult | None, str | None]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - query: str，默认=无默认值，说明：单条查询语句。
          - iteration: int，默认=无默认值，说明：当前循环/策略迭代轮次。
          - retrieval_mode: str，默认=无默认值，说明：由调用方提供的业务参数。
          - lexical_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - vector_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - merged_count: int，默认=无默认值，说明：由调用方提供的业务参数。
          - avg_score: float，默认=无默认值，说明：由调用方提供的业务参数。
          - source_distribution: dict[str, int]，默认=无默认值，说明：由调用方提供的业务参数。
          - relevance_ratio: float，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：tuple[EvidenceDecisionResult | None, str | None]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/orchestrator/decision.py".'
          2. 条件判断：if not self.settings.qwen_api_key.strip()
          3. 变量赋值：payload <- {'model': self.settings.qwen_model, 'temperature': self.settings.qwen_temperature, 'max_tokens': self.settings.qwen_max_output_tokens, 'response_format': {'type': 'json_object'}, 'messages': [{'role': 'system', 'content': 'You are an evidence-stage strategy decider. Return strict JSON with keys: action, reason, confidence. action must be one of: apply_rerank, skip_rerank, degrade_to_lexical.'}, {'role': 'user', 'content': json.dumps({'topic': topic, 'query': query, 'iteration': iteration, 'retrieval_mode': retrieval_mode, 'lexical_count': lexical_count, 'vector_count': vector_count, 'merged_count': merged_count, 'avg_score': avg_score, 'source_distribution': source_distribution, 'relevance_ratio': relevance_ratio}, ensure_ascii=False)}]}
          4. 变量赋值：url <- f"{self.settings.qwen_base_url.rstrip('/')}/chat/completions"
          5. 变量赋值：headers <- {'Authorization': f'Bearer {self.settings.qwen_api_key}'}
          6. 异常处理：try/except 分支控制
        """


        if not self.settings.qwen_api_key.strip():
            return None, "missing_api_key"

        payload = {
            "model": self.settings.qwen_model,
            "temperature": self.settings.qwen_temperature,
            "max_tokens": self.settings.qwen_max_output_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an evidence-stage strategy decider. "
                        "Return strict JSON with keys: action, reason, confidence. "
                        "action must be one of: apply_rerank, skip_rerank, degrade_to_lexical."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "topic": topic,
                            "query": query,
                            "iteration": iteration,
                            "retrieval_mode": retrieval_mode,
                            "lexical_count": lexical_count,
                            "vector_count": vector_count,
                            "merged_count": merged_count,
                            "avg_score": avg_score,
                            "source_distribution": source_distribution,
                            "relevance_ratio": relevance_ratio,
                        },
                        ensure_ascii=False,
                    ),
                },
            ],
        }

        url = f"{self.settings.qwen_base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.settings.qwen_api_key}"}
        try:
            response = httpx.post(
                url,
                headers=headers,
                json=payload,
                timeout=self.settings.request_timeout_seconds,
            )
            response.raise_for_status()
            body = response.json()
            content = body["choices"][0]["message"]["content"]
            if isinstance(content, list):
                parts: list[str] = []
                for item in content:
                    if isinstance(item, dict) and "text" in item:
                        parts.append(str(item.get("text", "")))
                    else:
                        parts.append(str(item))
                content = "\n".join(parts)
            elif not isinstance(content, str):
                content = str(content)
            parsed = _extract_json_object(content)
            action = str(parsed.get("action", "")).strip().lower()
            if action not in {"apply_rerank", "skip_rerank", "degrade_to_lexical"}:
                return None, f"invalid_evidence_action:{action or 'empty'}"
            reason = str(parsed.get("reason", "")).strip() or "Evidence strategy decided by Qwen."
            return EvidenceDecisionResult(
                action=action,
                reason=reason,
                source="qwen",
                confidence=_safe_confidence(parsed.get("confidence", 0.0)),
            ), None
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            return None, f"http_status:{status}"
        except Exception as exc:
            return None, f"{type(exc).__name__}:{str(exc)[:120]}"
