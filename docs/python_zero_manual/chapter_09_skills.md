# 第9章：Skill 层（函数级源码说明书）

## 本章目标
理解能力封装与复用机制。

## 本章覆盖文件
- `app/skills/__init__.py`
- `app/skills/base.py`
- `app/skills/factory.py`
- `app/skills/registry.py`

## 逐文件源码讲解

### 文件 `app/skills/__init__.py`

**文件用途**
包初始化文件，主要用于声明模块与导出符号。

**关键依赖导入（节选）**
- 无显式导入。

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`0`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 执行表达式：`'Reusable skill layer for capability registration and invocation.'`。

**模块级源码片段**
```python
"""Reusable skill layer for capability registration and invocation."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/skills/base.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `dataclasses -> dataclass`
- `typing -> Any, Protocol`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`2`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `SkillDescriptor`

- 定义位置：`app/skills/base.py:6`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `SkillHandler`

- 定义位置：`app/skills/base.py:14`
- 方法数量：`1`

#### 方法 `__call__`

**定义位置** `app/skills/base.py:15`

**函数签名**
```python
def __call__(self, **kwargs: Any) -> Any
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `kwargs` | `Any` | `-` | 可变关键字参数集合。 |

**返回值说明**
- 函数声明返回类型：`Any`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __call__(self, **kwargs: Any) -> Any: ...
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

### 文件 `app/skills/factory.py`

**文件用途**
默认技能工厂，定义可复用能力集合。

**关键依赖导入（节选）**
- `typing -> Callable`
- `app.orchestrator.planner -> QueryPlanner`
- `app.rag.retriever -> EvidenceRetriever`
- `app.schemas.generate -> EvidenceItem, GenerateRequest, ReferenceCandidate, ReferenceItem, ReferenceSummary`
- `app.services.dedup -> rank_and_dedup`
- `app.services.grounding_guard -> run_grounding_hard_gate`
- `app.services.quality_gate -> QualityGate`
- `app.services.reference_validator -> validate_references`
- `app.services.retrieval_reranker -> rerank_candidates`
- `app.skills.base -> SkillDescriptor`
- `app.skills.registry -> SkillRegistry`
- `app.tools.fetch_tool -> FetchTool`
- `app.tools.search_tool -> SearchTool`
- `app.tools.summarize_tool -> SummarizeTool`
- `app.tools.write_tool -> WriteTool`

**结构概览**
- 顶层函数数量：`5`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_to_reference_candidates`

**定义位置** `app/skills/factory.py:25`

**函数签名**
```python
def _to_reference_candidates(candidates: list[ReferenceCandidate | dict]) -> list[ReferenceCandidate]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `candidates` | `list[ReferenceCandidate | dict]` | `-` | 候选文献集合，通常来自检索结果。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return [item if isinstance(item, ReferenceCandidate) else ReferenceCandidate.model_validate(item) for item in candidates]`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`isinstance`, `model_validate`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _to_reference_candidates(candidates: list[ReferenceCandidate | dict]) -> list[ReferenceCandidate]:
    return [
        item if isinstance(item, ReferenceCandidate) else ReferenceCandidate.model_validate(item)
        for item in candidates
    ]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_to_reference_summaries`

**定义位置** `app/skills/factory.py:32`

**函数签名**
```python
def _to_reference_summaries(summaries: list[ReferenceSummary | dict]) -> list[ReferenceSummary]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `summaries` | `list[ReferenceSummary | dict]` | `-` | 结构化摘要集合。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceSummary]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return [item if isinstance(item, ReferenceSummary) else ReferenceSummary.model_validate(item) for item in summaries]`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`isinstance`, `model_validate`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _to_reference_summaries(summaries: list[ReferenceSummary | dict]) -> list[ReferenceSummary]:
    return [
        item if isinstance(item, ReferenceSummary) else ReferenceSummary.model_validate(item)
        for item in summaries
    ]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_to_evidence_items`

**定义位置** `app/skills/factory.py:39`

**函数签名**
```python
def _to_evidence_items(evidence: list[EvidenceItem | dict]) -> list[EvidenceItem]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `evidence` | `list[EvidenceItem | dict]` | `-` | 证据块集合（RAG 召回结果）。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return [item if isinstance(item, EvidenceItem) else EvidenceItem.model_validate(item) for item in evidence]`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`isinstance`, `model_validate`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _to_evidence_items(evidence: list[EvidenceItem | dict]) -> list[EvidenceItem]:
    return [
        item if isinstance(item, EvidenceItem) else EvidenceItem.model_validate(item)
        for item in evidence
    ]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_validate_references_skill`

**定义位置** `app/skills/factory.py:46`

**函数签名**
```python
def _validate_references_skill(references: list[ReferenceItem | dict]) -> object
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `references` | `list[ReferenceItem | dict]` | `-` | 引用列表。 |

**返回值说明**
- 函数声明返回类型：`object`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized = [item if isinstance(item, ReferenceItem) else ReferenceItem.model_validate(item) for item in references]`。
- 2. 返回结果：`return validate_references(normalized)`。

**关键局部变量**
- `normalized`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`isinstance`, `model_validate`, `validate_references`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _validate_references_skill(references: list[ReferenceItem | dict]) -> object:
    normalized = [
        item if isinstance(item, ReferenceItem) else ReferenceItem.model_validate(item)
        for item in references
    ]
    return validate_references(normalized)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `build_default_skill_registry`

**定义位置** `app/skills/factory.py:54`

**函数签名**
```python
def build_default_skill_registry(*, search_tool: SearchTool | None = None, fetch_tool: FetchTool | None = None, summarize_tool: SummarizeTool | None = None, write_tool: WriteTool | None = None, evidence_retriever: EvidenceRetriever | None = None, agent_runner: Callable[[GenerateRequest], object] | None = None) -> SkillRegistry
```

**作用说明**
构建器函数：把输入组装成中间对象。
- 源码 docstring：Build the default reusable skill set.

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `search_tool` | `SearchTool | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |
| `fetch_tool` | `FetchTool | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |
| `summarize_tool` | `SummarizeTool | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |
| `write_tool` | `WriteTool | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence_retriever` | `EvidenceRetriever | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |
| `agent_runner` | `Callable[[GenerateRequest], object] | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`SkillRegistry`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`'Build the default reusable skill set.'`。
- 2. 赋值：`search = search_tool or SearchTool()`。
- 3. 赋值：`fetch = fetch_tool or FetchTool()`。
- 4. 赋值：`summarize = summarize_tool or SummarizeTool()`。
- 5. 赋值：`writer = write_tool or WriteTool()`。
- 6. 赋值：`retriever = evidence_retriever or EvidenceRetriever()`。
- 7. 赋值：`planner = QueryPlanner()`。
- 8. 赋值：`quality_gate = QualityGate()`。
- 9. 赋值：`registry = SkillRegistry()`。
- 10. 执行表达式：`registry.register(SkillDescriptor(name='plan.query_decomposition', description='Plan topic into multi-query retrieval intents.', tags=('p...`。
- 11. 执行表达式：`registry.register(SkillDescriptor(name='retrieve.search_literature', description='Search candidate references from configured providers.'...`。
- 12. 执行表达式：`registry.register(SkillDescriptor(name='rank.dedup_references', description='Deduplicate and rank candidate references.', tags=('rank', '...`。
- 13. 执行表达式：`registry.register(SkillDescriptor(name='rank.rerank_candidates', description='Rerank references by topic relevance and source quality.', ...`。
- 14. 执行表达式：`registry.register(SkillDescriptor(name='retrieve.evidence_chunks', description='Retrieve lexical evidence chunks from chunked documents.'...`。
- 15. 执行表达式：`registry.register(SkillDescriptor(name='fetch.reference_content', description='Fetch full-text/abstract content for selected references.'...`。
- 16. 执行表达式：`registry.register(SkillDescriptor(name='compose.summarize_papers', description='Summarize ranked references into structured summaries.', ...`。
- 17. 执行表达式：`registry.register(SkillDescriptor(name='compose.write_report', description='Compose grounded literature-review report.', tags=('compose',...`。
- 18. 执行表达式：`registry.register(SkillDescriptor(name='quality.output_gate', description='Apply post-retrieval quality gate to ranked/summaries/evidence...`。
- 19. 执行表达式：`registry.register(SkillDescriptor(name='validate.references', description='Validate DOI/URL quality for references.', tags=('validate', '...`。
- 20. 执行表达式：`registry.register(SkillDescriptor(name='validate.grounding_hard_gate', description='Validate hard grounding constraints for claim-evidenc...`。
- 21. 条件分支：`if agent_runner is not None`，真分支 1 条语句，假分支 0 条语句。
- 22. 返回结果：`return registry`。

**关键局部变量**
- `fetch`、`planner`、`quality_gate`、`registry`、`retriever`、`search`、`summarize`、`writer`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`EvidenceRetriever`, `FetchTool`, `QualityGate`, `QueryPlanner`, `SearchTool`, `SkillDescriptor`, `SkillRegistry`, `SummarizeTool`, `WriteTool`, `_to_evidence_items`, `_to_reference_candidates`, `_to_reference_summaries`, `agent_runner`, `apply`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def build_default_skill_registry(
    *,
    search_tool: SearchTool | None = None,
    fetch_tool: FetchTool | None = None,
    summarize_tool: SummarizeTool | None = None,
    write_tool: WriteTool | None = None,
    evidence_retriever: EvidenceRetriever | None = None,
    agent_runner: Callable[[GenerateRequest], object] | None = None,
) -> SkillRegistry:
    """Build the default reusable skill set."""

    search = search_tool or SearchTool()
    fetch = fetch_tool or FetchTool()
    summarize = summarize_tool or SummarizeTool()
    writer = write_tool or WriteTool()
    retriever = evidence_retriever or EvidenceRetriever()
    planner = QueryPlanner()
    quality_gate = QualityGate()

    registry = SkillRegistry()
    registry.register(
        SkillDescriptor(
            name="plan.query_decomposition",
            description="Plan topic into multi-query retrieval intents.",
            tags=("plan", "query"),
            input_keys=("topic", "language"),
        ),
        planner.plan,
    )
    registry.register(
        SkillDescriptor(
            name="retrieve.search_literature",
            description="Search candidate references from configured providers.",
            tags=("retrieve", "literature"),
            input_keys=("queries", "depth"),
        ),
        search.search,
    )
    registry.register(
        SkillDescriptor(
            name="rank.dedup_references",
            description="Deduplicate and rank candidate references.",
            tags=("rank", "reference"),
            input_keys=("candidates", "limit"),
        ),
... # 省略 94 行 ...
            SkillDescriptor(
                name="agent.generate_report",
                description="Run full single-agent pipeline end-to-end.",
                tags=("agent", "pipeline"),
                input_keys=(
                    "taskId",
                    "topic",
                    "language",
                    "maxReferences",
                    "searchDepth",
                    "useExternalKnowledge",
                ),
            ),
            lambda **kwargs: (
                result.model_dump()
                if hasattr(result := agent_runner(GenerateRequest.model_validate(kwargs)), "model_dump")
                else result
            ),
        )
    return registry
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

### 文件 `app/skills/registry.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `dataclasses -> dataclass`
- `typing -> Any`
- `app.skills.base -> SkillDescriptor, SkillHandler`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`3`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `RegisteredSkill`

- 定义位置：`app/skills/registry.py:8`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `SkillExecutionError`

- 定义位置：`app/skills/registry.py:13`
- 方法数量：`1`

#### 方法 `__init__`

**定义位置** `app/skills/registry.py:14`

**函数签名**
```python
def __init__(self, skill_name: str, message: str) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `skill_name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `message` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`super().__init__(f"Skill '{skill_name}' execution failed: {message}")`。
- 2. 赋值：`self.skill_name = skill_name`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`__init__`, `super`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self, skill_name: str, message: str) -> None:
        super().__init__(f"Skill '{skill_name}' execution failed: {message}")
        self.skill_name = skill_name
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 类 `SkillRegistry`

- 定义位置：`app/skills/registry.py:19`
- docstring：Registry for reusable skill capabilities.
- 方法数量：`6`

#### 方法 `__init__`

**定义位置** `app/skills/registry.py:22`

**函数签名**
```python
def __init__(self) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`self._skills: dict[str, RegisteredSkill] = {}`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self) -> None:
        self._skills: dict[str, RegisteredSkill] = {}
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `register`

**定义位置** `app/skills/registry.py:25`

**函数签名**
```python
def register(self, descriptor: SkillDescriptor, handler: SkillHandler) -> None
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `descriptor` | `SkillDescriptor` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `handler` | `SkillHandler` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`self._skills[descriptor.name] = RegisteredSkill(descriptor=descriptor, handler=handler)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`RegisteredSkill`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def register(self, descriptor: SkillDescriptor, handler: SkillHandler) -> None:
        self._skills[descriptor.name] = RegisteredSkill(descriptor=descriptor, handler=handler)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `has`

**定义位置** `app/skills/registry.py:28`

**函数签名**
```python
def has(self, name: str) -> bool
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return name in self._skills`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def has(self, name: str) -> bool:
        return name in self._skills
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `list_descriptors`

**定义位置** `app/skills/registry.py:31`

**函数签名**
```python
def list_descriptors(self) -> list[SkillDescriptor]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`list[SkillDescriptor]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return [registered.descriptor for registered in self._skills.values()]`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`values`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def list_descriptors(self) -> list[SkillDescriptor]:
        return [registered.descriptor for registered in self._skills.values()]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `execute`

**定义位置** `app/skills/registry.py:34`

**函数签名**
```python
def execute(self, name: str, kwargs: dict[str, Any] | None = None) -> Any
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `kwargs` | `dict[str, Any] | None` | `None` | 可变关键字参数集合。 |

**返回值说明**
- 函数声明返回类型：`Any`。

**执行流程（按源码顺序）**
- 1. 赋值：`registered = self._skills.get(name)`。
- 2. 条件分支：`if registered is None`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`payload = kwargs or {}`。
- 4. 异常处理：try 语句（except=1，finally=no）。

**关键局部变量**
- `payload`、`registered`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=1`、`return=1`。
- 主要调用：`SkillExecutionError`, `ValueError`, `get`, `handler`, `str`。
- 可能抛出异常（源码中显式 `raise`）：`SkillExecutionError`, `ValueError`。

**源码片段（真实代码）**
```python
    def execute(self, name: str, kwargs: dict[str, Any] | None = None) -> Any:
        registered = self._skills.get(name)
        if registered is None:
            raise ValueError(f"Skill '{name}' is not registered.")
        payload = kwargs or {}
        try:
            return registered.handler(**payload)
        except Exception as exc:
            raise SkillExecutionError(name, str(exc)) from exc
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `as_tool_handler`

**定义位置** `app/skills/registry.py:44`

**函数签名**
```python
def as_tool_handler(self, name: str) -> SkillHandler
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`SkillHandler`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.has(name)`，真分支 1 条语句，假分支 0 条语句。
- 2. 定义内部函数：`_handler`（延迟到调用时执行）。
- 3. 返回结果：`return _handler`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`ValueError`, `execute`, `has`。
- 可能抛出异常（源码中显式 `raise`）：`ValueError`。

**源码片段（真实代码）**
```python
    def as_tool_handler(self, name: str) -> SkillHandler:
        if not self.has(name):
            raise ValueError(f"Skill '{name}' is not registered.")

        def _handler(**kwargs: Any) -> Any:
            return self.execute(name, kwargs=kwargs)

        return _handler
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

## 本章实操建议
建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。
