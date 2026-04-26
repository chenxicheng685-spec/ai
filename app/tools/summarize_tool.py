"""
模块说明：
- 职责：工具层模块，提供检索、摘要、写作等可调用能力。
- 数据结构：
  - SummarizeTool，以方法行为为主。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _first_sentence
  - SummarizeTool
"""


from app.schemas.generate import ReferenceCandidate, ReferenceSummary


def _first_sentence(text: str) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/tools/summarize_tool.py".'
      2. 变量赋值：cleaned <- text.strip().replace('\n', ' ')
      3. 条件判断：if not cleaned
      4. 循环处理：for marker in ['. ', '。', '; ', '；']
      5. 结果返回：return cleaned
    """


    cleaned = text.strip().replace("\n", " ")
    if not cleaned:
        return ""
    for marker in [". ", "。", "; ", "；"]:
        parts = cleaned.split(marker)
        if parts and parts[0]:
            return parts[0].strip()
    return cleaned


class SummarizeTool:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def summarize(self, candidate: ReferenceCandidate) -> ReferenceSummary:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - candidate: ReferenceCandidate，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：ReferenceSummary
        - 执行步骤：
          1. 表达式执行：'Method "summarize" of class "SummarizeTool".'
          2. 变量赋值：sentence <- _first_sentence(candidate.abstract)
          3. 变量赋值：method <- sentence or 'Method details are not explicitly available in the current source.'
          4. 变量赋值：contribution <- f"This work contributes evidence related to '{candidate.matchedQuery or 'the target topic'}'."
          5. 变量赋值：conclusion <- 'The paper supports the current review direction and should be compared with peer methods.'
          6. 变量赋值：limitation <- 'Findings are summarized from metadata/abstract only in Week 1 MVP.'
        """


        sentence = _first_sentence(candidate.abstract)
        method = sentence or "Method details are not explicitly available in the current source."
        contribution = (
            f"This work contributes evidence related to '{candidate.matchedQuery or 'the target topic'}'."
        )
        conclusion = "The paper supports the current review direction and should be compared with peer methods."
        limitation = "Findings are summarized from metadata/abstract only in Week 1 MVP."

        citation = f"{candidate.title} ({candidate.year if candidate.year else 'n.d.'})"
        return ReferenceSummary(
            title=candidate.title,
            method=method,
            contribution=contribution,
            conclusion=conclusion,
            limitation=limitation,
            citation=citation,
            url=candidate.url,
            doi=candidate.doi,
            year=candidate.year,
            source=candidate.source,
        )

    def batch_summarize(self, candidates: list[ReferenceCandidate]) -> list[ReferenceSummary]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - candidates: list[ReferenceCandidate]，默认=无默认值，说明：候选文献集合，待过滤和排序。
        - 输出数据结构：list[ReferenceSummary]
        - 执行步骤：
          1. 表达式执行：'Method "batch_summarize" of class "SummarizeTool".'
          2. 结果返回：return [self.summarize(candidate) for candidate in candidates]
        """


        return [self.summarize(candidate) for candidate in candidates]

