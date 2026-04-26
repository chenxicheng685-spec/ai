"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_skill_registry_register_execute_and_as_tool_handler
  - test_skill_registry_unknown_and_wrapped_errors
  - test_default_skill_registry_contains_required_core_skills
  - test_default_skill_registry_can_register_agent_generate_skill
"""


import pytest

from app.schemas.generate import ReferenceItem
from app.skills.base import SkillDescriptor
from app.skills.factory import build_default_skill_registry
from app.skills.registry import SkillExecutionError, SkillRegistry


def test_skill_registry_register_execute_and_as_tool_handler() -> None:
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
      2. 变量赋值：registry <- SkillRegistry()
      3. 表达式执行：registry.register(SkillDescriptor(name='math.add_one', description='Add one to integer.', input_keys=('value',)), lambda value: value + 1)
      4. Assert 语句
      5. Assert 语句
      6. 变量赋值：tool_handler <- registry.as_tool_handler('math.add_one')
    """


    registry = SkillRegistry()
    registry.register(
        SkillDescriptor(
            name="math.add_one",
            description="Add one to integer.",
            input_keys=("value",),
        ),
        lambda value: value + 1,
    )

    assert registry.has("math.add_one")
    assert registry.execute("math.add_one", {"value": 4}) == 5

    tool_handler = registry.as_tool_handler("math.add_one")
    assert tool_handler(value=8) == 9


def test_skill_registry_unknown_and_wrapped_errors() -> None:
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
      2. 变量赋值：registry <- SkillRegistry()
      3. 表达式执行：registry.register(SkillDescriptor(name='boom', description='raise'), lambda: 1 / 0)
      4. 上下文管理：with 资源上下文执行
      5. 上下文管理：with 资源上下文执行
    """


    registry = SkillRegistry()
    registry.register(
        SkillDescriptor(name="boom", description="raise"),
        lambda: 1 / 0,
    )

    with pytest.raises(ValueError):
        registry.execute("missing.skill", {})

    with pytest.raises(SkillExecutionError):
        registry.execute("boom", {})


def test_default_skill_registry_contains_required_core_skills() -> None:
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
      2. 变量赋值：registry <- build_default_skill_registry()
      3. 变量赋值：names <- {item.name for item in registry.list_descriptors()}
      4. Assert 语句
      5. Assert 语句
      6. Assert 语句
    """


    registry = build_default_skill_registry()
    names = {item.name for item in registry.list_descriptors()}

    assert "plan.query_decomposition" in names
    assert "retrieve.search_literature" in names
    assert "rank.dedup_references" in names
    assert "rank.rerank_candidates" in names
    assert "fetch.reference_content" in names
    assert "quality.output_gate" in names
    assert "compose.write_report" in names
    assert "validate.grounding_hard_gate" in names
    assert "validate.references" in names

    validation = registry.execute(
        "validate.references",
        {
            "references": [
                ReferenceItem(
                    title="Paper A",
                    url="https://example.org/paper-a",
                    doi=None,
                    year=2024,
                    source="mock",
                )
            ]
        },
    )
    assert validation.totalReferences == 1
    assert validation.validUrlCount == 1


def test_default_skill_registry_can_register_agent_generate_skill() -> None:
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
      2. FunctionDef 语句
      3. 变量赋值：registry <- build_default_skill_registry(agent_runner=_fake_agent_runner)
      4. 变量赋值：names <- {item.name for item in registry.list_descriptors()}
      5. Assert 语句
      6. 变量赋值：result <- registry.execute('agent.generate_report', {'taskId': 'skill-agent-001', 'topic': 'medical llm diagnosis', 'language': 'en', 'maxReferences': 8, 'searchDepth': 6, 'useExternalKnowledge': False})
    """


    def _fake_agent_runner(payload):
        return {
            "taskId": payload.taskId,
            "status": "success",
            "report": "# Mock",
        }

    registry = build_default_skill_registry(agent_runner=_fake_agent_runner)
    names = {item.name for item in registry.list_descriptors()}
    assert "agent.generate_report" in names

    result = registry.execute(
        "agent.generate_report",
        {
            "taskId": "skill-agent-001",
            "topic": "medical llm diagnosis",
            "language": "en",
            "maxReferences": 8,
            "searchDepth": 6,
            "useExternalKnowledge": False,
        },
    )
    assert result["taskId"] == "skill-agent-001"
    assert result["status"] == "success"
