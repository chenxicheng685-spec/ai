from app.orchestrator.planner import QueryPlanner


def test_refine_queries_expands_query_set() -> None:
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

