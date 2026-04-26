"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_refine_queries_expands_query_set
"""


from app.orchestrator.planner import QueryPlanner


def test_refine_queries_expands_query_set() -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：planner <- QueryPlanner()
      3. 变量赋值：base_queries <- planner.plan('大语言模型在医疗诊断中的应用', 'zh')
      4. 变量赋值：refined <- planner.refine_queries(topic='大语言模型在医疗诊断中的应用', language='zh', current_queries=base_queries, iteration=1, deficit=3)
      5. Assert 语句
      6. Assert 语句
    """


    planner = QueryPlanner()
    base_queries = planner.plan("大语言模型在医疗诊断中的应用", "zh")
    refined = planner.refine_queries(
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        current_queries=base_queries,
        iteration=1,
        deficit=3,
    )
    assert len(refined) >= len(base_queries)
    assert any("round2" in query for query in refined)

