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
    """Rule-based query planner for Week 1 MVP."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def plan(self, topic: str, language: str) -> list[str]:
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
