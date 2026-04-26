"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _build_payload
  - test_agent_state_transitions_in_trace
  - test_fetch_stage_retry_recovery_fallback
"""


from app.orchestrator.pipeline import AgentOrchestrator
from app.schemas.generate import GenerateRequest


def _build_payload(task_id: str) -> GenerateRequest:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - task_id: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：GenerateRequest
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_agent_strategy_loop.py".'
      2. 结果返回：return GenerateRequest(taskId=task_id, topic='大语言模型在医疗诊断中的应用', language='zh', maxReferences=10, searchDepth=8, useExternalKnowledge=False)
    """


    return GenerateRequest(
        taskId=task_id,
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        maxReferences=10,
        searchDepth=8,
        useExternalKnowledge=False,
    )


def test_agent_state_transitions_in_trace() -> None:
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
      2. 变量赋值：orchestrator <- AgentOrchestrator()
      3. 变量赋值：response <- orchestrator.run(_build_payload('state-machine-001'))
      4. Assert 语句
      5. Assert 语句
      6. Assert 语句
    """


    orchestrator = AgentOrchestrator()
    response = orchestrator.run(_build_payload("state-machine-001"))

    assert response.status == "success"
    assert response.strategyAudit is not None
    assert response.strategyAudit.retrievalIterations >= 1
    assert len(response.strategyAudit.retrieval) >= 1
    assert len(response.strategyAudit.evidence) >= 1
    assert response.runTrace is not None
    tools = [step.tool for step in response.runTrace.steps]
    assert "agent_state" in tools
    state_steps = [step for step in response.runTrace.steps if step.tool == "agent_state"]
    assert len(state_steps) >= 4


def test_fetch_stage_retry_recovery_fallback(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：orchestrator <- AgentOrchestrator()
      3. FunctionDef 语句
      4. 表达式执行：orchestrator.registry.register('fetch_content', _always_fail_fetch)
      5. 变量赋值：response <- orchestrator.run(_build_payload('state-machine-002'))
      6. Assert 语句
    """


    orchestrator = AgentOrchestrator()

    def _always_fail_fetch(*, candidates):
        raise RuntimeError(f"fetch fail for {len(candidates)} candidates")

    orchestrator.registry.register("fetch_content", _always_fail_fetch)
    response = orchestrator.run(_build_payload("state-machine-002"))

    assert response.status == "success"
    assert response.runTrace is not None
    tools = [step.tool for step in response.runTrace.steps]
    assert "stage_retry" in tools
    assert "stage_recovery" in tools
    fetch_steps = [step for step in response.runTrace.steps if step.tool == "fetch_content"]
    assert fetch_steps
    assert any(step.state.get("fallback") is True for step in fetch_steps)
