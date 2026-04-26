"""
模块说明：
- 职责：工具层模块，提供检索、摘要、写作等可调用能力。
- 数据结构：
  - SearchProvider (继承 Protocol)，字段示例：name: str
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - SearchProvider
"""


from typing import Protocol

from app.schemas.generate import ReferenceCandidate


class SearchProvider(Protocol):
    """
    类说明：
    - 作用：协议接口类，用于约束实现方的方法签名。
    - 数据结构：
      - name: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    name: str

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
          1. 表达式执行：'Return candidate papers for one query.'
        """


