# 第14章：Tests（测试与验收）（函数级源码说明书）

## 本章目标
用测试函数反向理解系统行为与预期。

## 本章覆盖文件
- `tests/conftest.py`
- `tests/test_agent_strategy_loop.py`
- `tests/test_decision_engine.py`
- `tests/test_evidence_reranker.py`
- `tests/test_generate.py`
- `tests/test_grounding_guard.py`
- `tests/test_health.py`
- `tests/test_hybrid_ranker.py`
- `tests/test_kb_api.py`
- `tests/test_kb_store.py`
- `tests/test_mcp_api.py`
- `tests/test_memory_api.py`
- `tests/test_memory_module.py`
- `tests/test_planner.py`
- `tests/test_quality_filters.py`
- `tests/test_quality_gate.py`
- `tests/test_rag_components.py`
- `tests/test_reference_validator.py`
- `tests/test_regression_suite.py`
- `tests/test_retrieval_eval_suite.py`
- `tests/test_retrieval_reranker.py`
- `tests/test_search_tool.py`
- `tests/test_skill_registry_layer.py`
- `tests/test_tool_registry.py`
- `tests/test_tools_api.py`
- `tests/test_vector_multi_query.py`
- `tests/test_write_tool_grounding.py`

## 逐文件源码讲解

### 文件 `tests/conftest.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `os`
- `pytest`
- `app.core.config -> get_settings`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `isolate_test_env`

**定义位置** `tests/conftest.py:15`

**函数签名**
```python
def isolate_test_env(monkeypatch: pytest.MonkeyPatch)
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `pytest.MonkeyPatch` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数无显式返回值（默认返回 `None`）。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('VECTOR_RETRIEVAL_ENABLED', 'false')`。
- 2. 执行表达式：`monkeypatch.setenv('RETRIEVAL_MODE', 'lexical')`。
- 3. 执行表达式：`monkeypatch.setenv('SEARCH_MODE', 'mock')`。
- 4. 执行表达式：`monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')`。
- 5. 执行表达式：`get_settings.cache_clear()`。
- 6. 执行表达式：`(yield)`。
- 7. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`, `fixture`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def isolate_test_env(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("VECTOR_RETRIEVAL_ENABLED", "false")
    monkeypatch.setenv("RETRIEVAL_MODE", "lexical")
    monkeypatch.setenv("SEARCH_MODE", "mock")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 执行表达式：`os.environ.setdefault('VECTOR_RETRIEVAL_ENABLED', 'false')`。
- 2. 执行表达式：`os.environ.setdefault('RETRIEVAL_MODE', 'lexical')`。
- 3. 执行表达式：`os.environ.setdefault('SEARCH_MODE', 'mock')`。
- 4. 执行表达式：`os.environ.setdefault('SEARCH_FALLBACK_TO_MOCK', 'true')`。
- 5. 执行表达式：`get_settings.cache_clear()`。

**模块级源码片段**
```python
import os

import pytest

from app.core.config import get_settings

os.environ.setdefault("VECTOR_RETRIEVAL_ENABLED", "false")
os.environ.setdefault("RETRIEVAL_MODE", "lexical")
os.environ.setdefault("SEARCH_MODE", "mock")
os.environ.setdefault("SEARCH_FALLBACK_TO_MOCK", "true")
get_settings.cache_clear()


@pytest.fixture(autouse=True)
def isolate_test_env(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("VECTOR_RETRIEVAL_ENABLED", "false")
    monkeypatch.setenv("RETRIEVAL_MODE", "lexical")
    monkeypatch.setenv("SEARCH_MODE", "mock")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_agent_strategy_loop.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.orchestrator.pipeline -> AgentOrchestrator`
- `app.schemas.generate -> GenerateRequest`

**结构概览**
- 顶层函数数量：`3`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_build_payload`

**定义位置** `tests/test_agent_strategy_loop.py:5`

**函数签名**
```python
def _build_payload(task_id: str) -> GenerateRequest
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `task_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`GenerateRequest`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return GenerateRequest(taskId=task_id, topic='大语言模型在医疗诊断中的应用', language='zh', maxReferences=10, searchDepth=8, useExternalKnowledge=False)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`GenerateRequest`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_payload(task_id: str) -> GenerateRequest:
    return GenerateRequest(
        taskId=task_id,
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        maxReferences=10,
        searchDepth=8,
        useExternalKnowledge=False,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_agent_state_transitions_in_trace`

**定义位置** `tests/test_agent_strategy_loop.py:16`

**函数签名**
```python
def test_agent_state_transitions_in_trace() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`orchestrator = AgentOrchestrator()`。
- 2. 赋值：`response = orchestrator.run(_build_payload('state-machine-001'))`。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 赋值：`tools = [step.tool for step in response.runTrace.steps]`。
- 10. 执行 `Assert` 语句。
- 11. 赋值：`state_steps = [step for step in response.runTrace.steps if step.tool == 'agent_state']`。
- 12. 执行 `Assert` 语句。

**关键局部变量**
- `orchestrator`、`response`、`state_steps`、`tools`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`AgentOrchestrator`, `_build_payload`, `len`, `run`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_agent_state_transitions_in_trace() -> None:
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_fetch_stage_retry_recovery_fallback`

**定义位置** `tests/test_agent_strategy_loop.py:32`

**函数签名**
```python
def test_fetch_stage_retry_recovery_fallback(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`orchestrator = AgentOrchestrator()`。
- 2. 定义内部函数：`_always_fail_fetch`（延迟到调用时执行）。
- 3. 执行表达式：`orchestrator.registry.register('fetch_content', _always_fail_fetch)`。
- 4. 赋值：`response = orchestrator.run(_build_payload('state-machine-002'))`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 赋值：`tools = [step.tool for step in response.runTrace.steps]`。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 赋值：`fetch_steps = [step for step in response.runTrace.steps if step.tool == 'fetch_content']`。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。

**关键局部变量**
- `fetch_steps`、`orchestrator`、`response`、`tools`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`AgentOrchestrator`, `RuntimeError`, `_build_payload`, `any`, `get`, `len`, `register`, `run`。
- 可能抛出异常（源码中显式 `raise`）：`RuntimeError`。

**源码片段（真实代码）**
```python
def test_fetch_stage_retry_recovery_fallback(monkeypatch) -> None:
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_decision_engine.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.core.config -> get_settings`
- `app.orchestrator.decision -> ReactDecisionEngine`

**结构概览**
- 顶层函数数量：`7`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_reset_settings_cache`

**定义位置** `tests/test_decision_engine.py:5`

**函数签名**
```python
def _reset_settings_cache() -> None
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _reset_settings_cache() -> None:
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_decision_engine_rule_refine_queries`

**定义位置** `tests/test_decision_engine.py:9`

**函数签名**
```python
def test_decision_engine_rule_refine_queries(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('REACT_DECIDER_MODE', 'rule')`。
- 2. 执行表达式：`_reset_settings_cache()`。
- 3. 赋值：`engine = ReactDecisionEngine()`。
- 4. 赋值：`result = engine.decide_next_step(topic='大语言模型在医疗诊断中的应用', language='zh', current_queries=['大语言模型在医疗诊断中的应用 综述'], iteration=1, max_iterations=2, targ...`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `engine`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ReactDecisionEngine`, `_reset_settings_cache`, `decide_next_step`, `len`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_decision_engine_rule_refine_queries(monkeypatch) -> None:
    monkeypatch.setenv("REACT_DECIDER_MODE", "rule")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        current_queries=["大语言模型在医疗诊断中的应用 综述"],
        iteration=1,
        max_iterations=2,
        target_references=8,
        current_references=5,
        deficit=3,
        top_titles=["Large Language Models for Clinical Decision Support"],
        current_search_depth=8,
        source_distribution={"arxiv": 3, "mock": 2},
        relevance_ratio=0.7,
        grounding_signal=0.6,
    )
    assert result.decision == "refine"
    assert result.action == "refine_queries"
    assert result.source == "rule"
    assert len(result.refined_queries) >= 1
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_decision_engine_rule_expand_depth`

**定义位置** `tests/test_decision_engine.py:36`

**函数签名**
```python
def test_decision_engine_rule_expand_depth(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('REACT_DECIDER_MODE', 'rule')`。
- 2. 执行表达式：`monkeypatch.setenv('REACT_MAX_SEARCH_DEPTH', '16')`。
- 3. 执行表达式：`monkeypatch.setenv('REACT_DEPTH_STEP', '4')`。
- 4. 执行表达式：`_reset_settings_cache()`。
- 5. 赋值：`engine = ReactDecisionEngine()`。
- 6. 赋值：`result = engine.decide_next_step(topic='multimodal llm in medicine', language='en', current_queries=['multimodal llm in medicine review'], iterati...`。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `engine`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ReactDecisionEngine`, `_reset_settings_cache`, `decide_next_step`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_decision_engine_rule_expand_depth(monkeypatch) -> None:
    monkeypatch.setenv("REACT_DECIDER_MODE", "rule")
    monkeypatch.setenv("REACT_MAX_SEARCH_DEPTH", "16")
    monkeypatch.setenv("REACT_DEPTH_STEP", "4")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="multimodal llm in medicine",
        language="en",
        current_queries=["multimodal llm in medicine review"],
        iteration=1,
        max_iterations=3,
        target_references=10,
        current_references=3,
        deficit=7,
        top_titles=["Multimodal LLMs in Medical Imaging"],
        current_search_depth=8,
        source_distribution={"arxiv": 2, "mock": 1},
        relevance_ratio=0.5,
        grounding_signal=0.4,
    )
    assert result.action == "expand_depth"
    assert result.next_search_depth == 12
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_decision_engine_rule_rebalance_sources`

**定义位置** `tests/test_decision_engine.py:63`

**函数签名**
```python
def test_decision_engine_rule_rebalance_sources(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('REACT_DECIDER_MODE', 'rule')`。
- 2. 执行表达式：`monkeypatch.setenv('REACT_MOCK_SOURCE_THRESHOLD', '0.6')`。
- 3. 执行表达式：`_reset_settings_cache()`。
- 4. 赋值：`engine = ReactDecisionEngine()`。
- 5. 赋值：`result = engine.decide_next_step(topic='大语言模型在医疗诊断中的应用', language='zh', current_queries=['大语言模型在医疗诊断中的应用 综述'], iteration=1, max_iterations=3, targ...`。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `engine`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ReactDecisionEngine`, `_reset_settings_cache`, `any`, `decide_next_step`, `lower`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_decision_engine_rule_rebalance_sources(monkeypatch) -> None:
    monkeypatch.setenv("REACT_DECIDER_MODE", "rule")
    monkeypatch.setenv("REACT_MOCK_SOURCE_THRESHOLD", "0.6")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        current_queries=["大语言模型在医疗诊断中的应用 综述"],
        iteration=1,
        max_iterations=3,
        target_references=8,
        current_references=6,
        deficit=2,
        top_titles=["Some mock title"],
        current_search_depth=8,
        source_distribution={"mock": 7, "arxiv": 1},
        relevance_ratio=0.65,
        grounding_signal=0.6,
    )
    assert result.action == "rebalance_sources"
    assert any("arxiv" in query.lower() for query in result.refined_queries)
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_decision_engine_auto_without_key_falls_back_to_rule`

**定义位置** `tests/test_decision_engine.py:89`

**函数签名**
```python
def test_decision_engine_auto_without_key_falls_back_to_rule(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('REACT_DECIDER_MODE', 'auto')`。
- 2. 执行表达式：`monkeypatch.setenv('QWEN_API_KEY', '')`。
- 3. 执行表达式：`_reset_settings_cache()`。
- 4. 赋值：`engine = ReactDecisionEngine()`。
- 5. 赋值：`result = engine.decide_next_step(topic='Multimodal LLM for robotics', language='en', current_queries=['Multimodal LLM for robotics survey'], itera...`。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `engine`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ReactDecisionEngine`, `_reset_settings_cache`, `decide_next_step`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_decision_engine_auto_without_key_falls_back_to_rule(monkeypatch) -> None:
    monkeypatch.setenv("REACT_DECIDER_MODE", "auto")
    monkeypatch.setenv("QWEN_API_KEY", "")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="Multimodal LLM for robotics",
        language="en",
        current_queries=["Multimodal LLM for robotics survey"],
        iteration=1,
        max_iterations=2,
        target_references=8,
        current_references=4,
        deficit=4,
        top_titles=["Multimodal LLM for Robotics: Task Planning and Control"],
        current_search_depth=8,
        source_distribution={"arxiv": 3, "mock": 1},
        relevance_ratio=0.5,
        grounding_signal=0.4,
    )
    assert result.source == "rule"
    assert result.decision in {"refine", "stop"}
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_decision_engine_qwen_mode_without_key_marks_fallback`

**定义位置** `tests/test_decision_engine.py:115`

**函数签名**
```python
def test_decision_engine_qwen_mode_without_key_marks_fallback(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('REACT_DECIDER_MODE', 'qwen')`。
- 2. 执行表达式：`monkeypatch.setenv('QWEN_API_KEY', '')`。
- 3. 执行表达式：`_reset_settings_cache()`。
- 4. 赋值：`engine = ReactDecisionEngine()`。
- 5. 赋值：`result = engine.decide_next_step(topic='大语言模型在医疗诊断中的应用', language='zh', current_queries=['大语言模型在医疗诊断中的应用 综述'], iteration=1, max_iterations=2, targ...`。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `engine`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ReactDecisionEngine`, `_reset_settings_cache`, `decide_next_step`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_decision_engine_qwen_mode_without_key_marks_fallback(monkeypatch) -> None:
    monkeypatch.setenv("REACT_DECIDER_MODE", "qwen")
    monkeypatch.setenv("QWEN_API_KEY", "")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        current_queries=["大语言模型在医疗诊断中的应用 综述"],
        iteration=1,
        max_iterations=2,
        target_references=10,
        current_references=10,
        deficit=0,
        top_titles=["PediatricsGPT"],
        current_search_depth=8,
        source_distribution={"arxiv": 5, "mock": 5},
        relevance_ratio=0.9,
        grounding_signal=0.9,
    )
    assert result.source == "rule_fallback"
    assert "missing_api_key" in result.reason
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_decision_engine_rule_evidence_strategy_degrades_when_low_quality`

**定义位置** `tests/test_decision_engine.py:141`

**函数签名**
```python
def test_decision_engine_rule_evidence_strategy_degrades_when_low_quality(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('REACT_DECIDER_MODE', 'rule')`。
- 2. 执行表达式：`monkeypatch.setenv('REACT_EVIDENCE_LOW_SCORE_THRESHOLD', '0.3')`。
- 3. 执行表达式：`_reset_settings_cache()`。
- 4. 赋值：`engine = ReactDecisionEngine()`。
- 5. 赋值：`result = engine.decide_evidence_strategy(topic='medical llm diagnosis', query='medical llm diagnosis', iteration=1, retrieval_mode='hybrid', lexic...`。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `engine`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ReactDecisionEngine`, `_reset_settings_cache`, `decide_evidence_strategy`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_decision_engine_rule_evidence_strategy_degrades_when_low_quality(monkeypatch) -> None:
    monkeypatch.setenv("REACT_DECIDER_MODE", "rule")
    monkeypatch.setenv("REACT_EVIDENCE_LOW_SCORE_THRESHOLD", "0.3")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_evidence_strategy(
        topic="medical llm diagnosis",
        query="medical llm diagnosis",
        iteration=1,
        retrieval_mode="hybrid",
        lexical_count=6,
        vector_count=6,
        merged_count=6,
        avg_score=0.15,
        source_distribution={"mock": 4, "arxiv": 2},
        relevance_ratio=0.3,
    )
    assert result.action == "degrade_to_lexical"
    assert result.source == "rule"
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_evidence_reranker.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.core.config -> get_settings`
- `app.schemas.generate -> EvidenceItem`
- `app.services.evidence_reranker -> EvidenceReranker`

**结构概览**
- 顶层函数数量：`5`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_reset_settings`

**定义位置** `tests/test_evidence_reranker.py:6`

**函数签名**
```python
def _reset_settings() -> None
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _reset_settings() -> None:
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_evidence`

**定义位置** `tests/test_evidence_reranker.py:10`

**函数签名**
```python
def _evidence(*, chunk_id: str, title: str, snippet: str, score: float, source: str, year: int | None = 2024, paper_id: str | None = None) -> EvidenceItem
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `chunk_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `snippet` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `year` | `int | None` | `2024` | 普通参数，具体语义请结合调用上下文理解。 |
| `paper_id` | `str | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`EvidenceItem`。

**执行流程（按源码顺序）**
- 1. 赋值：`pid = paper_id or f'p-{chunk_id}'`。
- 2. 返回结果：`return EvidenceItem(chunkId=chunk_id, paperId=pid, title=title, url=f'https://example.org/{chunk_id}', doi=None, year=year, source=source, query...`。

**关键局部变量**
- `pid`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`EvidenceItem`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _evidence(
    *,
    chunk_id: str,
    title: str,
    snippet: str,
    score: float,
    source: str,
    year: int | None = 2024,
    paper_id: str | None = None,
) -> EvidenceItem:
    pid = paper_id or f"p-{chunk_id}"
    return EvidenceItem(
        chunkId=chunk_id,
        paperId=pid,
        title=title,
        url=f"https://example.org/{chunk_id}",
        doi=None,
        year=year,
        source=source,
        query="medical llm diagnosis",
        score=score,
        snippet=snippet,
        retrievalMethod="hybrid",
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_evidence_reranker_boosts_query_topic_match`

**定义位置** `tests/test_evidence_reranker.py:36`

**函数签名**
```python
def test_evidence_reranker_boosts_query_topic_match(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('RAG_TOP_K', '4')`。
- 2. 执行表达式：`monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '2')`。
- 3. 执行表达式：`monkeypatch.setenv('EVIDENCE_RERANK_ENABLED', 'true')`。
- 4. 执行表达式：`_reset_settings()`。
- 5. 赋值：`reranker = EvidenceReranker()`。
- 6. 赋值：`topic = '大语言模型在医疗诊断中的应用'`。
- 7. 赋值：`evidence = [_evidence(chunk_id='c-unrelated', title='A Survey of AIOps in the Era of Large Language Models', snippet='IT operations, observability, ...`。
- 8. 赋值：`ranked = reranker.rerank(topic=topic, query=topic, evidence=evidence)`。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。

**关键局部变量**
- `evidence`、`ranked`、`reranker`、`topic`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`EvidenceReranker`, `_evidence`, `_reset_settings`, `rerank`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_evidence_reranker_boosts_query_topic_match(monkeypatch) -> None:
    monkeypatch.setenv("RAG_TOP_K", "4")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "2")
    monkeypatch.setenv("EVIDENCE_RERANK_ENABLED", "true")
    _reset_settings()

    reranker = EvidenceReranker()
    topic = "大语言模型在医疗诊断中的应用"
    evidence = [
        _evidence(
            chunk_id="c-unrelated",
            title="A Survey of AIOps in the Era of Large Language Models",
            snippet="IT operations, observability, and incident routing.",
            score=0.95,
            source="mock",
        ),
        _evidence(
            chunk_id="c-related",
            title="Large Language Models for Clinical Decision Support",
            snippet="medical diagnosis and clinical workflow evidence.",
            score=0.65,
            source="arxiv",
        ),
    ]
    ranked = reranker.rerank(topic=topic, query=topic, evidence=evidence)

    assert ranked[0].chunkId == "c-related"
    assert ranked[0].score > ranked[1].score
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_evidence_reranker_respects_per_paper_limit`

**定义位置** `tests/test_evidence_reranker.py:66`

**函数签名**
```python
def test_evidence_reranker_respects_per_paper_limit(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('RAG_TOP_K', '3')`。
- 2. 执行表达式：`monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '1')`。
- 3. 执行表达式：`monkeypatch.setenv('EVIDENCE_RERANK_ENABLED', 'true')`。
- 4. 执行表达式：`_reset_settings()`。
- 5. 赋值：`reranker = EvidenceReranker()`。
- 6. 赋值：`topic = 'medical llm diagnosis'`。
- 7. 赋值：`evidence = [_evidence(chunk_id='c1', paper_id='paper-a', title='Medical LLM A', snippet='medical diagnosis', score=0.9, source='arxiv'), _evidence(c...`。
- 8. 赋值：`ranked = reranker.rerank(topic=topic, query=topic, evidence=evidence)`。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。

**关键局部变量**
- `evidence`、`ranked`、`reranker`、`topic`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`EvidenceReranker`, `_evidence`, `_reset_settings`, `len`, `rerank`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_evidence_reranker_respects_per_paper_limit(monkeypatch) -> None:
    monkeypatch.setenv("RAG_TOP_K", "3")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "1")
    monkeypatch.setenv("EVIDENCE_RERANK_ENABLED", "true")
    _reset_settings()

    reranker = EvidenceReranker()
    topic = "medical llm diagnosis"
    evidence = [
        _evidence(
            chunk_id="c1",
            paper_id="paper-a",
            title="Medical LLM A",
            snippet="medical diagnosis",
            score=0.9,
            source="arxiv",
        ),
        _evidence(
            chunk_id="c2",
            paper_id="paper-a",
            title="Medical LLM A",
            snippet="medical diagnosis",
            score=0.85,
            source="arxiv",
        ),
        _evidence(
            chunk_id="c3",
            paper_id="paper-b",
            title="Medical LLM B",
            snippet="medical diagnosis",
            score=0.8,
            source="arxiv",
        ),
    ]
    ranked = reranker.rerank(topic=topic, query=topic, evidence=evidence)

    assert len(ranked) == 2
    assert len({item.paperId for item in ranked}) == 2
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_evidence_reranker_can_be_disabled`

**定义位置** `tests/test_evidence_reranker.py:106`

**函数签名**
```python
def test_evidence_reranker_can_be_disabled(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('EVIDENCE_RERANK_ENABLED', 'false')`。
- 2. 执行表达式：`monkeypatch.setenv('RAG_TOP_K', '2')`。
- 3. 执行表达式：`_reset_settings()`。
- 4. 赋值：`reranker = EvidenceReranker()`。
- 5. 赋值：`topic = 'medical llm diagnosis'`。
- 6. 赋值：`evidence = [_evidence(chunk_id='c1', title='A', snippet='x', score=0.7, source='mock'), _evidence(chunk_id='c2', title='B', snippet='y', score=0.6, ...`。
- 7. 赋值：`ranked = reranker.rerank(topic=topic, query=topic, evidence=evidence)`。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `evidence`、`ranked`、`reranker`、`topic`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`EvidenceReranker`, `_evidence`, `_reset_settings`, `rerank`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_evidence_reranker_can_be_disabled(monkeypatch) -> None:
    monkeypatch.setenv("EVIDENCE_RERANK_ENABLED", "false")
    monkeypatch.setenv("RAG_TOP_K", "2")
    _reset_settings()

    reranker = EvidenceReranker()
    topic = "medical llm diagnosis"
    evidence = [
        _evidence(
            chunk_id="c1",
            title="A",
            snippet="x",
            score=0.7,
            source="mock",
        ),
        _evidence(
            chunk_id="c2",
            title="B",
            snippet="y",
            score=0.6,
            source="arxiv",
        ),
        _evidence(
            chunk_id="c3",
            title="C",
            snippet="z",
            score=0.5,
            source="arxiv",
        ),
    ]

    ranked = reranker.rerank(topic=topic, query=topic, evidence=evidence)
    assert [item.chunkId for item in ranked] == ["c1", "c2"]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_generate.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `fastapi.testclient -> TestClient`
- `app.main -> app`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_generate_smoke`

**定义位置** `tests/test_generate.py:6`

**函数签名**
```python
def test_generate_smoke() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`client = TestClient(app)`。
- 2. 赋值：`payload = {'taskId': 'task-smoke-001', 'topic': '大语言模型在医疗诊断中的应用', 'language': 'zh', 'maxReferences': 10, 'searchDepth': 8}`。
- 3. 赋值：`response = client.post('/generate', json=payload)`。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 赋值：`body = response.json()`。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。
- 13. 执行 `Assert` 语句。
- 14. 执行 `Assert` 语句。
- 15. 执行 `Assert` 语句。
- 16. 执行 `Assert` 语句。
- 17. 执行 `Assert` 语句。
- 18. 执行 `Assert` 语句。
- 19. 执行 `Assert` 语句。
- 20. 执行 `Assert` 语句。
- 21. 执行 `Assert` 语句。
- 22. 执行 `Assert` 语句。
- 23. 执行 `Assert` 语句。
- 24. 执行 `Assert` 语句。
- 25. 执行 `Assert` 语句。
- 26. 执行 `Assert` 语句。
- 27. 执行 `Assert` 语句。
- 28. 执行 `Assert` 语句。
- 29. 执行 `Assert` 语句。
- 30. 执行 `Assert` 语句。
- 31. 执行 `Assert` 语句。
- 32. 执行 `Assert` 语句。
- 33. 执行 `Assert` 语句。
- 34. 执行 `Assert` 语句。
- 35. 执行 `Assert` 语句。
- 36. 执行 `Assert` 语句。
- 37. 执行 `Assert` 语句。
- 38. 执行 `Assert` 语句。
- 39. 执行 `Assert` 语句。
- 40. 赋值：`tools = [step['tool'] for step in body['runTrace']['steps']]`。
- 41. 执行 `Assert` 语句。
- 42. 执行 `Assert` 语句。
- 43. 执行 `Assert` 语句。
- 44. 执行 `Assert` 语句。
- 45. 执行 `Assert` 语句。
- 46. 执行 `Assert` 语句。
- 47. 执行 `Assert` 语句。
- 48. 执行 `Assert` 语句。
- 49. 执行 `Assert` 语句。
- 50. 执行 `Assert` 语句。
- 51. 执行 `Assert` 语句。
- 52. 执行 `Assert` 语句。
- 53. 执行 `Assert` 语句。
- 54. 执行 `Assert` 语句。
- 55. 执行 `Assert` 语句。
- 56. 赋值：`fetch_steps = [s for s in body['runTrace']['steps'] if s['tool'] == 'fetch_content']`。
- 57. 执行 `Assert` 语句。
- 58. 执行 `Assert` 语句。
- 59. 条件分支：`if 'persist_chunks' in tools`，真分支 2 条语句，假分支 0 条语句。
- 60. 条件分支：`if 'load_external_chunks' in tools`，真分支 2 条语句，假分支 0 条语句。
- 61. 条件分支：`if 'embed_chunks' in tools`，真分支 2 条语句，假分支 0 条语句。
- 62. 条件分支：`if 'vector_search' in tools`，真分支 3 条语句，假分支 0 条语句。
- 63. 条件分支：`if 'react_decide_next_step' in tools`，真分支 2 条语句，假分支 0 条语句。
- 64. 执行 `Assert` 语句。
- 65. 赋值：`used_evidence_ids = {evidence_id for item in body['claimEvidenceMap'] for evidence_id in item['evidenceIds']}`。
- 66. 赋值：`used_titles = {item['title'] for item in body['evidence'] if item['chunkId'] in used_evidence_ids}`。
- 67. 赋值：`reference_titles = {item['title'] for item in body['references']}`。
- 68. 执行 `Assert` 语句。
- 69. 执行 `Assert` 语句。
- 70. 执行 `Assert` 语句。
- 71. 执行 `Assert` 语句。

**关键局部变量**
- `body`、`client`、`decider_steps`、`embed_steps`、`fetch_steps`、`load_steps`、`payload`、`persist_steps`、`reference_titles`、`response`、`tools`、`used_evidence_ids`、`used_titles`、`vector_steps`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`TestClient`, `all`, `get`, `isinstance`, `json`, `len`, `lower`, `post`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_generate_smoke() -> None:
    client = TestClient(app)
    payload = {
        "taskId": "task-smoke-001",
        "topic": "大语言模型在医疗诊断中的应用",
        "language": "zh",
        "maxReferences": 10,
        "searchDepth": 8,
    }

    response = client.post("/generate", json=payload)
    assert response.status_code == 200
    assert "application/json" in response.headers.get("content-type", "")
    assert "charset=utf-8" in response.headers.get("content-type", "").lower()
    body = response.json()
    assert body["taskId"] == payload["taskId"]
    assert body["status"] == "success"
    assert body["referenceCount"] >= 1
    assert "## 参考文献" in body["report"]
    assert body["referenceValidation"]["totalReferences"] == body["referenceCount"]
    assert body["referenceValidation"]["invalidReferenceCount"] == 0
    assert "evidence" in body
    assert isinstance(body["evidence"], list)
    assert len(body["evidence"]) >= 1
    assert "claimEvidenceMap" in body
    assert isinstance(body["claimEvidenceMap"], list)
    assert len(body["claimEvidenceMap"]) >= 1
    assert all(len(item["evidenceIds"]) >= 1 for item in body["claimEvidenceMap"])
    assert all(item["spanStart"] is not None and item["spanEnd"] is not None for item in body["claimEvidenceMap"])
    assert all(item["lineNumber"] is not None for item in body["claimEvidenceMap"])
    assert all(
        body["report"][item["spanStart"] : item["spanEnd"]] == item["claimText"]
        for item in body["claimEvidenceMap"]
    )
    assert "groundingValidation" in body
    assert body["groundingValidation"]["claimsTotal"] == body["groundingValidation"]["groundedClaims"]
    assert body["groundingValidation"]["ungroundedClaims"] == 0
    assert body["groundingValidation"]["groundedRatio"] > 0
    assert "strategyAudit" in body
    assert body["strategyAudit"]["deciderMode"] in {"rule", "qwen", "auto"}
    assert body["strategyAudit"]["retrievalIterations"] >= 1
    assert len(body["strategyAudit"]["retrieval"]) >= 1
    assert len(body["strategyAudit"]["evidence"]) >= 1
    assert all(item["stage"] == "retrieval" for item in body["strategyAudit"]["retrieval"])
    assert all(item["stage"] == "evidence" for item in body["strategyAudit"]["evidence"])
... # 省略 37 行 ...
    # Decider step is optional when coverage is already sufficient in the first loop.
    if "react_decide_next_step" in tools:
        decider_steps = [s for s in body["runTrace"]["steps"] if s["tool"] == "react_decide_next_step"]
        assert all(step["status"] == "success" for step in decider_steps)
    assert "write_report" in tools
    used_evidence_ids = {
        evidence_id
        for item in body["claimEvidenceMap"]
        for evidence_id in item["evidenceIds"]
    }
    used_titles = {
        item["title"]
        for item in body["evidence"]
        if item["chunkId"] in used_evidence_ids
    }
    reference_titles = {item["title"] for item in body["references"]}
    assert reference_titles == used_titles
    assert all(step["status"] == "success" for step in body["runTrace"]["steps"])
    assert all("state" in step for step in body["runTrace"]["steps"])
    assert all(isinstance(step["state"], dict) for step in body["runTrace"]["steps"])
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_grounding_guard.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.schemas.generate -> EvidenceItem`
- `app.services.grounding_guard -> run_grounding_hard_gate`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_evidence`

**定义位置** `tests/test_grounding_guard.py:5`

**函数签名**
```python
def _evidence(chunk_id: str, title: str) -> EvidenceItem
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `chunk_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`EvidenceItem`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return EvidenceItem(chunkId=chunk_id, paperId=f'paper-{chunk_id}', title=title, url=f'https://example.org/{chunk_id}', query='medical llm diagno...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`EvidenceItem`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _evidence(chunk_id: str, title: str) -> EvidenceItem:
    return EvidenceItem(
        chunkId=chunk_id,
        paperId=f"paper-{chunk_id}",
        title=title,
        url=f"https://example.org/{chunk_id}",
        query="medical llm diagnosis",
        score=0.8,
        snippet=f"snippet-{chunk_id}",
        retrievalMethod="hybrid",
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_grounding_hard_gate_pass`

**定义位置** `tests/test_grounding_guard.py:18`

**函数签名**
```python
def test_grounding_hard_gate_pass() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`report = '# Literature Review\n## 2. Current Research Landscape\n- [1] Claim A [E1]\n- [2] Claim B [E2]\n'`。
- 2. 赋值：`evidence = [_evidence('chunk-1', 'Paper A'), _evidence('chunk-2', 'Paper B')]`。
- 3. 赋值：`claim_map = [{'claimId': 'C001', 'claimText': 'Claim A', 'evidenceIds': ['chunk-1']}, {'claimId': 'C002', 'claimText': 'Claim B', 'evidenceIds': ['ch...`。
- 4. 赋值：`result = run_grounding_hard_gate(report=report, claim_evidence_map=claim_map, evidence=evidence)`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `claim_map`、`evidence`、`report`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`_evidence`, `run_grounding_hard_gate`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_grounding_hard_gate_pass() -> None:
    report = (
        "# Literature Review\n"
        "## 2. Current Research Landscape\n"
        "- [1] Claim A [E1]\n"
        "- [2] Claim B [E2]\n"
    )
    evidence = [_evidence("chunk-1", "Paper A"), _evidence("chunk-2", "Paper B")]
    claim_map = [
        {"claimId": "C001", "claimText": "Claim A", "evidenceIds": ["chunk-1"]},
        {"claimId": "C002", "claimText": "Claim B", "evidenceIds": ["chunk-2"]},
    ]

    result = run_grounding_hard_gate(
        report=report,
        claim_evidence_map=claim_map,
        evidence=evidence,
    )
    assert result.hard_pass is True
    assert result.ungrounded_claims == 0
    assert result.invalid_evidence_links == 0
    assert result.evidence_coverage_ratio == 1.0
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_grounding_hard_gate_detects_ungrounded_and_invalid_links`

**定义位置** `tests/test_grounding_guard.py:42`

**函数签名**
```python
def test_grounding_hard_gate_detects_ungrounded_and_invalid_links() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`report = '# Literature Review\n## 2. Current Research Landscape\n- [1] Claim A [E1]\n- [2] Claim B [E2]\n'`。
- 2. 赋值：`evidence = [_evidence('chunk-1', 'Paper A')]`。
- 3. 赋值：`claim_map = [{'claimId': 'C001', 'claimText': 'Claim A', 'evidenceIds': ['chunk-1']}, {'claimId': 'C002', 'claimText': 'Claim B', 'evidenceIds': ['ch...`。
- 4. 赋值：`result = run_grounding_hard_gate(report=report, claim_evidence_map=claim_map, evidence=evidence, min_evidence_coverage_ratio=0.95)`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `claim_map`、`evidence`、`report`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`_evidence`, `any`, `run_grounding_hard_gate`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_grounding_hard_gate_detects_ungrounded_and_invalid_links() -> None:
    report = (
        "# Literature Review\n"
        "## 2. Current Research Landscape\n"
        "- [1] Claim A [E1]\n"
        "- [2] Claim B [E2]\n"
    )
    evidence = [_evidence("chunk-1", "Paper A")]
    claim_map = [
        {"claimId": "C001", "claimText": "Claim A", "evidenceIds": ["chunk-1"]},
        {"claimId": "C002", "claimText": "Claim B", "evidenceIds": ["chunk-2"]},
        {"claimId": "C003", "claimText": "Claim C", "evidenceIds": []},
    ]

    result = run_grounding_hard_gate(
        report=report,
        claim_evidence_map=claim_map,
        evidence=evidence,
        min_evidence_coverage_ratio=0.95,
    )
    assert result.hard_pass is False
    assert result.invalid_evidence_links >= 1
    assert result.ungrounded_claims >= 2
    assert any("invalid_evidence_links" in item for item in result.violations)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_grounding_hard_gate_detects_claim_lines_without_evidence_tags`

**定义位置** `tests/test_grounding_guard.py:68`

**函数签名**
```python
def test_grounding_hard_gate_detects_claim_lines_without_evidence_tags() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`report = '# Literature Review\n## 2. Current Research Landscape\n- [1] Claim A\n'`。
- 2. 赋值：`evidence = [_evidence('chunk-1', 'Paper A')]`。
- 3. 赋值：`claim_map = [{'claimId': 'C001', 'claimText': 'Claim A', 'evidenceIds': ['chunk-1']}]`。
- 4. 赋值：`result = run_grounding_hard_gate(report=report, claim_evidence_map=claim_map, evidence=evidence, require_evidence_tag=True)`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。

**关键局部变量**
- `claim_map`、`evidence`、`report`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`_evidence`, `run_grounding_hard_gate`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_grounding_hard_gate_detects_claim_lines_without_evidence_tags() -> None:
    report = (
        "# Literature Review\n"
        "## 2. Current Research Landscape\n"
        "- [1] Claim A\n"
    )
    evidence = [_evidence("chunk-1", "Paper A")]
    claim_map = [{"claimId": "C001", "claimText": "Claim A", "evidenceIds": ["chunk-1"]}]

    result = run_grounding_hard_gate(
        report=report,
        claim_evidence_map=claim_map,
        evidence=evidence,
        require_evidence_tag=True,
    )
    assert result.hard_pass is False
    assert result.report_claim_lines_without_evidence_tag == 1
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_health.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `fastapi.testclient -> TestClient`
- `app.main -> app`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_health_check`

**定义位置** `tests/test_health.py:6`

**函数签名**
```python
def test_health_check() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`client = TestClient(app)`。
- 2. 赋值：`response = client.get('/health')`。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。
- 6. 赋值：`body = response.json()`。
- 7. 执行 `Assert` 语句。

**关键局部变量**
- `body`、`client`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`TestClient`, `get`, `json`, `lower`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_health_check() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert "application/json" in response.headers.get("content-type", "")
    assert "charset=utf-8" in response.headers.get("content-type", "").lower()
    body = response.json()
    assert body["status"] == "ok"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_hybrid_ranker.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.core.config -> get_settings`
- `app.rag.hybrid_ranker -> HybridRanker`
- `app.schemas.generate -> EvidenceItem`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_evidence`

**定义位置** `tests/test_hybrid_ranker.py:6`

**函数签名**
```python
def _evidence(chunk_id: str, paper_id: str, score: float, method: str) -> EvidenceItem
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `chunk_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `paper_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `method` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`EvidenceItem`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return EvidenceItem(chunkId=chunk_id, paperId=paper_id, title=f'title-{chunk_id}', url=f'https://example.org/{chunk_id}', doi=None, year=2024, s...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`EvidenceItem`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _evidence(chunk_id: str, paper_id: str, score: float, method: str) -> EvidenceItem:
    return EvidenceItem(
        chunkId=chunk_id,
        paperId=paper_id,
        title=f"title-{chunk_id}",
        url=f"https://example.org/{chunk_id}",
        doi=None,
        year=2024,
        source="mock",
        query="medical llm diagnosis",
        score=score,
        snippet=f"snippet-{chunk_id}",
        retrievalMethod=method,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_reset_settings`

**定义位置** `tests/test_hybrid_ranker.py:22`

**函数签名**
```python
def _reset_settings() -> None
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _reset_settings() -> None:
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_hybrid_ranker_lexical_mode`

**定义位置** `tests/test_hybrid_ranker.py:26`

**函数签名**
```python
def test_hybrid_ranker_lexical_mode(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('RETRIEVAL_MODE', 'lexical')`。
- 2. 执行表达式：`monkeypatch.setenv('RAG_TOP_K', '3')`。
- 3. 执行表达式：`monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '1')`。
- 4. 执行表达式：`_reset_settings()`。
- 5. 赋值：`ranker = HybridRanker()`。
- 6. 赋值：`lexical = [_evidence('c1', 'p1', 0.9, 'lexical'), _evidence('c2', 'p1', 0.8, 'lexical'), _evidence('c3', 'p2', 0.7, 'lexical')]`。
- 7. 赋值：`vector = [_evidence('v1', 'p3', 0.95, 'vector')]`。
- 8. 赋值：`merged = ranker.merge(lexical=lexical, vector=vector)`。
- 9. 执行 `Assert` 语句。
- 10. 执行表达式：`_reset_settings()`。

**关键局部变量**
- `lexical`、`merged`、`ranker`、`vector`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`HybridRanker`, `_evidence`, `_reset_settings`, `merge`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_hybrid_ranker_lexical_mode(monkeypatch) -> None:
    monkeypatch.setenv("RETRIEVAL_MODE", "lexical")
    monkeypatch.setenv("RAG_TOP_K", "3")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "1")
    _reset_settings()

    ranker = HybridRanker()
    lexical = [
        _evidence("c1", "p1", 0.9, "lexical"),
        _evidence("c2", "p1", 0.8, "lexical"),
        _evidence("c3", "p2", 0.7, "lexical"),
    ]
    vector = [_evidence("v1", "p3", 0.95, "vector")]

    merged = ranker.merge(lexical=lexical, vector=vector)
    assert [item.chunkId for item in merged] == ["c1", "c3"]
    _reset_settings()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_hybrid_ranker_hybrid_mode_prefers_combined_signal`

**定义位置** `tests/test_hybrid_ranker.py:45`

**函数签名**
```python
def test_hybrid_ranker_hybrid_mode_prefers_combined_signal(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('RETRIEVAL_MODE', 'hybrid')`。
- 2. 执行表达式：`monkeypatch.setenv('HYBRID_ALPHA', '0.6')`。
- 3. 执行表达式：`monkeypatch.setenv('RAG_TOP_K', '5')`。
- 4. 执行表达式：`monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '2')`。
- 5. 执行表达式：`_reset_settings()`。
- 6. 赋值：`ranker = HybridRanker()`。
- 7. 赋值：`lexical = [_evidence('c1', 'p1', 0.9, 'lexical'), _evidence('c2', 'p2', 0.5, 'lexical')]`。
- 8. 赋值：`vector = [_evidence('c2', 'p2', 0.95, 'vector'), _evidence('c3', 'p3', 0.7, 'vector')]`。
- 9. 赋值：`merged = ranker.merge(lexical=lexical, vector=vector)`。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行表达式：`_reset_settings()`。

**关键局部变量**
- `lexical`、`merged`、`ranker`、`vector`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`HybridRanker`, `_evidence`, `_reset_settings`, `all`, `merge`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_hybrid_ranker_hybrid_mode_prefers_combined_signal(monkeypatch) -> None:
    monkeypatch.setenv("RETRIEVAL_MODE", "hybrid")
    monkeypatch.setenv("HYBRID_ALPHA", "0.6")
    monkeypatch.setenv("RAG_TOP_K", "5")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "2")
    _reset_settings()

    ranker = HybridRanker()
    lexical = [
        _evidence("c1", "p1", 0.9, "lexical"),
        _evidence("c2", "p2", 0.5, "lexical"),
    ]
    vector = [
        _evidence("c2", "p2", 0.95, "vector"),
        _evidence("c3", "p3", 0.7, "vector"),
    ]
    merged = ranker.merge(lexical=lexical, vector=vector)

    assert merged[0].chunkId == "c2"
    assert all(item.retrievalMethod == "hybrid" for item in merged)
    _reset_settings()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_kb_api.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `fastapi -> FastAPI`
- `fastapi.testclient -> TestClient`
- `app.api.routes_kb -> router`
- `app.core.config -> get_settings`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_kb_ingest_and_stats`

**定义位置** `tests/test_kb_api.py:8`

**函数签名**
```python
def test_kb_ingest_and_stats(monkeypatch, tmp_path) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `tmp_path` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`kb_path = tmp_path / 'kb' / 'chunks.jsonl'`。
- 2. 执行表达式：`monkeypatch.setenv('KB_ENABLED', 'true')`。
- 3. 执行表达式：`monkeypatch.setenv('KB_STORAGE_PATH', str(kb_path))`。
- 4. 执行表达式：`get_settings.cache_clear()`。
- 5. 赋值：`app = FastAPI()`。
- 6. 执行表达式：`app.include_router(router)`。
- 7. 赋值：`client = TestClient(app)`。
- 8. 赋值：`payload = {'documents': [{'title': 'Clinical AI Safety Guidance', 'content': 'Clinical AI systems require robust validation. Risk controls should i...`。
- 9. 赋值：`ingest_response = client.post('/kb/ingest', json=payload)`。
- 10. 执行 `Assert` 语句。
- 11. 赋值：`body = ingest_response.json()`。
- 12. 执行 `Assert` 语句。
- 13. 执行 `Assert` 语句。
- 14. 执行 `Assert` 语句。
- 15. 执行 `Assert` 语句。
- 16. 赋值：`stats_response = client.get('/kb/stats')`。
- 17. 执行 `Assert` 语句。
- 18. 赋值：`stats = stats_response.json()`。
- 19. 执行 `Assert` 语句。
- 20. 执行 `Assert` 语句。
- 21. 执行 `Assert` 语句。
- 22. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- `app`、`body`、`client`、`ingest_response`、`kb_path`、`payload`、`stats`、`stats_response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`FastAPI`, `TestClient`, `cache_clear`, `get`, `include_router`, `json`, `post`, `setenv`, `str`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_kb_ingest_and_stats(monkeypatch, tmp_path) -> None:
    kb_path = tmp_path / "kb" / "chunks.jsonl"
    monkeypatch.setenv("KB_ENABLED", "true")
    monkeypatch.setenv("KB_STORAGE_PATH", str(kb_path))
    get_settings.cache_clear()

    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    payload = {
        "documents": [
            {
                "title": "Clinical AI Safety Guidance",
                "content": (
                    "Clinical AI systems require robust validation. "
                    "Risk controls should include monitoring, rollback, and audit logs."
                ),
                "url": "https://example.org/clinical-ai-safety",
                "source": "external",
            }
        ]
    }
    ingest_response = client.post("/kb/ingest", json=payload)
    assert ingest_response.status_code == 200
    body = ingest_response.json()
    assert body["status"] == "success"
    assert body["ingestedDocuments"] == 1
    assert body["persistedChunks"] >= 1
    assert body["totalChunks"] >= 1

    stats_response = client.get("/kb/stats")
    assert stats_response.status_code == 200
    stats = stats_response.json()
    assert stats["status"] == "success"
    assert stats["totalChunks"] >= body["totalChunks"]
    assert stats["totalPapers"] >= 1

    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_kb_store.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.rag.kb_store -> KnowledgeBaseStore`
- `app.schemas.generate -> DocumentChunk`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_chunk`

**定义位置** `tests/test_kb_store.py:5`

**函数签名**
```python
def _chunk(chunk_id: str, paper_id: str, text: str) -> DocumentChunk
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `chunk_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `paper_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`DocumentChunk`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return DocumentChunk(chunkId=chunk_id, paperId=paper_id, title=f'title-{paper_id}', url=f'https://example.org/{paper_id}', doi=None, year=2024, ...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`DocumentChunk`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _chunk(chunk_id: str, paper_id: str, text: str) -> DocumentChunk:
    return DocumentChunk(
        chunkId=chunk_id,
        paperId=paper_id,
        title=f"title-{paper_id}",
        url=f"https://example.org/{paper_id}",
        doi=None,
        year=2024,
        source="external",
        text=text,
        order=0,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_kb_store_upsert_load_and_stats`

**定义位置** `tests/test_kb_store.py:19`

**函数签名**
```python
def test_kb_store_upsert_load_and_stats(tmp_path) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `tmp_path` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`store_path = tmp_path / 'kb' / 'chunks.jsonl'`。
- 2. 赋值：`store = KnowledgeBaseStore(str(store_path))`。
- 3. 赋值：`added = store.upsert_chunks([_chunk('c-1', 'p-1', 'first chunk text'), _chunk('c-2', 'p-2', 'second chunk text')])`。
- 4. 执行 `Assert` 语句。
- 5. 赋值：`added_again = store.upsert_chunks([_chunk('c-1', 'p-1', 'first chunk text')])`。
- 6. 执行 `Assert` 语句。
- 7. 赋值：`loaded = store.load_chunks()`。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 赋值：`loaded_limited = store.load_chunks(limit=1)`。
- 11. 执行 `Assert` 语句。
- 12. 赋值：`stats = store.stats()`。
- 13. 执行 `Assert` 语句。
- 14. 执行 `Assert` 语句。

**关键局部变量**
- `added`、`added_again`、`loaded`、`loaded_limited`、`stats`、`store`、`store_path`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`KnowledgeBaseStore`, `_chunk`, `len`, `load_chunks`, `stats`, `str`, `upsert_chunks`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_kb_store_upsert_load_and_stats(tmp_path) -> None:
    store_path = tmp_path / "kb" / "chunks.jsonl"
    store = KnowledgeBaseStore(str(store_path))

    added = store.upsert_chunks(
        [
            _chunk("c-1", "p-1", "first chunk text"),
            _chunk("c-2", "p-2", "second chunk text"),
        ]
    )
    assert added == 2

    added_again = store.upsert_chunks([_chunk("c-1", "p-1", "first chunk text")])
    assert added_again == 0

    loaded = store.load_chunks()
    assert len(loaded) == 2
    assert {item.chunkId for item in loaded} == {"c-1", "c-2"}

    loaded_limited = store.load_chunks(limit=1)
    assert len(loaded_limited) == 1

    stats = store.stats()
    assert stats["totalChunks"] == 2
    assert stats["totalPapers"] == 2
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_mcp_api.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `fastapi -> FastAPI`
- `fastapi.testclient -> TestClient`
- `app.api.routes_mcp -> router`
- `app.schemas.generate -> GenerateResponse`

**结构概览**
- 顶层函数数量：`5`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_mcp_tools_and_call_validate`

**定义位置** `tests/test_mcp_api.py:8`

**函数签名**
```python
def test_mcp_tools_and_call_validate() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`app = FastAPI()`。
- 2. 执行表达式：`app.include_router(router)`。
- 3. 赋值：`client = TestClient(app)`。
- 4. 赋值：`tools_response = client.get('/mcp/tools')`。
- 5. 执行 `Assert` 语句。
- 6. 赋值：`tools_body = tools_response.json()`。
- 7. 执行 `Assert` 语句。
- 8. 赋值：`names = {item['name'] for item in tools_body['tools']}`。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。
- 13. 执行 `Assert` 语句。
- 14. 赋值：`call_response = client.post('/mcp/call', json={'tool': 'validate.references', 'arguments': {'references': [{'title': 'Paper A', 'url': 'https://example.o...`。
- 15. 执行 `Assert` 语句。
- 16. 赋值：`call_body = call_response.json()`。
- 17. 执行 `Assert` 语句。
- 18. 执行 `Assert` 语句。
- 19. 执行 `Assert` 语句。
- 20. 执行 `Assert` 语句。

**关键局部变量**
- `app`、`call_body`、`call_response`、`client`、`names`、`tools_body`、`tools_response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`FastAPI`, `TestClient`, `get`, `include_router`, `json`, `post`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_mcp_tools_and_call_validate() -> None:
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    tools_response = client.get("/mcp/tools")
    assert tools_response.status_code == 200
    tools_body = tools_response.json()
    assert tools_body["status"] == "success"
    names = {item["name"] for item in tools_body["tools"]}
    assert "retrieve.search_literature" in names
    assert "fetch.reference_content" in names
    assert "compose.write_report" in names
    assert "validate.references" in names
    assert "agent.generate_report" in names

    call_response = client.post(
        "/mcp/call",
        json={
            "tool": "validate.references",
            "arguments": {
                "references": [
                    {
                        "title": "Paper A",
                        "url": "https://example.org/paper-a",
                        "doi": None,
                        "year": 2024,
                        "source": "mock",
                    }
                ]
            },
        },
    )
    assert call_response.status_code == 200
    call_body = call_response.json()
    assert call_body["status"] == "success"
    assert call_body["tool"] == "validate.references"
    assert call_body["result"]["totalReferences"] == 1
    assert call_body["result"]["validUrlCount"] == 1
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_mcp_call_unknown_tool`

**定义位置** `tests/test_mcp_api.py:49`

**函数签名**
```python
def test_mcp_call_unknown_tool() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`app = FastAPI()`。
- 2. 执行表达式：`app.include_router(router)`。
- 3. 赋值：`client = TestClient(app)`。
- 4. 赋值：`response = client.post('/mcp/call', json={'tool': 'missing.skill', 'arguments': {}})`。
- 5. 执行 `Assert` 语句。

**关键局部变量**
- `app`、`client`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`FastAPI`, `TestClient`, `include_router`, `post`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_mcp_call_unknown_tool() -> None:
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    response = client.post("/mcp/call", json={"tool": "missing.skill", "arguments": {}})
    assert response.status_code == 404
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_mcp_resources_list_and_read`

**定义位置** `tests/test_mcp_api.py:58`

**函数签名**
```python
def test_mcp_resources_list_and_read() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`app = FastAPI()`。
- 2. 执行表达式：`app.include_router(router)`。
- 3. 赋值：`client = TestClient(app)`。
- 4. 赋值：`list_response = client.get('/mcp/resources')`。
- 5. 执行 `Assert` 语句。
- 6. 赋值：`list_body = list_response.json()`。
- 7. 执行 `Assert` 语句。
- 8. 赋值：`uris = {item['uri'] for item in list_body['resources']}`。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。
- 13. 执行 `Assert` 语句。
- 14. 赋值：`read_response = client.post('/mcp/resources/read', json={'uri': 'resource://skills/catalog'})`。
- 15. 执行 `Assert` 语句。
- 16. 赋值：`read_body = read_response.json()`。
- 17. 执行 `Assert` 语句。
- 18. 执行 `Assert` 语句。
- 19. 执行 `Assert` 语句。
- 20. 执行 `Assert` 语句。

**关键局部变量**
- `app`、`client`、`list_body`、`list_response`、`read_body`、`read_response`、`uris`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`FastAPI`, `TestClient`, `get`, `include_router`, `isinstance`, `json`, `post`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_mcp_resources_list_and_read() -> None:
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    list_response = client.get("/mcp/resources")
    assert list_response.status_code == 200
    list_body = list_response.json()
    assert list_body["status"] == "success"

    uris = {item["uri"] for item in list_body["resources"]}
    assert "resource://skills/catalog" in uris
    assert "resource://kb/stats" in uris
    assert "resource://tools/metrics" in uris
    assert "resource://memory/stats" in uris
    assert "resource://agent/capabilities" in uris

    read_response = client.post(
        "/mcp/resources/read",
        json={"uri": "resource://skills/catalog"},
    )
    assert read_response.status_code == 200
    read_body = read_response.json()
    assert read_body["status"] == "success"
    assert read_body["uri"] == "resource://skills/catalog"
    assert "skills" in read_body["content"]
    assert isinstance(read_body["content"]["skills"], list)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_mcp_rpc_success_and_method_error`

**定义位置** `tests/test_mcp_api.py:87`

**函数签名**
```python
def test_mcp_rpc_success_and_method_error() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`app = FastAPI()`。
- 2. 执行表达式：`app.include_router(router)`。
- 3. 赋值：`client = TestClient(app)`。
- 4. 赋值：`list_response = client.post('/mcp/rpc', json={'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list', 'params': {}})`。
- 5. 执行 `Assert` 语句。
- 6. 赋值：`list_body = list_response.json()`。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 赋值：`call_response = client.post('/mcp/rpc', json={'jsonrpc': '2.0', 'id': 'validate-1', 'method': 'tools/call', 'params': {'tool': 'validate.references', 'ar...`。
- 13. 执行 `Assert` 语句。
- 14. 赋值：`call_body = call_response.json()`。
- 15. 执行 `Assert` 语句。
- 16. 执行 `Assert` 语句。
- 17. 执行 `Assert` 语句。
- 18. 执行 `Assert` 语句。
- 19. 赋值：`bad_method = client.post('/mcp/rpc', json={'jsonrpc': '2.0', 'id': 2, 'method': 'skills/run', 'params': {}})`。
- 20. 执行 `Assert` 语句。
- 21. 赋值：`bad_method_body = bad_method.json()`。
- 22. 执行 `Assert` 语句。
- 23. 执行 `Assert` 语句。

**关键局部变量**
- `app`、`bad_method`、`bad_method_body`、`call_body`、`call_response`、`client`、`list_body`、`list_response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`FastAPI`, `TestClient`, `include_router`, `json`, `len`, `post`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_mcp_rpc_success_and_method_error() -> None:
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    list_response = client.post(
        "/mcp/rpc",
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
    )
    assert list_response.status_code == 200
    list_body = list_response.json()
    assert list_body["jsonrpc"] == "2.0"
    assert list_body["id"] == 1
    assert list_body["error"] is None
    assert "tools" in list_body["result"]
    assert len(list_body["result"]["tools"]) >= 1

    call_response = client.post(
        "/mcp/rpc",
        json={
            "jsonrpc": "2.0",
            "id": "validate-1",
            "method": "tools/call",
            "params": {
                "tool": "validate.references",
                "arguments": {
                    "references": [
                        {
                            "title": "Paper A",
                            "url": "https://example.org/paper-a",
                            "doi": None,
                            "year": 2024,
                            "source": "mock",
                        }
                    ]
                },
            },
        },
    )
    assert call_response.status_code == 200
    call_body = call_response.json()
    assert call_body["id"] == "validate-1"
    assert call_body["error"] is None
    assert call_body["result"]["tool"] == "validate.references"
    assert call_body["result"]["result"]["totalReferences"] == 1

    bad_method = client.post(
        "/mcp/rpc",
        json={"jsonrpc": "2.0", "id": 2, "method": "skills/run", "params": {}},
    )
    assert bad_method.status_code == 200
    bad_method_body = bad_method.json()
    assert bad_method_body["result"] is None
    assert bad_method_body["error"]["code"] == -32601
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_mcp_call_agent_generate_report`

**定义位置** `tests/test_mcp_api.py:143`

**函数签名**
```python
def test_mcp_call_agent_generate_report(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`app = FastAPI()`。
- 2. 执行表达式：`app.include_router(router)`。
- 3. 赋值：`client = TestClient(app)`。
- 4. 定义内部函数：`_fake_run`（延迟到调用时执行）。
- 5. 执行表达式：`monkeypatch.setattr('app.api.routes_mcp.orchestrator.run', _fake_run)`。
- 6. 赋值：`response = client.post('/mcp/call', json={'tool': 'agent.generate_report', 'arguments': {'taskId': 'task-mcp-agent-001', 'topic': '大语言模型在医疗诊断中的应用', ...`。
- 7. 执行 `Assert` 语句。
- 8. 赋值：`body = response.json()`。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。
- 13. 执行 `Assert` 语句。

**关键局部变量**
- `app`、`body`、`client`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`FastAPI`, `GenerateResponse`, `TestClient`, `include_router`, `json`, `post`, `setattr`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_mcp_call_agent_generate_report(monkeypatch) -> None:
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    def _fake_run(payload):
        return GenerateResponse(
            taskId=payload.taskId,
            status="success",
            report="# Mock Report",
            references=[],
            referenceCount=0,
            tokenUsage=0,
            message=None,
            referenceValidation=None,
            evidence=[],
            claimEvidenceMap=[],
            groundingValidation=None,
            runTrace=None,
        )

    monkeypatch.setattr("app.api.routes_mcp.orchestrator.run", _fake_run)

    response = client.post(
        "/mcp/call",
        json={
            "tool": "agent.generate_report",
            "arguments": {
                "taskId": "task-mcp-agent-001",
                "topic": "大语言模型在医疗诊断中的应用",
                "language": "zh",
                "maxReferences": 8,
                "searchDepth": 5,
                "useExternalKnowledge": True,
            },
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["tool"] == "agent.generate_report"
    assert body["result"]["taskId"] == "task-mcp-agent-001"
    assert body["result"]["status"] == "success"
    assert body["result"]["report"] == "# Mock Report"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_memory_api.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `fastapi.testclient -> TestClient`
- `app.main -> app`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_memory_stats_endpoint`

**定义位置** `tests/test_memory_api.py:6`

**函数签名**
```python
def test_memory_stats_endpoint() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`client = TestClient(app)`。
- 2. 赋值：`response = client.get('/memory/stats')`。
- 3. 执行 `Assert` 语句。
- 4. 赋值：`body = response.json()`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `body`、`client`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`TestClient`, `get`, `json`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_memory_stats_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/memory/stats")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert "enabled" in body
    assert "stats" in body
    assert "totalMemories" in body["stats"]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_memory_recall_endpoint`

**定义位置** `tests/test_memory_api.py:17`

**函数签名**
```python
def test_memory_recall_endpoint() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`client = TestClient(app)`。
- 2. 赋值：`response = client.get('/memory/recall', params={'topic': 'medical llm diagnosis', 'language': 'en', 'namespace': 'global', 'limit': 5})`。
- 3. 执行 `Assert` 语句。
- 4. 赋值：`body = response.json()`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `body`、`client`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`TestClient`, `get`, `json`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_memory_recall_endpoint() -> None:
    client = TestClient(app)
    response = client.get(
        "/memory/recall",
        params={
            "topic": "medical llm diagnosis",
            "language": "en",
            "namespace": "global",
            "limit": 5,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["topic"] == "medical llm diagnosis"
    assert "items" in body
    assert "queryHints" in body
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_memory_module.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `pathlib -> Path`
- `app.core.config -> get_settings`
- `app.memory.manager -> MemoryManager`
- `app.orchestrator.pipeline -> AgentOrchestrator`
- `app.schemas.generate -> GenerateRequest`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_memory_manager_write_and_recall`

**定义位置** `tests/test_memory_module.py:9`

**函数签名**
```python
def test_memory_manager_write_and_recall() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`storage = Path('data/test_memory_manager.jsonl')`。
- 2. 条件分支：`if storage.exists()`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`manager = MemoryManager(str(storage))`。
- 4. 赋值：`written = manager.write_run_memory(namespace='unit-test', topic='medical llm diagnosis', language='en', report='This run focuses on medical diagnos...`。
- 5. 执行 `Assert` 语句。
- 6. 赋值：`(recalled, hints) = manager.recall(topic='medical llm diagnosis', language='en', namespace='unit-test', limit=5, min_score=0.2, query_hint_limit=4)`。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 赋值：`stats = manager.stats(namespace='unit-test')`。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。
- 13. 条件分支：`if storage.exists()`，真分支 1 条语句，假分支 0 条语句。

**关键局部变量**
- `hints`、`manager`、`recalled`、`stats`、`storage`、`written`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`MemoryManager`, `Path`, `exists`, `len`, `recall`, `stats`, `str`, `unlink`, `write_run_memory`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_memory_manager_write_and_recall() -> None:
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_orchestrator_memory_recall_write`

**定义位置** `tests/test_memory_module.py:47`

**函数签名**
```python
def test_orchestrator_memory_recall_write(monkeypatch, tmp_path: Path) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `tmp_path` | `Path` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`storage_path = tmp_path / 'memory_runs.jsonl'`。
- 2. 执行表达式：`monkeypatch.setenv('MEMORY_ENABLED', 'true')`。
- 3. 执行表达式：`monkeypatch.setenv('MEMORY_STORAGE_PATH', str(storage_path))`。
- 4. 执行表达式：`get_settings.cache_clear()`。
- 5. 赋值：`orchestrator = AgentOrchestrator()`。
- 6. 赋值：`payload1 = GenerateRequest(taskId='memory-run-001', topic='medical llm diagnosis applications', language='en', maxReferences=10, searchDepth=8, useE...`。
- 7. 赋值：`response1 = orchestrator.run(payload1)`。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。
- 13. 赋值：`tools1 = [step.tool for step in response1.runTrace.steps]`。
- 14. 执行 `Assert` 语句。
- 15. 执行 `Assert` 语句。
- 16. 执行 `Assert` 语句。
- 17. 赋值：`payload2 = payload1.model_copy(update={'taskId': 'memory-run-002'})`。
- 18. 赋值：`response2 = orchestrator.run(payload2)`。
- 19. 执行 `Assert` 语句。
- 20. 执行 `Assert` 语句。
- 21. 执行 `Assert` 语句。
- 22. 执行 `Assert` 语句。

**关键局部变量**
- `orchestrator`、`payload1`、`payload2`、`response1`、`response2`、`storage_path`、`tools1`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`AgentOrchestrator`, `GenerateRequest`, `cache_clear`, `model_copy`, `run`, `setenv`, `str`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_orchestrator_memory_recall_write(monkeypatch, tmp_path: Path) -> None:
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_planner.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.orchestrator.planner -> QueryPlanner`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_refine_queries_expands_query_set`

**定义位置** `tests/test_planner.py:4`

**函数签名**
```python
def test_refine_queries_expands_query_set() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`planner = QueryPlanner()`。
- 2. 赋值：`base_queries = planner.plan('大语言模型在医疗诊断中的应用', 'zh')`。
- 3. 赋值：`refined = planner.refine_queries(topic='大语言模型在医疗诊断中的应用', language='zh', current_queries=base_queries, iteration=1, deficit=3)`。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。

**关键局部变量**
- `base_queries`、`planner`、`refined`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`QueryPlanner`, `any`, `len`, `plan`, `refine_queries`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_quality_filters.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.tools.search_utils -> matches_domain_constraint, matches_topic_anchors, score_document`

**结构概览**
- 顶层函数数量：`3`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_matches_topic_anchors_filters_unrelated_topic`

**定义位置** `tests/test_quality_filters.py:4`

**函数签名**
```python
def test_matches_topic_anchors_filters_unrelated_topic() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`topic = '大语言模型在医疗诊断中的应用'`。
- 2. 赋值：`related = matches_topic_anchors(topic=topic, title='Large Language Models for Clinical Decision Support: A Review', abstract='This survey reviews l...`。
- 3. 赋值：`unrelated = matches_topic_anchors(topic=topic, title='Carbon Neutral Policy Impact on New Energy Industry: A Review', abstract='The review analyzes p...`。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。

**关键局部变量**
- `related`、`topic`、`unrelated`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`matches_topic_anchors`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_matches_topic_anchors_filters_unrelated_topic() -> None:
    topic = "大语言模型在医疗诊断中的应用"
    related = matches_topic_anchors(
        topic=topic,
        title="Large Language Models for Clinical Decision Support: A Review",
        abstract="This survey reviews large language model applications in clinical decision support and diagnostic workflows.",
    )
    unrelated = matches_topic_anchors(
        topic=topic,
        title="Carbon Neutral Policy Impact on New Energy Industry: A Review",
        abstract="The review analyzes policy effects on investment, adoption, and technology pathways in new energy.",
    )
    assert related is True
    assert unrelated is False
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_score_document_penalizes_generic_review_terms`

**定义位置** `tests/test_quality_filters.py:20`

**函数签名**
```python
def test_score_document_penalizes_generic_review_terms() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`query = '大语言模型在医疗诊断中的应用 综述'`。
- 2. 赋值：`related_score = score_document(query=query, title='Large Language Models for Clinical Decision Support: A Review', abstract='This survey reviews large la...`。
- 3. 赋值：`unrelated_score = score_document(query=query, title='Carbon Neutral Policy Impact on New Energy Industry: A Review', abstract='The review analyzes policy e...`。
- 4. 执行 `Assert` 语句。

**关键局部变量**
- `query`、`related_score`、`unrelated_score`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`score_document`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_score_document_penalizes_generic_review_terms() -> None:
    query = "大语言模型在医疗诊断中的应用 综述"
    related_score = score_document(
        query=query,
        title="Large Language Models for Clinical Decision Support: A Review",
        abstract="This survey reviews large language model applications in clinical decision support and diagnostic workflows.",
    )
    unrelated_score = score_document(
        query=query,
        title="Carbon Neutral Policy Impact on New Energy Industry: A Review",
        abstract="The review analyzes policy effects on investment and adoption in new energy.",
    )
    assert related_score > unrelated_score
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_domain_constraint_filters_non_medical_paper_for_medical_topic`

**定义位置** `tests/test_quality_filters.py:35`

**函数签名**
```python
def test_domain_constraint_filters_non_medical_paper_for_medical_topic() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`topic = '大语言模型在医疗诊断中的应用'`。
- 2. 赋值：`keep = matches_domain_constraint(topic=topic, title='Large Language Models for Clinical Decision Support: A Review', abstract='This survey revie...`。
- 3. 赋值：`drop = matches_domain_constraint(topic=topic, title='A Survey of AIOps in the Era of Large Language Models', abstract='Application of LLMs in IT...`。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。

**关键局部变量**
- `drop`、`keep`、`topic`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`matches_domain_constraint`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_domain_constraint_filters_non_medical_paper_for_medical_topic() -> None:
    topic = "大语言模型在医疗诊断中的应用"
    keep = matches_domain_constraint(
        topic=topic,
        title="Large Language Models for Clinical Decision Support: A Review",
        abstract="This survey reviews large language model applications in clinical decision support and diagnostic workflows.",
    )
    drop = matches_domain_constraint(
        topic=topic,
        title="A Survey of AIOps in the Era of Large Language Models",
        abstract="Application of LLMs in IT operations automation and observability.",
    )
    assert keep is True
    assert drop is False
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_quality_gate.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `pytest`
- `app.core.config -> get_settings`
- `app.schemas.generate -> EvidenceItem, ReferenceCandidate, ReferenceSummary`
- `app.services.quality_gate -> QualityGate`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_clear_settings_cache`

**定义位置** `tests/test_quality_gate.py:9`

**函数签名**
```python
def _clear_settings_cache() -> None
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`get_settings.cache_clear()`。
- 2. 执行表达式：`(yield)`。
- 3. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`, `fixture`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _clear_settings_cache() -> None:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_summary`

**定义位置** `tests/test_quality_gate.py:15`

**函数签名**
```python
def _summary(title: str, url: str) -> ReferenceSummary
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`ReferenceSummary`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return ReferenceSummary(title=title, method='method', contribution='contribution', conclusion='conclusion', limitation='limitation', citation=f'...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ReferenceSummary`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _summary(title: str, url: str) -> ReferenceSummary:
    return ReferenceSummary(
        title=title,
        method="method",
        contribution="contribution",
        conclusion="conclusion",
        limitation="limitation",
        citation=f"{title} (2024)",
        url=url,
        doi=None,
        year=2024,
        source="mock",
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_quality_gate_filters_unrelated_medical_evidence`

**定义位置** `tests/test_quality_gate.py:30`

**函数签名**
```python
def test_quality_gate_filters_unrelated_medical_evidence(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('QUALITY_MIN_REFERENCES_KEEP', '1')`。
- 2. 执行表达式：`monkeypatch.setenv('QUALITY_MIN_EVIDENCE_KEEP', '1')`。
- 3. 执行表达式：`monkeypatch.setenv('QUALITY_MIN_EVIDENCE_SCORE', '0.1')`。
- 4. 赋值：`ranked = [ReferenceCandidate(title='Large Language Models for Clinical Decision Support: A Review', url='https://example.org/medical-1', abstract=...`。
- 5. 赋值：`summaries = [_summary(item.title, item.url) for item in ranked]`。
- 6. 赋值：`evidence = [EvidenceItem(chunkId='c-med', paperId='p-med', title='Large Language Models for Clinical Decision Support: A Review', url='https://examp...`。
- 7. 赋值：`result = QualityGate().apply(topic='large language model medical diagnosis', ranked=ranked, summaries=summaries, evidence=evidence)`。
- 8. 赋值：`ranked_titles = [item.title for item in result['ranked']]`。
- 9. 赋值：`evidence_titles = [item.title for item in result['evidence']]`。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。

**关键局部变量**
- `evidence`、`evidence_titles`、`ranked`、`ranked_titles`、`result`、`summaries`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`EvidenceItem`, `QualityGate`, `ReferenceCandidate`, `_summary`, `apply`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_quality_gate_filters_unrelated_medical_evidence(monkeypatch) -> None:
    monkeypatch.setenv("QUALITY_MIN_REFERENCES_KEEP", "1")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_KEEP", "1")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_SCORE", "0.1")

    ranked = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            abstract="Clinical diagnosis and healthcare workflows.",
            score=3.1,
        ),
        ReferenceCandidate(
            title="A Survey of AIOps in the Era of Large Language Models",
            url="https://example.org/aiops-1",
            abstract="IT operations automation with LLM.",
            score=2.9,
        ),
    ]
    summaries = [_summary(item.title, item.url) for item in ranked]
    evidence = [
        EvidenceItem(
            chunkId="c-med",
            paperId="p-med",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            query="large language model medical diagnosis",
            score=0.81,
            snippet="Clinical diagnosis support in healthcare and hospital triage.",
        ),
        EvidenceItem(
            chunkId="c-aiops",
            paperId="p-aiops",
            title="A Survey of AIOps in the Era of Large Language Models",
            url="https://example.org/aiops-1",
            query="large language model medical diagnosis",
            score=0.9,
            snippet="AIOps automation for incident routing and observability.",
        ),
    ]

    result = QualityGate().apply(
        topic="large language model medical diagnosis",
        ranked=ranked,
        summaries=summaries,
        evidence=evidence,
    )

    ranked_titles = [item.title for item in result["ranked"]]
    evidence_titles = [item.title for item in result["evidence"]]
    assert "Large Language Models for Clinical Decision Support: A Review" in ranked_titles
    assert "A Survey of AIOps in the Era of Large Language Models" not in evidence_titles
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_quality_gate_fallback_keeps_minimum_counts`

**定义位置** `tests/test_quality_gate.py:84`

**函数签名**
```python
def test_quality_gate_fallback_keeps_minimum_counts(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('QUALITY_MIN_REFERENCES_KEEP', '2')`。
- 2. 执行表达式：`monkeypatch.setenv('QUALITY_MIN_EVIDENCE_KEEP', '1')`。
- 3. 执行表达式：`monkeypatch.setenv('QUALITY_MIN_EVIDENCE_SCORE', '0.95')`。
- 4. 赋值：`ranked = [ReferenceCandidate(title='Large Language Models for Clinical Decision Support: A Review', url='https://example.org/medical-1', abstract=...`。
- 5. 赋值：`summaries = [_summary(item.title, item.url) for item in ranked]`。
- 6. 赋值：`evidence = [EvidenceItem(chunkId='c-low', paperId='p-low', title='Large Language Models for Clinical Decision Support: A Review', url='https://examp...`。
- 7. 赋值：`result = QualityGate().apply(topic='large language model medical diagnosis', ranked=ranked, summaries=summaries, evidence=evidence)`。
- 8. 赋值：`stats = result['stats']`。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。

**关键局部变量**
- `evidence`、`ranked`、`result`、`stats`、`summaries`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`EvidenceItem`, `QualityGate`, `ReferenceCandidate`, `_summary`, `apply`, `len`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_quality_gate_fallback_keeps_minimum_counts(monkeypatch) -> None:
    monkeypatch.setenv("QUALITY_MIN_REFERENCES_KEEP", "2")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_KEEP", "1")
    monkeypatch.setenv("QUALITY_MIN_EVIDENCE_SCORE", "0.95")

    ranked = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            abstract="Clinical diagnosis and healthcare workflows.",
            score=3.1,
        ),
        ReferenceCandidate(
            title="Clinical NLP with Foundation Models: Benchmarks and Trends",
            url="https://example.org/medical-2",
            abstract="Clinical NLP for diagnosis tasks.",
            score=2.7,
        ),
    ]
    summaries = [_summary(item.title, item.url) for item in ranked]
    evidence = [
        EvidenceItem(
            chunkId="c-low",
            paperId="p-low",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/medical-1",
            query="large language model medical diagnosis",
            score=0.2,
            snippet="Clinical diagnosis support in healthcare and hospital triage.",
        )
    ]

    result = QualityGate().apply(
        topic="large language model medical diagnosis",
        ranked=ranked,
        summaries=summaries,
        evidence=evidence,
    )
    stats = result["stats"]

    assert len(result["ranked"]) >= 2
    assert len(result["summaries"]) >= 1
    assert len(result["evidence"]) >= 1
    assert stats["fallbackUsed"] is True
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_rag_components.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `pytest`
- `app.core.config -> get_settings`
- `app.rag.chunker -> Chunker`
- `app.rag.retriever -> EvidenceRetriever`
- `app.schemas.generate -> ReferenceCandidate`
- `app.tools.fetch_tool -> FetchTool`

**结构概览**
- 顶层函数数量：`7`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_clear_settings_cache`

**定义位置** `tests/test_rag_components.py:11`

**函数签名**
```python
def _clear_settings_cache() -> None
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`get_settings.cache_clear()`。
- 2. 执行表达式：`(yield)`。
- 3. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`, `fixture`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _clear_settings_cache() -> None:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_fetch_tool_builds_documents`

**定义位置** `tests/test_rag_components.py:17`

**函数签名**
```python
def test_fetch_tool_builds_documents(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 定义内部函数：`_fail_if_called`（延迟到调用时执行）。
- 2. 执行表达式：`monkeypatch.setattr('app.tools.fetch_tool.httpx.get', _fail_if_called)`。
- 3. 赋值：`candidates = [ReferenceCandidate(title='Large Language Models for Clinical Decision Support', url='http://example.org/paper-1', abstract='Clinical sup...`。
- 4. 赋值：`docs = FetchTool().fetch(candidates)`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。

**关键局部变量**
- `candidates`、`docs`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`AssertionError`, `FetchTool`, `ReferenceCandidate`, `fetch`, `len`, `setattr`。
- 可能抛出异常（源码中显式 `raise`）：`AssertionError`。

**源码片段（真实代码）**
```python
def test_fetch_tool_builds_documents(monkeypatch) -> None:
    def _fail_if_called(*args, **kwargs):  # pragma: no cover - defensive
        raise AssertionError("network should be skipped for placeholder hosts")

    monkeypatch.setattr("app.tools.fetch_tool.httpx.get", _fail_if_called)

    candidates = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support",
            url="http://example.org/paper-1",
            abstract="Clinical support with language models.",
            source="mock",
            score=2.0,
        )
    ]
    docs = FetchTool().fetch(candidates)
    assert len(docs) == 1
    assert docs[0].paperId
    assert "Clinical support" in docs[0].content
    assert docs[0].contentSource == "abstract"
    assert docs[0].contentLength == len(docs[0].content)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_fetch_tool_prefers_arxiv_full_text`

**定义位置** `tests/test_rag_components.py:55`

**函数签名**
```python
def test_fetch_tool_prefers_arxiv_full_text(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('FETCH_MIN_FULLTEXT_CHARS', '200')`。
- 2. 赋值：`long_body = 'Introduction Clinical diagnostic workflow evidence. ' * 120 + 'References'`。
- 3. 定义内部函数：`_fake_get`（延迟到调用时执行）。
- 4. 执行表达式：`monkeypatch.setattr('app.tools.fetch_tool.httpx.get', _fake_get)`。
- 5. 赋值：`candidate = ReferenceCandidate(title='PediatricsGPT', url='https://arxiv.org/abs/2405.19266v4', abstract='short abstract', source='arxiv')`。
- 6. 赋值：`docs = FetchTool().fetch([candidate])`。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。

**关键局部变量**
- `candidate`、`docs`、`long_body`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`FetchTool`, `ReferenceCandidate`, `_DummyResponse`, `fetch`, `len`, `setattr`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_fetch_tool_prefers_arxiv_full_text(monkeypatch) -> None:
    monkeypatch.setenv("FETCH_MIN_FULLTEXT_CHARS", "200")
    long_body = ("Introduction Clinical diagnostic workflow evidence. " * 120) + "References"

    def _fake_get(url: str, **kwargs):
        if "arxiv.org/html/2405.19266v4" in url:
            return _DummyResponse(f"<html><body><article>{long_body}</article></body></html>")
        return _DummyResponse("<html><body>short page</body></html>")

    monkeypatch.setattr("app.tools.fetch_tool.httpx.get", _fake_get)
    candidate = ReferenceCandidate(
        title="PediatricsGPT",
        url="https://arxiv.org/abs/2405.19266v4",
        abstract="short abstract",
        source="arxiv",
    )

    docs = FetchTool().fetch([candidate])
    assert len(docs) == 1
    assert docs[0].contentSource == "arxiv_html"
    assert len(docs[0].content) >= 200
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_fetch_tool_falls_back_to_abstract_when_full_text_short`

**定义位置** `tests/test_rag_components.py:78`

**函数签名**
```python
def test_fetch_tool_falls_back_to_abstract_when_full_text_short(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('FETCH_MIN_FULLTEXT_CHARS', '500')`。
- 2. 定义内部函数：`_fake_get`（延迟到调用时执行）。
- 3. 执行表达式：`monkeypatch.setattr('app.tools.fetch_tool.httpx.get', _fake_get)`。
- 4. 赋值：`candidate = ReferenceCandidate(title='Some paper', url='https://arxiv.org/abs/2401.00001v1', abstract='This abstract should be used.', source='arxiv')`。
- 5. 赋值：`docs = FetchTool().fetch([candidate])`。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `candidate`、`docs`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`FetchTool`, `ReferenceCandidate`, `_DummyResponse`, `fetch`, `len`, `setattr`, `setenv`, `startswith`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_fetch_tool_falls_back_to_abstract_when_full_text_short(monkeypatch) -> None:
    monkeypatch.setenv("FETCH_MIN_FULLTEXT_CHARS", "500")

    def _fake_get(url: str, **kwargs):
        return _DummyResponse("<html><body>Introduction short content only.</body></html>")

    monkeypatch.setattr("app.tools.fetch_tool.httpx.get", _fake_get)
    candidate = ReferenceCandidate(
        title="Some paper",
        url="https://arxiv.org/abs/2401.00001v1",
        abstract="This abstract should be used.",
        source="arxiv",
    )

    docs = FetchTool().fetch([candidate])
    assert len(docs) == 1
    assert docs[0].contentSource == "abstract"
    assert docs[0].content.startswith("This abstract should be used.")
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_fetch_tool_extracts_pdf_full_text`

**定义位置** `tests/test_rag_components.py:98`

**函数签名**
```python
def test_fetch_tool_extracts_pdf_full_text(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('FETCH_MIN_FULLTEXT_CHARS', '120')`。
- 2. 执行表达式：`monkeypatch.setenv('FETCH_PDF_ENABLED', 'true')`。
- 3. 定义内部函数：`_fake_get`（延迟到调用时执行）。
- 4. 执行表达式：`monkeypatch.setattr('app.tools.fetch_tool.httpx.get', _fake_get)`。
- 5. 执行表达式：`monkeypatch.setattr('app.tools.fetch_tool.FetchTool._extract_pdf_text', lambda self, _: 'Introduction ' * 60 + 'Method Results Conclusion')`。
- 6. 赋值：`candidate = ReferenceCandidate(title='PDF paper', url='https://papers.example.net/sample.pdf', abstract='short abstract', source='arxiv')`。
- 7. 赋值：`docs = FetchTool().fetch([candidate])`。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。

**关键局部变量**
- `candidate`、`docs`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`FetchTool`, `ReferenceCandidate`, `_DummyResponse`, `fetch`, `len`, `setattr`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_fetch_tool_extracts_pdf_full_text(monkeypatch) -> None:
    monkeypatch.setenv("FETCH_MIN_FULLTEXT_CHARS", "120")
    monkeypatch.setenv("FETCH_PDF_ENABLED", "true")

    def _fake_get(url: str, **kwargs):
        return _DummyResponse(
            text="",
            content_type="application/pdf",
            content=b"%PDF-1.4 fake content",
        )

    monkeypatch.setattr("app.tools.fetch_tool.httpx.get", _fake_get)
    monkeypatch.setattr(
        "app.tools.fetch_tool.FetchTool._extract_pdf_text",
        lambda self, _: ("Introduction " * 60) + "Method Results Conclusion",
    )

    candidate = ReferenceCandidate(
        title="PDF paper",
        url="https://papers.example.net/sample.pdf",
        abstract="short abstract",
        source="arxiv",
    )
    docs = FetchTool().fetch([candidate])
    assert len(docs) == 1
    assert docs[0].contentSource == "pdf"
    assert "Introduction" in docs[0].content
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_chunk_and_retrieve_evidence`

**定义位置** `tests/test_rag_components.py:127`

**函数签名**
```python
def test_chunk_and_retrieve_evidence() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`candidates = [ReferenceCandidate(title='Large Language Models for Clinical Decision Support', url='http://example.org/paper-1', abstract='Large langua...`。
- 2. 赋值：`docs = FetchTool().fetch(candidates)`。
- 3. 赋值：`chunks = Chunker().chunk_documents(docs)`。
- 4. 执行 `Assert` 语句。
- 5. 赋值：`evidence = EvidenceRetriever().retrieve(query='大语言模型 医疗 诊断', chunks=chunks)`。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `candidates`、`chunks`、`docs`、`evidence`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`Chunker`, `EvidenceRetriever`, `FetchTool`, `ReferenceCandidate`, `chunk_documents`, `fetch`, `len`, `retrieve`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_chunk_and_retrieve_evidence() -> None:
    candidates = [
        ReferenceCandidate(
            title="Large Language Models for Clinical Decision Support",
            url="http://example.org/paper-1",
            abstract=(
                "Large language models are used for diagnosis support in clinical workflows. "
                "The method improves evidence-grounded drafting in healthcare."
            ),
            source="mock",
            score=2.0,
        )
    ]
    docs = FetchTool().fetch(candidates)
    chunks = Chunker().chunk_documents(docs)
    assert len(chunks) >= 1

    evidence = EvidenceRetriever().retrieve(
        query="大语言模型 医疗 诊断",
        chunks=chunks,
    )
    assert len(evidence) >= 1
    assert evidence[0].chunkId
    assert evidence[0].score > 0
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_retrieve_evidence_with_multi_query_fusion`

**定义位置** `tests/test_rag_components.py:153`

**函数签名**
```python
def test_retrieve_evidence_with_multi_query_fusion(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('RAG_MULTI_QUERY_ENABLED', 'true')`。
- 2. 执行表达式：`monkeypatch.setenv('RAG_MULTI_QUERY_MAX_QUERIES', '4')`。
- 3. 执行表达式：`monkeypatch.setenv('RAG_RRF_K', '40')`。
- 4. 执行表达式：`monkeypatch.setenv('RAG_TOP_K', '6')`。
- 5. 执行表达式：`monkeypatch.setenv('RAG_PER_PAPER_LIMIT', '2')`。
- 6. 赋值：`candidates = [ReferenceCandidate(title='Clinical Decision Support with LLM', url='http://example.org/paper-medical-core', abstract='Large language mod...`。
- 7. 赋值：`docs = FetchTool().fetch(candidates)`。
- 8. 赋值：`chunks = Chunker().chunk_documents(docs)`。
- 9. 赋值：`evidence = EvidenceRetriever().retrieve(query='medical diagnosis llm', queries=['clinical decision support large language model', 'hallucination mit...`。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。

**关键局部变量**
- `candidates`、`chunks`、`docs`、`evidence`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`Chunker`, `EvidenceRetriever`, `FetchTool`, `ReferenceCandidate`, `all`, `any`, `chunk_documents`, `fetch`, `len`, `lower`, `retrieve`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_retrieve_evidence_with_multi_query_fusion(monkeypatch) -> None:
    monkeypatch.setenv("RAG_MULTI_QUERY_ENABLED", "true")
    monkeypatch.setenv("RAG_MULTI_QUERY_MAX_QUERIES", "4")
    monkeypatch.setenv("RAG_RRF_K", "40")
    monkeypatch.setenv("RAG_TOP_K", "6")
    monkeypatch.setenv("RAG_PER_PAPER_LIMIT", "2")

    candidates = [
        ReferenceCandidate(
            title="Clinical Decision Support with LLM",
            url="http://example.org/paper-medical-core",
            abstract=(
                "Large language models support medical diagnosis and clinical decision workflows."
            ),
            source="mock",
            score=2.2,
        ),
        ReferenceCandidate(
            title="Hallucination Mitigation in Medical Assistants",
            url="http://example.org/paper-medical-hallucination",
            abstract=(
                "The paper studies hallucination mitigation and factual consistency in medical AI assistants."
            ),
            source="mock",
            score=2.1,
        ),
    ]
    docs = FetchTool().fetch(candidates)
    chunks = Chunker().chunk_documents(docs)

    evidence = EvidenceRetriever().retrieve(
        query="medical diagnosis llm",
        queries=[
            "clinical decision support large language model",
            "hallucination mitigation medical assistant",
        ],
        chunks=chunks,
    )

    assert len(evidence) >= 2
    assert all(item.retrievalMethod == "lexical_multi" for item in evidence)
    assert any("hallucination mitigation" in item.query.lower() for item in evidence)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `_DummyResponse`

- 定义位置：`tests/test_rag_components.py:40`
- 方法数量：`2`

#### 方法 `__init__`

**定义位置** `tests/test_rag_components.py:41`

**函数签名**
```python
def __init__(self, text: str, content_type: str = 'text/html; charset=utf-8', content: bytes | None = None) -> None
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `content_type` | `str` | `'text/html; charset=utf-8'` | 普通参数，具体语义请结合调用上下文理解。 |
| `content` | `bytes | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`self.text = text`。
- 2. 赋值：`self.headers = {'content-type': content_type}`。
- 3. 赋值：`self.content = content or text.encode('utf-8', errors='ignore')`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`encode`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(
        self,
        text: str,
        content_type: str = "text/html; charset=utf-8",
        content: bytes | None = None,
    ) -> None:
        self.text = text
        self.headers = {"content-type": content_type}
        self.content = content or text.encode("utf-8", errors="ignore")
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `raise_for_status`

**定义位置** `tests/test_rag_components.py:51`

**函数签名**
```python
def raise_for_status(self) -> None
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return None`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def raise_for_status(self) -> None:
        return None
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_reference_validator.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.schemas.generate -> ReferenceItem`
- `app.services.reference_validator -> validate_references`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_validate_references_with_valid_urls`

**定义位置** `tests/test_reference_validator.py:5`

**函数签名**
```python
def test_validate_references_with_valid_urls() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`refs = [ReferenceItem(title='Paper A', url='https://example.org/paper-a', doi=None, year=2025, source='mock'), ReferenceItem(title='Paper B', ur...`。
- 2. 赋值：`result = validate_references(refs)`。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。

**关键局部变量**
- `refs`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ReferenceItem`, `validate_references`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_validate_references_with_valid_urls() -> None:
    refs = [
        ReferenceItem(
            title="Paper A",
            url="https://example.org/paper-a",
            doi=None,
            year=2025,
            source="mock",
        ),
        ReferenceItem(
            title="Paper B",
            url="http://example.org/paper-b",
            doi=None,
            year=2024,
            source="mock",
        ),
    ]

    result = validate_references(refs)
    assert result.totalReferences == 2
    assert result.validUrlCount == 2
    assert result.validDoiCount == 0
    assert result.invalidReferenceCount == 0
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_validate_references_invalid_doi_and_url`

**定义位置** `tests/test_reference_validator.py:30`

**函数签名**
```python
def test_validate_references_invalid_doi_and_url() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`refs = [ReferenceItem(title='Bad Ref', url='not-a-url', doi='bad-doi', year=2022, source='mock')]`。
- 2. 赋值：`result = validate_references(refs)`。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。

**关键局部变量**
- `refs`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ReferenceItem`, `validate_references`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_validate_references_invalid_doi_and_url() -> None:
    refs = [
        ReferenceItem(
            title="Bad Ref",
            url="not-a-url",
            doi="bad-doi",
            year=2022,
            source="mock",
        )
    ]

    result = validate_references(refs)
    assert result.totalReferences == 1
    assert result.validUrlCount == 0
    assert result.validDoiCount == 0
    assert result.invalidReferenceCount == 1
    assert result.invalidReferences[0].title == "Bad Ref"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_regression_suite.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `json`
- `pathlib -> Path`
- `app.eval.regression_suite -> RegressionCase, evaluate_case_response, load_regression_cases, run_regression_suite`
- `app.schemas.generate -> ClaimEvidenceLink, EvidenceItem, GenerateResponse, GroundingValidation, ReferenceItem, ReferenceValidation, RunTrace, RunTraceStep`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_mock_response`

**定义位置** `tests/test_regression_suite.py:22`

**函数签名**
```python
def _mock_response() -> GenerateResponse
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`GenerateResponse`。

**执行流程（按源码顺序）**
- 1. 赋值：`tools = ['plan_queries', 'search_literature', 'rank_and_dedup', 'rerank_candidates', 'topic_filter', 'summarize_papers', 'fetch_content', 'chunk_...`。
- 2. 赋值：`trace = RunTrace(mode='react-lite', totalDurationMs=123, steps=[RunTraceStep(step=f'step-{name}', tool=name, status='success') for name in tools])`。
- 3. 返回结果：`return GenerateResponse(taskId='reg-case', status='success', report='report text', references=[ReferenceItem(title='Large Language Models for Cl...`。

**关键局部变量**
- `tools`、`trace`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ClaimEvidenceLink`, `EvidenceItem`, `GenerateResponse`, `GroundingValidation`, `ReferenceItem`, `ReferenceValidation`, `RunTrace`, `RunTraceStep`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _mock_response() -> GenerateResponse:
    tools = [
        "plan_queries",
        "search_literature",
        "rank_and_dedup",
        "rerank_candidates",
        "topic_filter",
        "summarize_papers",
        "fetch_content",
        "chunk_documents",
        "merge_chunks",
        "retrieve_evidence",
        "hybrid_rank",
        "react_decide_evidence_strategy",
        "rerank_evidence",
        "quality_gate",
        "write_report",
        "align_outputs_by_claims",
        "grounding_hard_gate",
        "validate_grounding",
        "validate_references",
    ]
    trace = RunTrace(
        mode="react-lite",
        totalDurationMs=123,
        steps=[
            RunTraceStep(step=f"step-{name}", tool=name, status="success")
            for name in tools
        ],
    )
    return GenerateResponse(
        taskId="reg-case",
        status="success",
        report="report text",
        references=[
            ReferenceItem(
                title="Large Language Models for Clinical Decision Support: A Review",
                url="https://example.org/paper/clinical-llm-review",
                year=2024,
                source="mock",
            )
        ],
        referenceCount=1,
        tokenUsage=100,
        message=None,
... # 省略 18 行 ...
        ],
        claimEvidenceMap=[
            ClaimEvidenceLink(
                claimId="C001",
                section="Current Research Landscape",
                claimText="Large Language Models for Clinical Decision Support: A Review: ...",
                evidenceIds=["chunk-001"],
                lineNumber=10,
                spanStart=0,
                spanEnd=10,
            )
        ],
        groundingValidation=GroundingValidation(
            claimsTotal=1,
            groundedClaims=1,
            ungroundedClaims=0,
            groundedRatio=1.0,
        ),
        runTrace=trace,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_load_regression_cases`

**定义位置** `tests/test_regression_suite.py:107`

**函数签名**
```python
def test_load_regression_cases() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`dataset = load_regression_cases('data/eval/regression_cases.json')`。
- 2. 执行 `Assert` 语句。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。

**关键局部变量**
- `dataset`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`len`, `load_regression_cases`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_load_regression_cases() -> None:
    dataset = load_regression_cases("data/eval/regression_cases.json")
    assert dataset.version
    assert len(dataset.cases) >= 20
    assert dataset.cases[0].id
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_evaluate_case_response_passes`

**定义位置** `tests/test_regression_suite.py:114`

**函数签名**
```python
def test_evaluate_case_response_passes() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`case = RegressionCase(id='case-001', topic='clinical decision support llm review', language='en', minReferenceCount=1, minGroundedRatio=0.9, min...`。
- 2. 赋值：`result = evaluate_case_response(case, _mock_response())`。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。

**关键局部变量**
- `case`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`RegressionCase`, `_mock_response`, `evaluate_case_response`, `len`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_evaluate_case_response_passes() -> None:
    case = RegressionCase(
        id="case-001",
        topic="clinical decision support llm review",
        language="en",
        minReferenceCount=1,
        minGroundedRatio=0.9,
        minRelevanceRatio=0.3,
    )
    result = evaluate_case_response(case, _mock_response())
    assert result.passed is True
    assert result.metrics is not None
    assert result.metrics.aligned_references is True
    assert len(result.required_tools_missing) == 0
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_run_regression_suite_writes_report`

**定义位置** `tests/test_regression_suite.py:130`

**函数签名**
```python
def test_run_regression_suite_writes_report(tmp_path: Path) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `tmp_path` | `Path` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`dataset_path = tmp_path / 'dataset.json'`。
- 2. 执行表达式：`dataset_path.write_text(json.dumps({'version': 'test', 'description': 'single-case', 'cases': [{'id': 'smoke-001', 'topic': '大语言模型在医疗诊断中的...`。
- 3. 赋值：`output_path = tmp_path / 'report.json'`。
- 4. 赋值：`report = run_regression_suite(dataset_path=dataset_path, output_path=output_path, deterministic=True, max_cases=1)`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `dataset_path`、`output_path`、`report`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`dumps`, `exists`, `len`, `run_regression_suite`, `write_text`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_run_regression_suite_writes_report(tmp_path: Path) -> None:
    dataset_path = tmp_path / "dataset.json"
    dataset_path.write_text(
        json.dumps(
            {
                "version": "test",
                "description": "single-case",
                "cases": [
                    {
                        "id": "smoke-001",
                        "topic": "大语言模型在医疗诊断中的应用",
                        "language": "zh",
                        "useExternalKnowledge": False,
                        "minReferenceCount": 1,
                        "minGroundedRatio": 0.5,
                        "minRelevanceRatio": 0.2,
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    output_path = tmp_path / "report.json"

    report = run_regression_suite(
        dataset_path=dataset_path,
        output_path=output_path,
        deterministic=True,
        max_cases=1,
    )
    assert output_path.exists()
    assert report["summary"]["totalCases"] == 1
    assert "results" in report
    assert len(report["results"]) == 1
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_retrieval_eval_suite.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `json`
- `pathlib -> Path`
- `app.eval.retrieval_eval_suite -> RetrievalEvalCase, evaluate_retrieval_case, load_retrieval_dataset, run_retrieval_eval_suite`

**结构概览**
- 顶层函数数量：`3`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_load_retrieval_dataset`

**定义位置** `tests/test_retrieval_eval_suite.py:12`

**函数签名**
```python
def test_load_retrieval_dataset() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`dataset = load_retrieval_dataset('data/eval/retrieval_cases.json')`。
- 2. 执行 `Assert` 语句。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。

**关键局部变量**
- `dataset`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`len`, `load_retrieval_dataset`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_load_retrieval_dataset() -> None:
    dataset = load_retrieval_dataset("data/eval/retrieval_cases.json")
    assert dataset.version
    assert len(dataset.documents) >= 5
    assert len(dataset.cases) >= 5
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_evaluate_retrieval_case_metrics`

**定义位置** `tests/test_retrieval_eval_suite.py:19`

**函数签名**
```python
def test_evaluate_retrieval_case_metrics() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`case = RetrievalEvalCase(id='ret-unit-001', query='medical diagnosis llm', relevantPaperIds=['p1', 'p3'], kValues=[1, 3, 5], minRecallAtMaxK=0.5...`。
- 2. 赋值：`result = evaluate_retrieval_case(case=case, ranked_papers=['p2', 'p3', 'p1', 'p4'], evidence_count=4)`。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。
- 5. 赋值：`metrics_at_3 = result.metrics.metrics_at_k['3']`。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。

**关键局部变量**
- `case`、`metrics_at_3`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`RetrievalEvalCase`, `evaluate_retrieval_case`, `float`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_evaluate_retrieval_case_metrics() -> None:
    case = RetrievalEvalCase(
        id="ret-unit-001",
        query="medical diagnosis llm",
        relevantPaperIds=["p1", "p3"],
        kValues=[1, 3, 5],
        minRecallAtMaxK=0.5,
        minMrrAtMaxK=0.3,
        minNdcgAtMaxK=0.4,
    )

    result = evaluate_retrieval_case(
        case=case,
        ranked_papers=["p2", "p3", "p1", "p4"],
        evidence_count=4,
    )

    assert result.passed is True
    assert result.metrics is not None
    metrics_at_3 = result.metrics.metrics_at_k["3"]
    assert metrics_at_3["hit"] is True
    assert metrics_at_3["recall"] == 1.0
    assert metrics_at_3["mrr"] == 0.5
    assert float(metrics_at_3["ndcg"]) > 0.6
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_run_retrieval_eval_suite_writes_report`

**定义位置** `tests/test_retrieval_eval_suite.py:45`

**函数签名**
```python
def test_run_retrieval_eval_suite_writes_report(tmp_path: Path) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `tmp_path` | `Path` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`dataset_path = tmp_path / 'retrieval_dataset.json'`。
- 2. 执行表达式：`dataset_path.write_text(json.dumps({'version': 'test', 'description': 'retrieval smoke', 'documents': [{'paperId': 'p_rel', 'title': 'Med...`。
- 3. 赋值：`output_path = tmp_path / 'retrieval_report.json'`。
- 4. 赋值：`report = run_retrieval_eval_suite(dataset_path=dataset_path, output_path=output_path, deterministic=True, max_cases=1)`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `dataset_path`、`output_path`、`report`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`dumps`, `exists`, `run_retrieval_eval_suite`, `write_text`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_run_retrieval_eval_suite_writes_report(tmp_path: Path) -> None:
    dataset_path = tmp_path / "retrieval_dataset.json"
    dataset_path.write_text(
        json.dumps(
            {
                "version": "test",
                "description": "retrieval smoke",
                "documents": [
                    {
                        "paperId": "p_rel",
                        "title": "Medical diagnosis with LLM",
                        "content": (
                            "Medical diagnosis support with large language models and "
                            "clinical workflow evidence."
                        ),
                    },
                    {
                        "paperId": "p_noise",
                        "title": "Noise topic",
                        "content": "Unrelated text about astrophysics and telescope optics.",
                    },
                ],
                "cases": [
                    {
                        "id": "ret-smoke-001",
                        "query": "clinical diagnosis support llm",
                        "relevantPaperIds": ["p_rel"],
                        "kValues": [1, 3],
                        "minRecallAtMaxK": 1.0,
                        "minMrrAtMaxK": 0.5,
                        "minNdcgAtMaxK": 0.5,
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    output_path = tmp_path / "retrieval_report.json"
    report = run_retrieval_eval_suite(
        dataset_path=dataset_path,
        output_path=output_path,
        deterministic=True,
        max_cases=1,
    )

    assert output_path.exists()
    assert report["summary"]["totalCases"] == 1
    assert report["summary"]["failedCases"] == 0
    assert report["chunksCount"] >= 1
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_retrieval_reranker.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.schemas.generate -> ReferenceCandidate`
- `app.services.retrieval_reranker -> rerank_candidates`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_candidate`

**定义位置** `tests/test_retrieval_reranker.py:5`

**函数签名**
```python
def _candidate(*, title: str, abstract: str, source: str, score: float, year: int | None) -> ReferenceCandidate
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `abstract` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `year` | `int | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`ReferenceCandidate`。

**执行流程（按源码顺序）**
- 1. 赋值：`slug = title.lower().replace(' ', '-')`。
- 2. 返回结果：`return ReferenceCandidate(title=title, url=f'https://example.org/paper/{slug}', source=source, abstract=abstract, score=score, year=year, matche...`。

**关键局部变量**
- `slug`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ReferenceCandidate`, `lower`, `replace`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _candidate(
    *,
    title: str,
    abstract: str,
    source: str,
    score: float,
    year: int | None,
) -> ReferenceCandidate:
    slug = title.lower().replace(" ", "-")
    return ReferenceCandidate(
        title=title,
        url=f"https://example.org/paper/{slug}",
        source=source,
        abstract=abstract,
        score=score,
        year=year,
        matchedQuery="q",
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_rerank_candidates_boosts_topic_and_domain_match`

**定义位置** `tests/test_retrieval_reranker.py:25`

**函数签名**
```python
def test_rerank_candidates_boosts_topic_and_domain_match() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`topic = '大语言模型在医疗诊断中的应用'`。
- 2. 赋值：`related = _candidate(title='Large Language Models for Clinical Decision Support', abstract='medical diagnosis and clinical workflows', source='arxi...`。
- 3. 赋值：`unrelated = _candidate(title='Carbon Neutral Policy Impact on New Energy Industry', abstract='investment and policy in new energy', source='arxiv', s...`。
- 4. 赋值：`ranked = rerank_candidates(topic=topic, candidates=[unrelated, related], limit=2)`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。

**关键局部变量**
- `ranked`、`related`、`topic`、`unrelated`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`_candidate`, `rerank_candidates`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_rerank_candidates_boosts_topic_and_domain_match() -> None:
    topic = "大语言模型在医疗诊断中的应用"
    related = _candidate(
        title="Large Language Models for Clinical Decision Support",
        abstract="medical diagnosis and clinical workflows",
        source="arxiv",
        score=3.2,
        year=2024,
    )
    unrelated = _candidate(
        title="Carbon Neutral Policy Impact on New Energy Industry",
        abstract="investment and policy in new energy",
        source="arxiv",
        score=3.8,
        year=2024,
    )

    ranked = rerank_candidates(topic=topic, candidates=[unrelated, related], limit=2)

    assert ranked[0].title == related.title
    assert ranked[0].score > ranked[1].score
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_rerank_candidates_prefers_real_source_over_mock_when_otherwise_equal`

**定义位置** `tests/test_retrieval_reranker.py:48`

**函数签名**
```python
def test_rerank_candidates_prefers_real_source_over_mock_when_otherwise_equal() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`topic = 'medical llm diagnosis'`。
- 2. 赋值：`arxiv_item = _candidate(title='Medical LLM Diagnosis Study', abstract='medical diagnosis study', source='arxiv', score=2.5, year=2024)`。
- 3. 赋值：`mock_item = _candidate(title='Medical LLM Diagnosis Study', abstract='medical diagnosis study', source='mock', score=2.5, year=2024)`。
- 4. 赋值：`ranked = rerank_candidates(topic=topic, candidates=[mock_item, arxiv_item], limit=2)`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。

**关键局部变量**
- `arxiv_item`、`mock_item`、`ranked`、`topic`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`_candidate`, `rerank_candidates`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_rerank_candidates_prefers_real_source_over_mock_when_otherwise_equal() -> None:
    topic = "medical llm diagnosis"
    arxiv_item = _candidate(
        title="Medical LLM Diagnosis Study",
        abstract="medical diagnosis study",
        source="arxiv",
        score=2.5,
        year=2024,
    )
    mock_item = _candidate(
        title="Medical LLM Diagnosis Study",
        abstract="medical diagnosis study",
        source="mock",
        score=2.5,
        year=2024,
    )

    ranked = rerank_candidates(topic=topic, candidates=[mock_item, arxiv_item], limit=2)

    assert ranked[0].source == "arxiv"
    assert ranked[0].score >= ranked[1].score
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_rerank_candidates_respects_limit_and_desc_order`

**定义位置** `tests/test_retrieval_reranker.py:71`

**函数签名**
```python
def test_rerank_candidates_respects_limit_and_desc_order() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`topic = 'medical llm diagnosis'`。
- 2. 赋值：`candidates = [_candidate(title=f'Paper {idx}', abstract='medical diagnosis', source='arxiv', score=float(10 - idx), year=2025 - idx) for idx in range(6)]`。
- 3. 赋值：`ranked = rerank_candidates(topic=topic, candidates=candidates, limit=3)`。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。

**关键局部变量**
- `candidates`、`ranked`、`topic`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`_candidate`, `float`, `len`, `range`, `rerank_candidates`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_rerank_candidates_respects_limit_and_desc_order() -> None:
    topic = "medical llm diagnosis"
    candidates = [
        _candidate(
            title=f"Paper {idx}",
            abstract="medical diagnosis",
            source="arxiv",
            score=float(10 - idx),
            year=2025 - idx,
        )
        for idx in range(6)
    ]

    ranked = rerank_candidates(topic=topic, candidates=candidates, limit=3)

    assert len(ranked) == 3
    assert ranked[0].score >= ranked[1].score >= ranked[2].score
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_search_tool.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.core.config -> get_settings`
- `app.schemas.generate -> ReferenceCandidate`
- `app.tools.providers.arxiv_provider -> ArxivSearchProvider`
- `app.tools.providers.mock_provider -> MockSearchProvider`
- `app.tools.search_tool -> SearchTool`

**结构概览**
- 顶层函数数量：`7`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_reset_settings_cache`

**定义位置** `tests/test_search_tool.py:8`

**函数签名**
```python
def _reset_settings_cache() -> None
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _reset_settings_cache() -> None:
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_candidate`

**定义位置** `tests/test_search_tool.py:12`

**函数签名**
```python
def _candidate(*, title: str, source: str, score: float, url: str | None = None, year: int | None = 2025) -> ReferenceCandidate
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `url` | `str | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |
| `year` | `int | None` | `2025` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`ReferenceCandidate`。

**执行流程（按源码顺序）**
- 1. 赋值：`safe_url = url or f"https://example.org/paper/{title.lower().replace(' ', '-')}"`。
- 2. 返回结果：`return ReferenceCandidate(title=title, url=safe_url, doi=None, year=year, source=source, abstract=f'abstract of {title}', score=score, matchedQu...`。

**关键局部变量**
- `safe_url`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ReferenceCandidate`, `lower`, `replace`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _candidate(
    *,
    title: str,
    source: str,
    score: float,
    url: str | None = None,
    year: int | None = 2025,
) -> ReferenceCandidate:
    safe_url = url or f"https://example.org/paper/{title.lower().replace(' ', '-')}"
    return ReferenceCandidate(
        title=title,
        url=safe_url,
        doi=None,
        year=year,
        source=source,
        abstract=f"abstract of {title}",
        score=score,
        matchedQuery="query",
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_search_tool_mock_mode`

**定义位置** `tests/test_search_tool.py:33`

**函数签名**
```python
def test_search_tool_mock_mode(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('SEARCH_MODE', 'mock')`。
- 2. 执行表达式：`_reset_settings_cache()`。
- 3. 赋值：`tool = SearchTool()`。
- 4. 赋值：`results = tool.search(queries=['大语言模型 医疗 诊断'], depth=5)`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `results`、`tool`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`SearchTool`, `_reset_settings_cache`, `all`, `search`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_search_tool_mock_mode(monkeypatch) -> None:
    monkeypatch.setenv("SEARCH_MODE", "mock")
    _reset_settings_cache()

    tool = SearchTool()
    results = tool.search(queries=["大语言模型 医疗 诊断"], depth=5)

    assert results
    assert all(item.source == "mock" for item in results)
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_search_tool_arxiv_fallback_to_mock`

**定义位置** `tests/test_search_tool.py:45`

**函数签名**
```python
def test_search_tool_arxiv_fallback_to_mock(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('SEARCH_MODE', 'arxiv')`。
- 2. 执行表达式：`monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')`。
- 3. 执行表达式：`_reset_settings_cache()`。
- 4. 定义内部函数：`_no_result`（延迟到调用时执行）。
- 5. 执行表达式：`monkeypatch.setattr(ArxivSearchProvider, 'search', _no_result)`。
- 6. 赋值：`tool = SearchTool()`。
- 7. 赋值：`results = tool.search(queries=['large language model diagnosis'], depth=5)`。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `results`、`tool`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`SearchTool`, `_reset_settings_cache`, `any`, `search`, `setattr`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_search_tool_arxiv_fallback_to_mock(monkeypatch) -> None:
    monkeypatch.setenv("SEARCH_MODE", "arxiv")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    _reset_settings_cache()

    def _no_result(self, query: str, depth: int):  # noqa: ANN001
        return []

    monkeypatch.setattr(ArxivSearchProvider, "search", _no_result)
    tool = SearchTool()
    results = tool.search(queries=["large language model diagnosis"], depth=5)

    assert results
    assert any(item.source == "mock" for item in results)
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_search_tool_hybrid_prefers_arxiv_when_enough`

**定义位置** `tests/test_search_tool.py:62`

**函数签名**
```python
def test_search_tool_hybrid_prefers_arxiv_when_enough(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('SEARCH_MODE', 'hybrid')`。
- 2. 执行表达式：`monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')`。
- 3. 执行表达式：`_reset_settings_cache()`。
- 4. 赋值：`call_count = {'mock': 0}`。
- 5. 定义内部函数：`_arxiv_enough`（延迟到调用时执行）。
- 6. 定义内部函数：`_mock_should_not_be_called`（延迟到调用时执行）。
- 7. 执行表达式：`monkeypatch.setattr(ArxivSearchProvider, 'search', _arxiv_enough)`。
- 8. 执行表达式：`monkeypatch.setattr(MockSearchProvider, 'search', _mock_should_not_be_called)`。
- 9. 赋值：`tool = SearchTool()`。
- 10. 赋值：`results = tool.search(queries=['large language model diagnosis'], depth=5)`。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。
- 13. 执行 `Assert` 语句。
- 14. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `call_count`、`results`、`tool`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`SearchTool`, `_candidate`, `_reset_settings_cache`, `all`, `len`, `range`, `search`, `setattr`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_search_tool_hybrid_prefers_arxiv_when_enough(monkeypatch) -> None:
    monkeypatch.setenv("SEARCH_MODE", "hybrid")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    _reset_settings_cache()

    call_count = {"mock": 0}

    def _arxiv_enough(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(title=f"arxiv-paper-{idx}", source="arxiv", score=9.0 - idx)
            for idx in range(depth)
        ]

    def _mock_should_not_be_called(self, query: str, depth: int):  # noqa: ANN001
        call_count["mock"] += 1
        return [_candidate(title="mock-fallback", source="mock", score=8.0)]

    monkeypatch.setattr(ArxivSearchProvider, "search", _arxiv_enough)
    monkeypatch.setattr(MockSearchProvider, "search", _mock_should_not_be_called)

    tool = SearchTool()
    results = tool.search(queries=["large language model diagnosis"], depth=5)

    assert len(results) == 5
    assert all(item.source == "arxiv" for item in results)
    assert call_count["mock"] == 0
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_search_tool_hybrid_backfills_with_mock_when_arxiv_insufficient`

**定义位置** `tests/test_search_tool.py:91`

**函数签名**
```python
def test_search_tool_hybrid_backfills_with_mock_when_arxiv_insufficient(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('SEARCH_MODE', 'hybrid')`。
- 2. 执行表达式：`monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')`。
- 3. 执行表达式：`monkeypatch.setenv('SEARCH_MIN_SCORE', '0.0')`。
- 4. 执行表达式：`_reset_settings_cache()`。
- 5. 定义内部函数：`_arxiv_partial`（延迟到调用时执行）。
- 6. 定义内部函数：`_mock_fill`（延迟到调用时执行）。
- 7. 执行表达式：`monkeypatch.setattr(ArxivSearchProvider, 'search', _arxiv_partial)`。
- 8. 执行表达式：`monkeypatch.setattr(MockSearchProvider, 'search', _mock_fill)`。
- 9. 赋值：`tool = SearchTool()`。
- 10. 赋值：`results = tool.search(queries=['large language model diagnosis'], depth=5)`。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。
- 13. 执行 `Assert` 语句。
- 14. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `results`、`tool`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`SearchTool`, `_candidate`, `_reset_settings_cache`, `len`, `range`, `search`, `setattr`, `setenv`, `sum`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_search_tool_hybrid_backfills_with_mock_when_arxiv_insufficient(monkeypatch) -> None:
    monkeypatch.setenv("SEARCH_MODE", "hybrid")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    monkeypatch.setenv("SEARCH_MIN_SCORE", "0.0")
    _reset_settings_cache()

    def _arxiv_partial(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(title="arxiv-a", source="arxiv", score=8.8),
            _candidate(title="arxiv-b", source="arxiv", score=8.4),
        ]

    def _mock_fill(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(title=f"mock-{idx}", source="mock", score=7.5 - idx * 0.1)
            for idx in range(depth)
        ]

    monkeypatch.setattr(ArxivSearchProvider, "search", _arxiv_partial)
    monkeypatch.setattr(MockSearchProvider, "search", _mock_fill)

    tool = SearchTool()
    results = tool.search(queries=["large language model diagnosis"], depth=5)

    assert len(results) == 5
    assert sum(1 for item in results if item.source == "arxiv") == 2
    assert sum(1 for item in results if item.source == "mock") == 3
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_search_tool_hybrid_dedup_prefers_real_source_on_collision`

**定义位置** `tests/test_search_tool.py:121`

**函数签名**
```python
def test_search_tool_hybrid_dedup_prefers_real_source_on_collision(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('SEARCH_MODE', 'hybrid')`。
- 2. 执行表达式：`monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')`。
- 3. 执行表达式：`monkeypatch.setenv('SEARCH_MIN_SCORE', '0.0')`。
- 4. 执行表达式：`_reset_settings_cache()`。
- 5. 赋值：`shared_url = 'https://example.org/paper/medical-llm'`。
- 6. 定义内部函数：`_arxiv_one`（延迟到调用时执行）。
- 7. 定义内部函数：`_mock_duplicate`（延迟到调用时执行）。
- 8. 执行表达式：`monkeypatch.setattr(ArxivSearchProvider, 'search', _arxiv_one)`。
- 9. 执行表达式：`monkeypatch.setattr(MockSearchProvider, 'search', _mock_duplicate)`。
- 10. 赋值：`tool = SearchTool()`。
- 11. 赋值：`results = tool.search(queries=['medical llm'], depth=3)`。
- 12. 执行 `Assert` 语句。
- 13. 赋值：`kept = [item for item in results if item.url == shared_url]`。
- 14. 执行 `Assert` 语句。
- 15. 执行 `Assert` 语句。
- 16. 执行表达式：`_reset_settings_cache()`。

**关键局部变量**
- `kept`、`results`、`shared_url`、`tool`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`SearchTool`, `_candidate`, `_reset_settings_cache`, `len`, `search`, `setattr`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_search_tool_hybrid_dedup_prefers_real_source_on_collision(monkeypatch) -> None:
    monkeypatch.setenv("SEARCH_MODE", "hybrid")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    monkeypatch.setenv("SEARCH_MIN_SCORE", "0.0")
    _reset_settings_cache()

    shared_url = "https://example.org/paper/medical-llm"

    def _arxiv_one(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(
                title="Medical LLM Paper",
                source="arxiv",
                score=4.5,
                url=shared_url,
            )
        ]

    def _mock_duplicate(self, query: str, depth: int):  # noqa: ANN001
        return [
            _candidate(
                title="Medical LLM Paper",
                source="mock",
                score=9.5,
                url=shared_url,
            ),
            _candidate(title="another-mock", source="mock", score=7.0),
        ][:depth]

    monkeypatch.setattr(ArxivSearchProvider, "search", _arxiv_one)
    monkeypatch.setattr(MockSearchProvider, "search", _mock_duplicate)

    tool = SearchTool()
    results = tool.search(queries=["medical llm"], depth=3)

    assert len(results) >= 2
    kept = [item for item in results if item.url == shared_url]
    assert kept
    assert kept[0].source == "arxiv"
    _reset_settings_cache()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_skill_registry_layer.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `pytest`
- `app.schemas.generate -> ReferenceItem`
- `app.skills.base -> SkillDescriptor`
- `app.skills.factory -> build_default_skill_registry`
- `app.skills.registry -> SkillExecutionError, SkillRegistry`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_skill_registry_register_execute_and_as_tool_handler`

**定义位置** `tests/test_skill_registry_layer.py:9`

**函数签名**
```python
def test_skill_registry_register_execute_and_as_tool_handler() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`registry = SkillRegistry()`。
- 2. 执行表达式：`registry.register(SkillDescriptor(name='math.add_one', description='Add one to integer.', input_keys=('value',)), lambda value: value + 1)`。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。
- 5. 赋值：`tool_handler = registry.as_tool_handler('math.add_one')`。
- 6. 执行 `Assert` 语句。

**关键局部变量**
- `registry`、`tool_handler`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`SkillDescriptor`, `SkillRegistry`, `as_tool_handler`, `execute`, `has`, `register`, `tool_handler`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_skill_registry_register_execute_and_as_tool_handler() -> None:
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_skill_registry_unknown_and_wrapped_errors`

**定义位置** `tests/test_skill_registry_layer.py:27`

**函数签名**
```python
def test_skill_registry_unknown_and_wrapped_errors() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`registry = SkillRegistry()`。
- 2. 执行表达式：`registry.register(SkillDescriptor(name='boom', description='raise'), lambda: 1 / 0)`。
- 3. 上下文管理：`with pytest.raises(ValueError)`。
- 4. 上下文管理：`with pytest.raises(SkillExecutionError)`。

**关键局部变量**
- `registry`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`SkillDescriptor`, `SkillRegistry`, `execute`, `raises`, `register`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_skill_registry_unknown_and_wrapped_errors() -> None:
    registry = SkillRegistry()
    registry.register(
        SkillDescriptor(name="boom", description="raise"),
        lambda: 1 / 0,
    )

    with pytest.raises(ValueError):
        registry.execute("missing.skill", {})

    with pytest.raises(SkillExecutionError):
        registry.execute("boom", {})
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_default_skill_registry_contains_required_core_skills`

**定义位置** `tests/test_skill_registry_layer.py:41`

**函数签名**
```python
def test_default_skill_registry_contains_required_core_skills() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`registry = build_default_skill_registry()`。
- 2. 赋值：`names = {item.name for item in registry.list_descriptors()}`。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 赋值：`validation = registry.execute('validate.references', {'references': [ReferenceItem(title='Paper A', url='https://example.org/paper-a', doi=None, year=...`。
- 13. 执行 `Assert` 语句。
- 14. 执行 `Assert` 语句。

**关键局部变量**
- `names`、`registry`、`validation`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ReferenceItem`, `build_default_skill_registry`, `execute`, `list_descriptors`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_default_skill_registry_contains_required_core_skills() -> None:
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_default_skill_registry_can_register_agent_generate_skill`

**定义位置** `tests/test_skill_registry_layer.py:73`

**函数签名**
```python
def test_default_skill_registry_can_register_agent_generate_skill() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 定义内部函数：`_fake_agent_runner`（延迟到调用时执行）。
- 2. 赋值：`registry = build_default_skill_registry(agent_runner=_fake_agent_runner)`。
- 3. 赋值：`names = {item.name for item in registry.list_descriptors()}`。
- 4. 执行 `Assert` 语句。
- 5. 赋值：`result = registry.execute('agent.generate_report', {'taskId': 'skill-agent-001', 'topic': 'medical llm diagnosis', 'language': 'en', 'maxReference...`。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。

**关键局部变量**
- `names`、`registry`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`build_default_skill_registry`, `execute`, `list_descriptors`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_default_skill_registry_can_register_agent_generate_skill() -> None:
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
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_tool_registry.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `pytest`
- `app.tools.contract -> ToolContract, ToolPlanStep`
- `app.tools.registry -> ToolExecutionError, ToolRegistry`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_tool_registry_execute_success`

**定义位置** `tests/test_tool_registry.py:7`

**函数签名**
```python
def test_tool_registry_execute_success() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`registry = ToolRegistry()`。
- 2. 执行表达式：`registry.register('add', lambda a, b: a + b)`。
- 3. 赋值：`(result, record) = registry.execute('add', step='Action: add numbers', input_summary='a=1,b=2', state={'iteration': 1}, kwargs={'a': 1, 'b': 2}, output_summ...`。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。

**关键局部变量**
- `record`、`registry`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ToolRegistry`, `execute`, `register`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_tool_registry_execute_success() -> None:
    registry = ToolRegistry()
    registry.register("add", lambda a, b: a + b)

    result, record = registry.execute(
        "add",
        step="Action: add numbers",
        input_summary="a=1,b=2",
        state={"iteration": 1},
        kwargs={"a": 1, "b": 2},
        output_summarizer=lambda out: f"sum={out}",
    )

    assert result == 3
    assert record.tool == "add"
    assert record.status == "success"
    assert record.output_summary == "sum=3"
    assert record.state == {"iteration": 1}
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_tool_registry_execute_failure`

**定义位置** `tests/test_tool_registry.py:27`

**函数签名**
```python
def test_tool_registry_execute_failure() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`registry = ToolRegistry()`。
- 2. 执行表达式：`registry.register('boom', lambda: 1 / 0)`。
- 3. 上下文管理：`with pytest.raises(ToolExecutionError)`。
- 4. 执行 `Assert` 语句。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。

**关键局部变量**
- `exc`、`registry`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ToolRegistry`, `execute`, `raises`, `register`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_tool_registry_execute_failure() -> None:
    registry = ToolRegistry()
    registry.register("boom", lambda: 1 / 0)

    with pytest.raises(ToolExecutionError) as exc:
        registry.execute(
            "boom",
            step="Action: raise error",
            input_summary="none",
            state={"iteration": 1},
            kwargs={},
        )
    assert exc.value.record.tool == "boom"
    assert exc.value.record.status == "failed"
    assert exc.value.record.error
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_tool_registry_contract_validation`

**定义位置** `tests/test_tool_registry.py:44`

**函数签名**
```python
def test_tool_registry_contract_validation() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`registry = ToolRegistry()`。
- 2. 执行表达式：`registry.register_contract(ToolContract(name='needs_input', description='requires a and b', input_keys=('a', 'b')), lambda a, b: a + b)`。
- 3. 上下文管理：`with pytest.raises(ValueError)`。

**关键局部变量**
- `registry`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ToolContract`, `ToolRegistry`, `execute`, `raises`, `register_contract`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_tool_registry_contract_validation() -> None:
    registry = ToolRegistry()
    registry.register_contract(
        ToolContract(
            name="needs_input",
            description="requires a and b",
            input_keys=("a", "b"),
        ),
        lambda a, b: a + b,
    )
    with pytest.raises(ValueError):
        registry.execute(
            "needs_input",
            step="Action: missing input",
            input_summary="a only",
            state=None,
            kwargs={"a": 1},
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_tool_registry_declarative_plan_and_metrics`

**定义位置** `tests/test_tool_registry.py:64`

**函数签名**
```python
def test_tool_registry_declarative_plan_and_metrics() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`registry = ToolRegistry()`。
- 2. 执行表达式：`registry.register('add', lambda a, b: a + b)`。
- 3. 执行表达式：`registry.register('mul', lambda x, y: x * y)`。
- 4. 赋值：`(runtime, records) = registry.run_plan([ToolPlanStep(id='sum', tool='add', step='Action: add', kwargs={'a': 2, 'b': 3}, output_key='sum'), ToolPlanStep(id='pr...`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 赋值：`metrics = registry.snapshot_metrics()`。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。

**关键局部变量**
- `metrics`、`records`、`registry`、`runtime`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ToolPlanStep`, `ToolRegistry`, `all`, `len`, `register`, `run_plan`, `snapshot_metrics`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_tool_registry_declarative_plan_and_metrics() -> None:
    registry = ToolRegistry()
    registry.register("add", lambda a, b: a + b)
    registry.register("mul", lambda x, y: x * y)

    runtime, records = registry.run_plan(
        [
            ToolPlanStep(
                id="sum",
                tool="add",
                step="Action: add",
                kwargs={"a": 2, "b": 3},
                output_key="sum",
            ),
            ToolPlanStep(
                id="product",
                tool="mul",
                step="Action: multiply",
                kwargs=lambda ctx: {"x": ctx["sum"], "y": 4},
                output_key="product",
            ),
        ]
    )

    assert runtime["sum"] == 5
    assert runtime["product"] == 20
    assert len(records) == 2
    assert all(item.status == "success" for item in records)

    metrics = registry.snapshot_metrics()
    assert metrics["add"]["calls"] == 1
    assert metrics["mul"]["calls"] == 1
    assert metrics["add"]["errorRatio"] == 0.0
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_tools_api.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `fastapi.testclient -> TestClient`
- `app.main -> app`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `test_tools_metrics_after_generate_and_reset`

**定义位置** `tests/test_tools_api.py:6`

**函数签名**
```python
def test_tools_metrics_after_generate_and_reset() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`client = TestClient(app)`。
- 2. 赋值：`reset_response = client.post('/tools/metrics/reset')`。
- 3. 执行 `Assert` 语句。
- 4. 执行 `Assert` 语句。
- 5. 赋值：`payload = {'taskId': 'task-tools-metrics-001', 'topic': '大语言模型在医疗诊断中的应用', 'language': 'zh', 'maxReferences': 10, 'searchDepth': 8}`。
- 6. 赋值：`response = client.post('/generate', json=payload)`。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 赋值：`metrics_response = client.get('/tools/metrics')`。
- 10. 执行 `Assert` 语句。
- 11. 赋值：`body = metrics_response.json()`。
- 12. 执行 `Assert` 语句。
- 13. 执行 `Assert` 语句。
- 14. 执行 `Assert` 语句。
- 15. 执行 `Assert` 语句。

**关键局部变量**
- `body`、`client`、`metrics_response`、`payload`、`reset_response`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`TestClient`, `get`, `json`, `post`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_tools_metrics_after_generate_and_reset() -> None:
    client = TestClient(app)

    reset_response = client.post("/tools/metrics/reset")
    assert reset_response.status_code == 200
    assert reset_response.json()["status"] == "success"

    payload = {
        "taskId": "task-tools-metrics-001",
        "topic": "大语言模型在医疗诊断中的应用",
        "language": "zh",
        "maxReferences": 10,
        "searchDepth": 8,
    }
    response = client.post("/generate", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    metrics_response = client.get("/tools/metrics")
    assert metrics_response.status_code == 200
    body = metrics_response.json()
    assert body["status"] == "success"
    assert "metrics" in body
    assert body["metrics"]["plan_queries"]["calls"] >= 1
    assert body["metrics"]["search_literature"]["calls"] >= 1
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_vector_multi_query.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `app.core.config -> get_settings`
- `app.orchestrator.pipeline -> AgentOrchestrator`
- `app.schemas.generate -> EvidenceItem`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_evidence`

**定义位置** `tests/test_vector_multi_query.py:6`

**函数签名**
```python
def _evidence(*, chunk_id: str, paper_id: str, title: str, query: str, score: float) -> EvidenceItem
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `chunk_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `paper_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`EvidenceItem`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return EvidenceItem(chunkId=chunk_id, paperId=paper_id, title=title, url=f'https://example.org/{paper_id}', doi=None, year=2024, source='arxiv',...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`EvidenceItem`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _evidence(
    *,
    chunk_id: str,
    paper_id: str,
    title: str,
    query: str,
    score: float,
) -> EvidenceItem:
    return EvidenceItem(
        chunkId=chunk_id,
        paperId=paper_id,
        title=title,
        url=f"https://example.org/{paper_id}",
        doi=None,
        year=2024,
        source="arxiv",
        query=query,
        score=score,
        snippet=f"snippet for {title}",
        retrievalMethod="vector",
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_vector_search_multi_query_fusion`

**定义位置** `tests/test_vector_multi_query.py:29`

**函数签名**
```python
def test_vector_search_multi_query_fusion(monkeypatch) -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `monkeypatch` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`monkeypatch.setenv('VECTOR_RETRIEVAL_ENABLED', 'true')`。
- 2. 执行表达式：`monkeypatch.setenv('QWEN_API_KEY', 'dummy-key')`。
- 3. 执行表达式：`monkeypatch.setenv('RAG_MULTI_QUERY_ENABLED', 'true')`。
- 4. 执行表达式：`monkeypatch.setenv('RAG_MULTI_QUERY_MAX_QUERIES', '3')`。
- 5. 执行表达式：`monkeypatch.setenv('VECTOR_TOP_K', '6')`。
- 6. 执行表达式：`monkeypatch.setenv('RAG_MIN_SCORE', '0.0')`。
- 7. 执行表达式：`get_settings.cache_clear()`。
- 8. 赋值：`orchestrator = AgentOrchestrator()`。
- 9. 执行表达式：`monkeypatch.setattr(orchestrator.embedding_client, 'embed_texts', lambda texts: [[float(index + 1)] for index, _ in enumerate(texts)])`。
- 10. 定义内部函数：`_fake_search`（延迟到调用时执行）。
- 11. 执行表达式：`monkeypatch.setattr(orchestrator.vector_store, 'search', _fake_search)`。
- 12. 赋值：`results = orchestrator._vector_search(query='medical llm diagnosis', queries=['clinical decision support', 'hallucination mitigation'])`。
- 13. 执行 `Assert` 语句。
- 14. 执行 `Assert` 语句。
- 15. 执行 `Assert` 语句。
- 16. 赋值：`by_chunk = {item.chunkId: item for item in results}`。
- 17. 执行 `Assert` 语句。
- 18. 执行 `Assert` 语句。

**关键局部变量**
- `by_chunk`、`orchestrator`、`results`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`AgentOrchestrator`, `_evidence`, `_vector_search`, `all`, `cache_clear`, `enumerate`, `float`, `len`, `lower`, `setattr`, `setenv`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_vector_search_multi_query_fusion(monkeypatch) -> None:
    monkeypatch.setenv("VECTOR_RETRIEVAL_ENABLED", "true")
    monkeypatch.setenv("QWEN_API_KEY", "dummy-key")
    monkeypatch.setenv("RAG_MULTI_QUERY_ENABLED", "true")
    monkeypatch.setenv("RAG_MULTI_QUERY_MAX_QUERIES", "3")
    monkeypatch.setenv("VECTOR_TOP_K", "6")
    monkeypatch.setenv("RAG_MIN_SCORE", "0.0")
    get_settings.cache_clear()

    orchestrator = AgentOrchestrator()

    monkeypatch.setattr(
        orchestrator.embedding_client,
        "embed_texts",
        lambda texts: [[float(index + 1)] for index, _ in enumerate(texts)],
    )

    def _fake_search(*, query: str, query_vector: list[float], limit: int):
        if "clinical" in query.lower():
            return [
                _evidence(
                    chunk_id="chunk-1",
                    paper_id="paper-1",
                    title="Clinical Decision Support",
                    query=query,
                    score=0.95,
                ),
                _evidence(
                    chunk_id="chunk-3",
                    paper_id="paper-3",
                    title="Evaluation Methods",
                    query=query,
                    score=0.5,
                ),
            ][:limit]
        if "hallucination" in query.lower():
            return [
                _evidence(
                    chunk_id="chunk-2",
                    paper_id="paper-2",
                    title="Hallucination Mitigation",
                    query=query,
                    score=0.92,
                ),
                _evidence(
... # 省略 18 行 ...
                title="Hallucination Mitigation",
                query=query,
                score=0.63,
            ),
        ][:limit]

    monkeypatch.setattr(orchestrator.vector_store, "search", _fake_search)

    results = orchestrator._vector_search(
        query="medical llm diagnosis",
        queries=["clinical decision support", "hallucination mitigation"],
    )

    assert len(results) >= 2
    assert all(item.retrievalMethod == "vector_multi" for item in results)
    assert results[0].score >= results[1].score

    by_chunk = {item.chunkId: item for item in results}
    assert by_chunk["chunk-1"].query == "clinical decision support"
    assert by_chunk["chunk-2"].query == "hallucination mitigation"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `tests/test_write_tool_grounding.py`

**文件用途**
测试文件，验证对应业务模块在正常路径和边界路径下的行为。

**关键依赖导入（节选）**
- `pytest`
- `app.core.config -> get_settings`
- `app.schemas.generate -> EvidenceItem, ReferenceSummary`
- `app.tools.write_tool -> WriteTool`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_clear_settings_cache`

**定义位置** `tests/test_write_tool_grounding.py:9`

**函数签名**
```python
def _clear_settings_cache() -> None
```

**作用说明**
测试辅助函数：为多个测试用例复用构造逻辑。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`get_settings.cache_clear()`。
- 2. 执行表达式：`(yield)`。
- 3. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`, `fixture`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _clear_settings_cache() -> None:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_write_tool_binds_claims_to_evidence`

**定义位置** `tests/test_write_tool_grounding.py:15`

**函数签名**
```python
def test_write_tool_binds_claims_to_evidence() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`summaries = [ReferenceSummary(title='Large Language Models for Clinical Decision Support: A Review', method='This survey reviews clinical decision su...`。
- 2. 赋值：`evidence = [EvidenceItem(chunkId='chunk-001', paperId='paper-001', title='Large Language Models for Clinical Decision Support: A Review', url='https...`。
- 3. 赋值：`payload = WriteTool().write(topic='大语言模型在医疗诊断中的应用', language='zh', summaries=summaries, evidence=evidence)`。
- 4. 赋值：`report = str(payload['report'])`。
- 5. 赋值：`claim_map = payload['claimEvidenceMap']`。
- 6. 执行 `Assert` 语句。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。
- 12. 执行 `Assert` 语句。
- 13. 执行 `Assert` 语句。
- 14. 执行 `Assert` 语句。

**关键局部变量**
- `claim_map`、`evidence`、`payload`、`report`、`summaries`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`EvidenceItem`, `ReferenceSummary`, `WriteTool`, `isinstance`, `len`, `str`, `write`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_write_tool_binds_claims_to_evidence() -> None:
    summaries = [
        ReferenceSummary(
            title="Large Language Models for Clinical Decision Support: A Review",
            method="This survey reviews clinical decision support workflows.",
            contribution="This work contributes evidence for medical diagnosis support.",
            conclusion="Useful in clinical settings.",
            limitation="Abstract-level summary only.",
            citation="Large Language Models for Clinical Decision Support: A Review (2024)",
            url="https://example.org/paper/clinical-llm-review",
            doi=None,
            year=2024,
            source="mock",
        )
    ]
    evidence = [
        EvidenceItem(
            chunkId="chunk-001",
            paperId="paper-001",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/paper/clinical-llm-review",
            doi=None,
            year=2024,
            source="mock",
            query="大语言模型在医疗诊断中的应用",
            score=0.88,
            snippet="This survey reviews large language model applications in clinical decision support.",
        )
    ]

    payload = WriteTool().write(
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        summaries=summaries,
        evidence=evidence,
    )
    report = str(payload["report"])
    claim_map = payload["claimEvidenceMap"]

    assert "[E1]" in report
    assert isinstance(claim_map, list)
    assert len(claim_map) >= 1
    assert claim_map[0]["evidenceIds"] == ["chunk-001"]
    assert claim_map[0]["lineNumber"] >= 1
    assert claim_map[0]["spanStart"] is not None
    assert claim_map[0]["spanEnd"] is not None
    assert report[claim_map[0]["spanStart"] : claim_map[0]["spanEnd"]] == claim_map[0]["claimText"]
    assert payload["claimsTotal"] == payload["groundedClaims"]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_write_tool_strict_binding_drops_unmatched_summary_claims`

**定义位置** `tests/test_write_tool_grounding.py:65`

**函数签名**
```python
def test_write_tool_strict_binding_drops_unmatched_summary_claims() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`summaries = [ReferenceSummary(title='Large Language Models for Clinical Decision Support: A Review', method='Clinical decision support workflows.', c...`。
- 2. 赋值：`evidence = [EvidenceItem(chunkId='chunk-001', paperId='paper-001', title='Large Language Models for Clinical Decision Support: A Review', url='https...`。
- 3. 赋值：`payload = WriteTool().write(topic='large language model medical diagnosis', language='en', summaries=summaries, evidence=evidence)`。
- 4. 赋值：`report = str(payload['report'])`。
- 5. 赋值：`claim_map = payload['claimEvidenceMap']`。
- 6. 赋值：`claim_texts = [item['claimText'] for item in claim_map]`。
- 7. 执行 `Assert` 语句。
- 8. 执行 `Assert` 语句。
- 9. 执行 `Assert` 语句。
- 10. 执行 `Assert` 语句。
- 11. 执行 `Assert` 语句。

**关键局部变量**
- `claim_map`、`claim_texts`、`evidence`、`payload`、`report`、`summaries`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`EvidenceItem`, `ReferenceSummary`, `WriteTool`, `all`, `len`, `str`, `write`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_write_tool_strict_binding_drops_unmatched_summary_claims() -> None:
    summaries = [
        ReferenceSummary(
            title="Large Language Models for Clinical Decision Support: A Review",
            method="Clinical decision support workflows.",
            contribution="Evidence for medical diagnosis support.",
            conclusion="Useful in clinical settings.",
            limitation="Abstract-level summary only.",
            citation="Large Language Models for Clinical Decision Support: A Review (2024)",
            url="https://example.org/paper/clinical-llm-review",
            doi=None,
            year=2024,
            source="mock",
        ),
        ReferenceSummary(
            title="Reinforcement Learning Meets Large Language Models",
            method="RL alignment for generic agent tasks.",
            contribution="Improves alignment in broad tasks.",
            conclusion="General progress in RLHF.",
            limitation="Limited to non-medical evaluations.",
            citation="Reinforcement Learning Meets Large Language Models (2025)",
            url="https://example.org/paper/rl-llm-survey",
            doi=None,
            year=2025,
            source="mock",
        ),
    ]
    evidence = [
        EvidenceItem(
            chunkId="chunk-001",
            paperId="paper-001",
            title="Large Language Models for Clinical Decision Support: A Review",
            url="https://example.org/paper/clinical-llm-review",
            doi=None,
            year=2024,
            source="mock",
            query="large language model medical diagnosis",
            score=0.88,
            snippet="This survey reviews large language model applications in clinical decision support.",
        )
    ]

    payload = WriteTool().write(
        topic="large language model medical diagnosis",
        language="en",
        summaries=summaries,
        evidence=evidence,
    )

    report = str(payload["report"])
    claim_map = payload["claimEvidenceMap"]
    claim_texts = [item["claimText"] for item in claim_map]

    assert len(claim_map) == 2
    assert all("Reinforcement Learning Meets Large Language Models" not in text for text in claim_texts)
    assert "- [2] Reinforcement Learning Meets Large Language Models: " not in report
    assert payload["claimsTotal"] == 2
    assert payload["groundedClaims"] == 2
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `test_write_tool_exact_paper_match_ignores_low_score_threshold`

**定义位置** `tests/test_write_tool_grounding.py:125`

**函数签名**
```python
def test_write_tool_exact_paper_match_ignores_low_score_threshold() -> None
```

**作用说明**
测试用例入口：用于断言某个行为满足预期。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`summaries = [ReferenceSummary(title='Evaluating Hallucination Risks of Medical LLM Assistants', method='Evaluate factual consistency and mitigation s...`。
- 2. 赋值：`evidence = [EvidenceItem(chunkId='chunk-low-score', paperId='paper-001', title='Evaluating Hallucination Risks of Medical LLM Assistants', url='http...`。
- 3. 赋值：`payload = WriteTool().write(topic='medical llm hallucination mitigation', language='en', summaries=summaries, evidence=evidence)`。
- 4. 赋值：`claim_map = payload['claimEvidenceMap']`。
- 5. 执行 `Assert` 语句。
- 6. 执行 `Assert` 语句。

**关键局部变量**
- `claim_map`、`evidence`、`payload`、`summaries`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`EvidenceItem`, `ReferenceSummary`, `WriteTool`, `len`, `write`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def test_write_tool_exact_paper_match_ignores_low_score_threshold() -> None:
    summaries = [
        ReferenceSummary(
            title="Evaluating Hallucination Risks of Medical LLM Assistants",
            method="Evaluate factual consistency and mitigation strategies.",
            contribution="Evidence for hallucination risk control in medical assistants.",
            conclusion="Risk can be reduced with retrieval and verification.",
            limitation="Limited to selected datasets.",
            citation="Evaluating Hallucination Risks of Medical LLM Assistants (2025)",
            url="https://example.org/paper/medical-hallucination-risk",
            doi=None,
            year=2025,
            source="mock",
        )
    ]
    evidence = [
        EvidenceItem(
            chunkId="chunk-low-score",
            paperId="paper-001",
            title="Evaluating Hallucination Risks of Medical LLM Assistants",
            url="https://example.org/paper/medical-hallucination-risk",
            doi=None,
            year=2025,
            source="mock",
            query="medical llm hallucination",
            score=0.10,
            snippet="The paper studies factual consistency and hallucination mitigation strategies.",
        )
    ]

    payload = WriteTool().write(
        topic="medical llm hallucination mitigation",
        language="en",
        summaries=summaries,
        evidence=evidence,
    )

    claim_map = payload["claimEvidenceMap"]
    assert len(claim_map) >= 1
    assert claim_map[0]["evidenceIds"] == ["chunk-low-score"]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

## 本章实操建议
先跑单文件测试再跑全量，观察失败如何映射到具体函数：

```powershell
.\.venv311\Scripts\python.exe -m pytest -q tests\test_generate.py
.\.venv311\Scripts\python.exe -m pytest -q
```
