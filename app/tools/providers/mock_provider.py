"""
模块说明：
- 职责：工具层模块，提供检索、摘要、写作等可调用能力。
- 数据结构：
  - MockSearchProvider，字段示例：name: 未显式类型
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - MockSearchProvider
"""


from app.data.mock_corpus import MOCK_PAPERS
from app.schemas.generate import ReferenceCandidate
from app.tools.search_utils import score_document


class MockSearchProvider:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - name: 未显式类型
    - 参数注入：实例化参数由调用方构造并传入。
    """


    name = "mock"

    def search(self, query: str, depth: int) -> list[ReferenceCandidate]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - query: str，默认=无默认值，说明：单条查询语句。
          - depth: int，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：list[ReferenceCandidate]
        - 执行步骤：
          1. 表达式执行：'Method "search" of class "MockSearchProvider".'
          2. AnnAssign 语句
          3. 循环处理：for row in MOCK_PAPERS
          4. 表达式执行：scored.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
          5. 结果返回：return scored[:max(1, depth)]
        """


        scored: list[ReferenceCandidate] = []
        for row in MOCK_PAPERS:
            score = score_document(query, str(row["title"]), str(row["abstract"]))
            if score <= 0:
                continue
            scored.append(
                ReferenceCandidate(
                    title=str(row["title"]),
                    url=str(row["url"]),
                    doi=row.get("doi"),
                    year=row.get("year"),
                    source=str(row.get("source", self.name)),
                    abstract=str(row.get("abstract", "")),
                    score=score,
                    matchedQuery=query,
                )
            )

        scored.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
        return scored[: max(1, depth)]

