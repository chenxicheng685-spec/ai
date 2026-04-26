"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_memory_manager_write_and_recall
  - test_orchestrator_memory_recall_write
"""


from pathlib import Path

from app.core.config import get_settings
from app.memory.manager import MemoryManager
from app.orchestrator.pipeline import AgentOrchestrator
from app.schemas.generate import GenerateRequest


def test_memory_manager_write_and_recall() -> None:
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
      2. 变量赋值：storage <- Path('data/test_memory_manager.jsonl')
      3. 条件判断：if storage.exists()
      4. 变量赋值：manager <- MemoryManager(str(storage))
      5. 变量赋值：written <- manager.write_run_memory(namespace='unit-test', topic='medical llm diagnosis', language='en', report='This run focuses on medical diagnosis and clinical reliability.', queries=['medical llm diagnosis survey', 'medical llm diagnosis benchmark'], reference_titles=['Paper A', 'Paper B'], evidence_count=6, grounded_ratio=1.0)
      6. Assert 语句
    """


    storage = Path("data/test_memory_manager.jsonl")
    if storage.exists():
        storage.unlink()
    manager = MemoryManager(str(storage))

    written = manager.write_run_memory(
        namespace="unit-test",
        topic="medical llm diagnosis",
        language="en",
        report="This run focuses on medical diagnosis and clinical reliability.",
        queries=["medical llm diagnosis survey", "medical llm diagnosis benchmark"],
        reference_titles=["Paper A", "Paper B"],
        evidence_count=6,
        grounded_ratio=1.0,
    )
    assert written == 1

    recalled, hints = manager.recall(
        topic="medical llm diagnosis",
        language="en",
        namespace="unit-test",
        limit=5,
        min_score=0.2,
        query_hint_limit=4,
    )
    assert len(recalled) >= 1
    assert len(hints) >= 1
    assert recalled[0].namespace == "unit-test"

    stats = manager.stats(namespace="unit-test")
    assert stats["totalMemories"] >= 1
    assert stats["totalTopics"] >= 1

    if storage.exists():
        storage.unlink()


def test_orchestrator_memory_recall_write(monkeypatch, tmp_path: Path) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
      - tmp_path: Path，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：storage_path <- tmp_path / 'memory_runs.jsonl'
      3. 表达式执行：monkeypatch.setenv('MEMORY_ENABLED', 'true')
      4. 表达式执行：monkeypatch.setenv('MEMORY_STORAGE_PATH', str(storage_path))
      5. 表达式执行：get_settings.cache_clear()
      6. 变量赋值：orchestrator <- AgentOrchestrator()
    """


    storage_path = tmp_path / "memory_runs.jsonl"
    monkeypatch.setenv("MEMORY_ENABLED", "true")
    monkeypatch.setenv("MEMORY_STORAGE_PATH", str(storage_path))
    get_settings.cache_clear()

    orchestrator = AgentOrchestrator()
    payload1 = GenerateRequest(
        taskId="memory-run-001",
        topic="medical llm diagnosis applications",
        language="en",
        maxReferences=10,
        searchDepth=8,
        useExternalKnowledge=False,
        useMemory=True,
        writeMemory=True,
        memoryNamespace="memory-test",
    )
    response1 = orchestrator.run(payload1)
    assert response1.status == "success"
    assert response1.memory is not None
    assert response1.memory.enabled is True
    assert response1.memory.writtenCount >= 1
    assert response1.runTrace is not None
    tools1 = [step.tool for step in response1.runTrace.steps]
    assert "recall_memory" in tools1
    assert "merge_memory_queries" in tools1
    assert "write_memory" in tools1

    payload2 = payload1.model_copy(update={"taskId": "memory-run-002"})
    response2 = orchestrator.run(payload2)
    assert response2.status == "success"
    assert response2.memory is not None
    assert response2.memory.recalledCount >= 1
    assert response2.memory.queryHintCount >= 1
