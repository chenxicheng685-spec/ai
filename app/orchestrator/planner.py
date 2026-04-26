"""
模块说明：
- 职责：Agent 主流程编排模块，负责多步骤决策与执行串联。
- 数据结构：
  - QueryPlanner，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - QueryPlanner
"""


from app.core.config import get_settings

ZH_TO_EN_HINTS = {
    "大语言模型": "large language model",
    "医疗": "medical",
    "诊断": "diagnosis",
    "决策系统": "decision system",
    "临床": "clinical",
    "幻觉": "hallucination",
    "风险": "risk",
    "缓解": "mitigation",
    "放射科": "radiology",
    "报告生成": "report generation",
    "提示工程": "prompt engineering",
    "证据约束": "evidence grounded",
    "问答": "qa",
    "可靠性": "reliability",
    "多模态": "multimodal",
    "机器人": "robotics",
    "量子计算": "quantum computing",
    "密码学": "cryptography",
    "碳中和": "carbon neutral",
    "新能源": "new energy",
}


class QueryPlanner:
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
          1. 表达式执行：'Internal helper for "app/orchestrator/planner.py".'
          2. 变量赋值：self.settings <- get_settings()
        """


        self.settings = get_settings()

    def plan(self, topic: str, language: str) -> list[str]:
        """
        函数说明：
        - 作用：编排函数，负责衔接工具调用与状态推进。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
          - language: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[str]
        - 执行步骤：
          1. 表达式执行：'Method "plan" of class "QueryPlanner".'
          2. 变量赋值：base_topic <- ' '.join(topic.strip().split())
          3. 条件判断：if not base_topic
          4. AnnAssign 语句
          5. 条件判断：if language == 'en'
          6. 变量赋值：deduped <- [q for q in dict.fromkeys(queries) if q]
        """


        base_topic = " ".join(topic.strip().split())
        if not base_topic:
            return []

        queries: list[str] = []
        if language == "en":
            queries.extend(
                [
                    f"{base_topic} survey",
                    f"{base_topic} benchmark",
                    f"{base_topic} challenges",
                    f"{base_topic} systematic review",
                ]
            )
        else:
            queries.extend(
                [
                    f"{base_topic} 综述",
                    f"{base_topic} 方法 对比",
                    f"{base_topic} 挑战 展望",
                ]
            )
            hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in base_topic]
            if hints:
                queries.append(f"{' '.join(hints)} survey")
                queries.append(f"{' '.join(hints)} benchmark")
            else:
                queries.append(f"{base_topic} survey")

        deduped = [q for q in dict.fromkeys(queries) if q]
        max_q = self.settings.planner_max_queries
        min_q = self.settings.planner_min_queries
        bounded = deduped[:max_q]
        if len(bounded) >= min_q:
            return bounded

        # Ensure minimum query count for stable retrieval.
        filler = [f"{base_topic} review", f"{base_topic} trend analysis"]
        for extra in filler:
            if extra not in bounded:
                bounded.append(extra)
            if len(bounded) >= min_q:
                break
        return bounded[:max_q]

    def refine_queries(
        self,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        deficit: int,
    ) -> list[str]:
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
          - deficit: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[str]
        - 执行步骤：
          1. 表达式执行：'Method "refine_queries" of class "QueryPlanner".'
          2. 变量赋值：base <- ' '.join(topic.strip().split())
          3. 条件判断：if not base
          4. 变量赋值：refined <- list(dict.fromkeys(current_queries))
          5. 条件判断：if language == 'en'
          6. 变量赋值：refined_tagged <- [f'{query} round{iteration + 1}' for query in candidates]
        """


        base = " ".join(topic.strip().split())
        if not base:
            return current_queries

        refined = list(dict.fromkeys(current_queries))
        if language == "en":
            candidates = [
                f"{base} clinical evaluation",
                f"{base} reliability",
                f"{base} safety",
                f"{base} evidence grounded",
            ]
        else:
            candidates = [
                f"{base} 临床 评估",
                f"{base} 可靠性 安全性",
                f"{base} 事实 约束",
                f"{base} 应用 案例",
            ]
            hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in base]
            if hints:
                candidates.append(f"{' '.join(hints)} evidence grounded")
                candidates.append(f"{' '.join(hints)} clinical evaluation")

        # Add a deterministic refinement tag to avoid repeating exactly the same retrieval intent.
        refined_tagged = [f"{query} round{iteration+1}" for query in candidates]
        for query in refined_tagged:
            if query not in refined:
                refined.append(query)

        # Slightly expand when deficit is large.
        if deficit >= 4 and language == "en":
            extra = f"{base} recent progress"
            if extra not in refined:
                refined.append(extra)
        elif deficit >= 4:
            extra = f"{base} 最新 进展"
            if extra not in refined:
                refined.append(extra)

        return refined[: max(self.settings.planner_max_queries + 4, len(current_queries))]

    def rebalance_queries(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        dominant_source: str,
    ) -> list[str]:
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
          - dominant_source: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[str]
        - 执行步骤：
          1. 表达式执行：'Method "rebalance_queries" of class "QueryPlanner".'
          2. 变量赋值：base <- ' '.join(topic.strip().split())
          3. 条件判断：if not base
          4. 变量赋值：rebalanced <- list(dict.fromkeys(current_queries))
          5. 变量赋值：dominant <- dominant_source.strip().lower()
          6. 条件判断：if language == 'en'
        """


        base = " ".join(topic.strip().split())
        if not base:
            return current_queries

        rebalanced = list(dict.fromkeys(current_queries))
        dominant = dominant_source.strip().lower()

        if language == "en":
            candidates = [
                f"{base} systematic review",
                f"{base} evidence based",
                f"{base} clinical evaluation",
                f"{base} benchmark dataset",
            ]
            if dominant == "mock":
                candidates.extend(
                    [
                        f"{base} arxiv",
                        f"{base} pubmed",
                    ]
                )
        else:
            candidates = [
                f"{base} 系统综述",
                f"{base} 证据 评估",
                f"{base} 临床 验证",
                f"{base} 基准 数据集",
            ]
            if dominant == "mock":
                candidates.extend(
                    [
                        f"{base} arxiv",
                        f"{base} pubmed",
                    ]
                )
            hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in base]
            if hints:
                candidates.append(f"{' '.join(hints)} systematic review")

        for query in candidates:
            if query not in rebalanced:
                rebalanced.append(query)

        return rebalanced[: max(self.settings.planner_max_queries + 6, len(current_queries))]
