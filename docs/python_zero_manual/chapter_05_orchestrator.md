# 第5章：Orchestrator（单 Agent 主流程）（函数级源码说明书）

## 本章目标
理解单 Agent 的完整编排流程与状态流转。

## 本章覆盖文件
- `app/orchestrator/__init__.py`
- `app/orchestrator/decision.py`
- `app/orchestrator/pipeline.py`
- `app/orchestrator/planner.py`
- `app/orchestrator/runtime.py`

## 逐文件源码讲解

### 文件 `app/orchestrator/__init__.py`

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
- 1. 执行表达式：`'Agent orchestration modules.'`。

**模块级源码片段**
```python
"""Agent orchestration modules."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/orchestrator/decision.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `json`
- `dataclasses -> dataclass`
- `httpx`
- `app.core.config -> get_settings`
- `app.orchestrator.planner -> QueryPlanner`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`3`。

**顶层函数逐个讲解**
#### 函数 `_extract_json_object`

**定义位置** `app/orchestrator/decision.py:30`

**函数签名**
```python
def _extract_json_object(text: str) -> dict
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict`。

**执行流程（按源码顺序）**
- 1. 赋值：`raw = text.strip()`。
- 2. 条件分支：`if raw.startswith('```')`，真分支 2 条语句，假分支 0 条语句。
- 3. 赋值：`start = raw.find('{')`。
- 4. 赋值：`end = raw.rfind('}')`。
- 5. 条件分支：`if start == -1 or end == -1 or end <= start`，真分支 1 条语句，假分支 0 条语句。
- 6. 返回结果：`return json.loads(raw[start:end + 1])`。

**关键局部变量**
- `end`、`raw`、`start`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ValueError`, `find`, `loads`, `rfind`, `split`, `startswith`, `strip`。
- 可能抛出异常（源码中显式 `raise`）：`ValueError`。

**源码片段（真实代码）**
```python
def _extract_json_object(text: str) -> dict:
    raw = text.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if "\n" in raw:
            raw = raw.split("\n", 1)[1]
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in LLM output.")
    return json.loads(raw[start : end + 1])
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_safe_confidence`

**定义位置** `app/orchestrator/decision.py:43`

**函数签名**
```python
def _safe_confidence(value: object) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `value` | `object` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=1，finally=no）。
- 2. 返回结果：`return round(min(1.0, max(0.0, score)), 3)`。

**关键局部变量**
- `score`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=1`、`return=2`。
- 主要调用：`float`, `max`, `min`, `round`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _safe_confidence(value: object) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0
    return round(min(1.0, max(0.0, score)), 3)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `DecisionResult`

- 定义位置：`app/orchestrator/decision.py:11`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `EvidenceDecisionResult`

- 定义位置：`app/orchestrator/decision.py:23`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `ReactDecisionEngine`

- 定义位置：`app/orchestrator/decision.py:51`
- docstring：Decide retrieval/evidence strategy using rule/Qwen modes.
- 方法数量：`8`

#### 方法 `__init__`

**定义位置** `app/orchestrator/decision.py:54`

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
- 1. 赋值：`self.settings = get_settings()`。
- 2. 赋值：`self.planner = QueryPlanner()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`QueryPlanner`, `get_settings`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self) -> None:
        self.settings = get_settings()
        self.planner = QueryPlanner()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `decide_next_step`

**定义位置** `app/orchestrator/decision.py:58`

**函数签名**
```python
def decide_next_step(self, *, topic: str, language: str, current_queries: list[str], iteration: int, max_iterations: int, target_references: int, current_references: int, deficit: int, top_titles: list[str], current_search_depth: int, source_distribution: dict[str, int], relevance_ratio: float, grounding_signal: float) -> DecisionResult
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `current_queries` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `iteration` | `int` | `-` | 当前迭代轮次。 |
| `max_iterations` | `int` | `-` | 最大迭代次数。 |
| `target_references` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `current_references` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `deficit` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `top_titles` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `current_search_depth` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source_distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `relevance_ratio` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `grounding_signal` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`DecisionResult`。

**执行流程（按源码顺序）**
- 1. 赋值：`mode = self.settings.react_decider_mode.strip().lower()`。
- 2. 条件分支：`if mode not in {'rule', 'qwen', 'auto'}`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if mode == 'rule'`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if mode == 'auto' and (not self.settings.qwen_api_key.strip())`，真分支 1 条语句，假分支 0 条语句。
- 5. 赋值：`(llm_result, llm_error) = self._qwen_decide(topic=topic, language=language, current_queries=current_queries, iteration=iteration, max_iterations=max_iterations, ta...`。
- 6. 条件分支：`if llm_result is not None`，真分支 1 条语句，假分支 0 条语句。
- 7. 赋值：`fallback = self._rule_decide(topic=topic, language=language, current_queries=current_queries, iteration=iteration, max_iterations=max_iterations, ta...`。
- 8. 条件分支：`if llm_error`，真分支 2 条语句，假分支 0 条语句。
- 9. 返回结果：`return fallback`。

**关键局部变量**
- `fallback`、`fallback.reason`、`fallback.source`、`llm_error`、`llm_result`、`mode`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=0`、`while=0`、`try=0`、`return=4`。
- 主要调用：`_qwen_decide`, `_rule_decide`, `lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def decide_next_step(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        target_references: int,
        current_references: int,
        deficit: int,
        top_titles: list[str],
        current_search_depth: int,
        source_distribution: dict[str, int],
        relevance_ratio: float,
        grounding_signal: float,
    ) -> DecisionResult:
        mode = self.settings.react_decider_mode.strip().lower()
        if mode not in {"rule", "qwen", "auto"}:
            mode = "rule"

        if mode == "rule":
            return self._rule_decide(
                topic=topic,
                language=language,
                current_queries=current_queries,
                iteration=iteration,
                max_iterations=max_iterations,
                target_references=target_references,
                current_references=current_references,
                deficit=deficit,
                current_search_depth=current_search_depth,
                source_distribution=source_distribution,
                relevance_ratio=relevance_ratio,
                grounding_signal=grounding_signal,
            )

        if mode == "auto" and not self.settings.qwen_api_key.strip():
            return self._rule_decide(
                topic=topic,
                language=language,
                current_queries=current_queries,
                iteration=iteration,
                max_iterations=max_iterations,
                target_references=target_references,
... # 省略 24 行 ...
            return llm_result

        fallback = self._rule_decide(
            topic=topic,
            language=language,
            current_queries=current_queries,
            iteration=iteration,
            max_iterations=max_iterations,
            target_references=target_references,
            current_references=current_references,
            deficit=deficit,
            current_search_depth=current_search_depth,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
            grounding_signal=grounding_signal,
        )
        if llm_error:
            fallback.source = "rule_fallback"
            fallback.reason = f"{fallback.reason} (Qwen fallback: {llm_error})"
        return fallback
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `decide_evidence_strategy`

**定义位置** `app/orchestrator/decision.py:148`

**函数签名**
```python
def decide_evidence_strategy(self, *, topic: str, query: str, iteration: int, retrieval_mode: str, lexical_count: int, vector_count: int, merged_count: int, avg_score: float, source_distribution: dict[str, int], relevance_ratio: float) -> EvidenceDecisionResult
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `iteration` | `int` | `-` | 当前迭代轮次。 |
| `retrieval_mode` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `lexical_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `vector_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `merged_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `avg_score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source_distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `relevance_ratio` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`EvidenceDecisionResult`。

**执行流程（按源码顺序）**
- 1. 赋值：`mode = self.settings.react_decider_mode.strip().lower()`。
- 2. 条件分支：`if mode not in {'rule', 'qwen', 'auto'}`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if mode == 'rule'`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if mode == 'auto' and (not self.settings.qwen_api_key.strip())`，真分支 1 条语句，假分支 0 条语句。
- 5. 赋值：`(llm_result, llm_error) = self._qwen_decide_evidence(topic=topic, query=query, iteration=iteration, retrieval_mode=retrieval_mode, lexical_count=lexical_count, vec...`。
- 6. 条件分支：`if llm_result is not None`，真分支 1 条语句，假分支 0 条语句。
- 7. 赋值：`fallback = self._rule_evidence_decide(retrieval_mode=retrieval_mode, lexical_count=lexical_count, vector_count=vector_count, merged_count=merged_cou...`。
- 8. 条件分支：`if llm_error`，真分支 2 条语句，假分支 0 条语句。
- 9. 返回结果：`return fallback`。

**关键局部变量**
- `fallback`、`fallback.reason`、`fallback.source`、`llm_error`、`llm_result`、`mode`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=0`、`while=0`、`try=0`、`return=4`。
- 主要调用：`_qwen_decide_evidence`, `_rule_evidence_decide`, `lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def decide_evidence_strategy(
        self,
        *,
        topic: str,
        query: str,
        iteration: int,
        retrieval_mode: str,
        lexical_count: int,
        vector_count: int,
        merged_count: int,
        avg_score: float,
        source_distribution: dict[str, int],
        relevance_ratio: float,
    ) -> EvidenceDecisionResult:
        mode = self.settings.react_decider_mode.strip().lower()
        if mode not in {"rule", "qwen", "auto"}:
            mode = "rule"

        if mode == "rule":
            return self._rule_evidence_decide(
                retrieval_mode=retrieval_mode,
                lexical_count=lexical_count,
                vector_count=vector_count,
                merged_count=merged_count,
                avg_score=avg_score,
                source_distribution=source_distribution,
                relevance_ratio=relevance_ratio,
            )

        if mode == "auto" and not self.settings.qwen_api_key.strip():
            return self._rule_evidence_decide(
                retrieval_mode=retrieval_mode,
                lexical_count=lexical_count,
                vector_count=vector_count,
                merged_count=merged_count,
                avg_score=avg_score,
                source_distribution=source_distribution,
                relevance_ratio=relevance_ratio,
            )

        llm_result, llm_error = self._qwen_decide_evidence(
            topic=topic,
            query=query,
            iteration=iteration,
            retrieval_mode=retrieval_mode,
            lexical_count=lexical_count,
            vector_count=vector_count,
            merged_count=merged_count,
            avg_score=avg_score,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
        )
        if llm_result is not None:
            return llm_result

        fallback = self._rule_evidence_decide(
            retrieval_mode=retrieval_mode,
            lexical_count=lexical_count,
            vector_count=vector_count,
            merged_count=merged_count,
            avg_score=avg_score,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
        )
        if llm_error:
            fallback.source = "rule_fallback"
            fallback.reason = f"{fallback.reason} (Qwen fallback: {llm_error})"
        return fallback
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_dominant_source`

**定义位置** `app/orchestrator/decision.py:218`

**函数签名**
```python
def _dominant_source(source_distribution: dict[str, int]) -> tuple[str, float]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `source_distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`tuple[str, float]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not source_distribution`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`total = sum((max(0, count) for count in source_distribution.values()))`。
- 3. 条件分支：`if total <= 0`，真分支 1 条语句，假分支 0 条语句。
- 4. 赋值：`(source, count) = max(source_distribution.items(), key=lambda item: item[1])`。
- 5. 返回结果：`return (source, round(count / total, 4))`。

**关键局部变量**
- `count`、`source`、`total`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`items`, `max`, `round`, `sum`, `values`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _dominant_source(source_distribution: dict[str, int]) -> tuple[str, float]:
        if not source_distribution:
            return "", 0.0
        total = sum(max(0, count) for count in source_distribution.values())
        if total <= 0:
            return "", 0.0
        source, count = max(source_distribution.items(), key=lambda item: item[1])
        return source, round(count / total, 4)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_rule_decide`

**定义位置** `app/orchestrator/decision.py:227`

**函数签名**
```python
def _rule_decide(self, *, topic: str, language: str, current_queries: list[str], iteration: int, max_iterations: int, target_references: int, current_references: int, deficit: int, current_search_depth: int, source_distribution: dict[str, int], relevance_ratio: float, grounding_signal: float) -> DecisionResult
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `current_queries` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `iteration` | `int` | `-` | 当前迭代轮次。 |
| `max_iterations` | `int` | `-` | 最大迭代次数。 |
| `target_references` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `current_references` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `deficit` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `current_search_depth` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source_distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `relevance_ratio` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `grounding_signal` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`DecisionResult`。

**执行流程（按源码顺序）**
- 1. 赋值：`coverage_ratio = current_references / max(1, target_references)`。
- 2. 赋值：`(dominant_source, dominant_ratio) = self._dominant_source(source_distribution)`。
- 3. 条件分支：`if deficit <= 0 and relevance_ratio >= self.settings.react_min_relevance_ratio and (grounding_signal >= self.settings.react_min_grounding_si...`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if iteration >= max_iterations`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if coverage_ratio < 0.55 and current_search_depth < self.settings.react_max_search_depth`，真分支 2 条语句，假分支 0 条语句。
- 6. 条件分支：`if dominant_source == 'mock' and dominant_ratio >= self.settings.react_mock_source_threshold`，真分支 2 条语句，假分支 0 条语句。
- 7. 赋值：`refined = self.planner.refine_queries(topic=topic, language=language, current_queries=current_queries, iteration=iteration, deficit=deficit)`。
- 8. 返回结果：`return DecisionResult(decision='refine', action='refine_queries', reason=f'Current references insufficient by {deficit}; refine retrieval querie...`。

**关键局部变量**
- `coverage_ratio`、`dominant_ratio`、`dominant_source`、`next_depth`、`rebalanced`、`refined`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=0`、`while=0`、`try=0`、`return=5`。
- 主要调用：`DecisionResult`, `_dominant_source`, `max`, `min`, `rebalance_queries`, `refine_queries`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _rule_decide(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        target_references: int,
        current_references: int,
        deficit: int,
        current_search_depth: int,
        source_distribution: dict[str, int],
        relevance_ratio: float,
        grounding_signal: float,
    ) -> DecisionResult:
        coverage_ratio = current_references / max(1, target_references)
        dominant_source, dominant_ratio = self._dominant_source(source_distribution)

        if (
            deficit <= 0
            and relevance_ratio >= self.settings.react_min_relevance_ratio
            and grounding_signal >= self.settings.react_min_grounding_signal
        ):
            return DecisionResult(
                decision="stop",
                action="stop",
                reason="Coverage, relevance, and grounding signals are sufficient.",
                refined_queries=current_queries,
                source="rule",
                next_search_depth=current_search_depth,
                confidence=0.95,
                strategy="coverage_satisfied",
            )
        if iteration >= max_iterations:
            return DecisionResult(
                decision="stop",
                action="stop",
                reason="Reached maximum iteration budget.",
                refined_queries=current_queries,
                source="rule",
                next_search_depth=current_search_depth,
                confidence=0.9,
                strategy="budget_stop",
            )
... # 省略 43 行 ...
                strategy="rebalance_sources",
            )

        refined = self.planner.refine_queries(
            topic=topic,
            language=language,
            current_queries=current_queries,
            iteration=iteration,
            deficit=deficit,
        )
        return DecisionResult(
            decision="refine",
            action="refine_queries",
            reason=f"Current references insufficient by {deficit}; refine retrieval queries.",
            refined_queries=refined,
            source="rule",
            next_search_depth=current_search_depth,
            confidence=0.78,
            strategy="refine_queries",
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_rule_evidence_decide`

**定义位置** `app/orchestrator/decision.py:336`

**函数签名**
```python
def _rule_evidence_decide(self, *, retrieval_mode: str, lexical_count: int, vector_count: int, merged_count: int, avg_score: float, source_distribution: dict[str, int], relevance_ratio: float) -> EvidenceDecisionResult
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `retrieval_mode` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `lexical_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `vector_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `merged_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `avg_score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source_distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `relevance_ratio` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`EvidenceDecisionResult`。

**执行流程（按源码顺序）**
- 1. 赋值：`(dominant_source, dominant_ratio) = self._dominant_source(source_distribution)`。
- 2. 赋值：`mode = retrieval_mode.strip().lower()`。
- 3. 条件分支：`if merged_count <= 0`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if merged_count <= 1`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if mode != 'lexical' and vector_count > 0 and (lexical_count > 0) and (avg_score < self.settings.react_evidence_low_score_threshold or relev...`，真分支 1 条语句，假分支 0 条语句。
- 6. 返回结果：`return EvidenceDecisionResult(action='apply_rerank', reason='Evidence set is adequate; apply evidence reranker.', source='rule', confidence=0.8)`。

**关键局部变量**
- `dominant_ratio`、`dominant_source`、`mode`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=0`、`while=0`、`try=0`、`return=4`。
- 主要调用：`EvidenceDecisionResult`, `_dominant_source`, `lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _rule_evidence_decide(
        self,
        *,
        retrieval_mode: str,
        lexical_count: int,
        vector_count: int,
        merged_count: int,
        avg_score: float,
        source_distribution: dict[str, int],
        relevance_ratio: float,
    ) -> EvidenceDecisionResult:
        dominant_source, dominant_ratio = self._dominant_source(source_distribution)
        mode = retrieval_mode.strip().lower()

        if merged_count <= 0:
            return EvidenceDecisionResult(
                action="skip_rerank",
                reason="No evidence chunks available.",
                source="rule",
                confidence=0.95,
            )
        if merged_count <= 1:
            return EvidenceDecisionResult(
                action="skip_rerank",
                reason="Evidence count is too small for meaningful reranking.",
                source="rule",
                confidence=0.9,
            )

        if (
            mode != "lexical"
            and vector_count > 0
            and lexical_count > 0
            and (
                avg_score < self.settings.react_evidence_low_score_threshold
                or relevance_ratio < self.settings.react_evidence_low_relevance_threshold
                or (
                    dominant_source == "mock"
                    and dominant_ratio >= self.settings.react_mock_source_threshold
                )
            )
        ):
            return EvidenceDecisionResult(
                action="degrade_to_lexical",
                reason=(
                    f"Evidence quality is unstable (avg={avg_score:.3f}, relevance={relevance_ratio:.3f}); "
                    "degrade to lexical evidence before reranking."
                ),
                source="rule",
                confidence=0.83,
            )

        return EvidenceDecisionResult(
            action="apply_rerank",
            reason="Evidence set is adequate; apply evidence reranker.",
            source="rule",
            confidence=0.8,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_qwen_decide`

**定义位置** `app/orchestrator/decision.py:395`

**函数签名**
```python
def _qwen_decide(self, *, topic: str, language: str, current_queries: list[str], iteration: int, max_iterations: int, target_references: int, current_references: int, deficit: int, top_titles: list[str], current_search_depth: int, source_distribution: dict[str, int], relevance_ratio: float, grounding_signal: float) -> tuple[DecisionResult | None, str | None]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `current_queries` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `iteration` | `int` | `-` | 当前迭代轮次。 |
| `max_iterations` | `int` | `-` | 最大迭代次数。 |
| `target_references` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `current_references` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `deficit` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `top_titles` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `current_search_depth` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source_distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `relevance_ratio` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `grounding_signal` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`tuple[DecisionResult | None, str | None]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.qwen_api_key.strip()`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`payload = {'model': self.settings.qwen_model, 'temperature': self.settings.qwen_temperature, 'max_tokens': self.settings.qwen_max_output_tokens, 'r...`。
- 3. 赋值：`url = f"{self.settings.qwen_base_url.rstrip('/')}/chat/completions"`。
- 4. 赋值：`headers = {'Authorization': f'Bearer {self.settings.qwen_api_key}'}`。
- 5. 异常处理：try 语句（except=2，finally=no）。

**关键局部变量**
- `action`、`body`、`content`、`headers`、`item`、`next_depth`、`next_depth_raw`、`parsed`、`parts`、`payload`、`reason`、`refined_queries`、`response`、`status`、`url`

**代码结构要点（基于源码统计）**
- 控制结构：`if=8`、`for=1`、`while=0`、`try=2`、`return=6`。
- 主要调用：`DecisionResult`, `_extract_json_object`, `_safe_confidence`, `append`, `dumps`, `get`, `int`, `isinstance`, `join`, `json`, `lower`, `max`, `min`, `post`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _qwen_decide(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        target_references: int,
        current_references: int,
        deficit: int,
        top_titles: list[str],
        current_search_depth: int,
        source_distribution: dict[str, int],
        relevance_ratio: float,
        grounding_signal: float,
    ) -> tuple[DecisionResult | None, str | None]:
        if not self.settings.qwen_api_key.strip():
            return None, "missing_api_key"

        payload = {
            "model": self.settings.qwen_model,
            "temperature": self.settings.qwen_temperature,
            "max_tokens": self.settings.qwen_max_output_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a retrieval strategy decider in a ReAct pipeline. "
                        "Return strict JSON with keys: action, reason, refined_queries, "
                        "next_search_depth, confidence. "
                        "action must be one of: stop, refine_queries, expand_depth, rebalance_sources. "
                        "If action is refine_queries or rebalance_sources, provide 3-10 concise queries."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "topic": topic,
                            "language": language,
                            "iteration": iteration,
                            "max_iterations": max_iterations,
                            "target_references": target_references,
... # 省略 59 行 ...
                next_depth = min(
                    current_search_depth + self.settings.react_depth_step,
                    self.settings.react_max_search_depth,
                )

            return DecisionResult(
                decision="stop" if action == "stop" else "refine",
                action=action,
                reason=reason,
                refined_queries=refined_queries if refined_queries else current_queries,
                source="qwen",
                next_search_depth=next_depth,
                confidence=_safe_confidence(parsed.get("confidence", 0.0)),
                strategy=action,
            ), None
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            return None, f"http_status:{status}"
        except Exception as exc:
            return None, f"{type(exc).__name__}:{str(exc)[:120]}"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_qwen_decide_evidence`

**定义位置** `app/orchestrator/decision.py:520`

**函数签名**
```python
def _qwen_decide_evidence(self, *, topic: str, query: str, iteration: int, retrieval_mode: str, lexical_count: int, vector_count: int, merged_count: int, avg_score: float, source_distribution: dict[str, int], relevance_ratio: float) -> tuple[EvidenceDecisionResult | None, str | None]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `iteration` | `int` | `-` | 当前迭代轮次。 |
| `retrieval_mode` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `lexical_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `vector_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `merged_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `avg_score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source_distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `relevance_ratio` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`tuple[EvidenceDecisionResult | None, str | None]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.qwen_api_key.strip()`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`payload = {'model': self.settings.qwen_model, 'temperature': self.settings.qwen_temperature, 'max_tokens': self.settings.qwen_max_output_tokens, 'r...`。
- 3. 赋值：`url = f"{self.settings.qwen_base_url.rstrip('/')}/chat/completions"`。
- 4. 赋值：`headers = {'Authorization': f'Bearer {self.settings.qwen_api_key}'}`。
- 5. 异常处理：try 语句（except=2，finally=no）。

**关键局部变量**
- `action`、`body`、`content`、`headers`、`item`、`parsed`、`parts`、`payload`、`reason`、`response`、`status`、`url`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=1`、`while=0`、`try=1`、`return=5`。
- 主要调用：`EvidenceDecisionResult`, `_extract_json_object`, `_safe_confidence`, `append`, `dumps`, `get`, `isinstance`, `join`, `json`, `lower`, `post`, `raise_for_status`, `rstrip`, `str`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _qwen_decide_evidence(
        self,
        *,
        topic: str,
        query: str,
        iteration: int,
        retrieval_mode: str,
        lexical_count: int,
        vector_count: int,
        merged_count: int,
        avg_score: float,
        source_distribution: dict[str, int],
        relevance_ratio: float,
    ) -> tuple[EvidenceDecisionResult | None, str | None]:
        if not self.settings.qwen_api_key.strip():
            return None, "missing_api_key"

        payload = {
            "model": self.settings.qwen_model,
            "temperature": self.settings.qwen_temperature,
            "max_tokens": self.settings.qwen_max_output_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an evidence-stage strategy decider. "
                        "Return strict JSON with keys: action, reason, confidence. "
                        "action must be one of: apply_rerank, skip_rerank, degrade_to_lexical."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "topic": topic,
                            "query": query,
                            "iteration": iteration,
                            "retrieval_mode": retrieval_mode,
                            "lexical_count": lexical_count,
                            "vector_count": vector_count,
                            "merged_count": merged_count,
                            "avg_score": avg_score,
                            "source_distribution": source_distribution,
                            "relevance_ratio": relevance_ratio,
... # 省略 25 行 ...
                        parts.append(str(item))
                content = "\n".join(parts)
            elif not isinstance(content, str):
                content = str(content)
            parsed = _extract_json_object(content)
            action = str(parsed.get("action", "")).strip().lower()
            if action not in {"apply_rerank", "skip_rerank", "degrade_to_lexical"}:
                return None, f"invalid_evidence_action:{action or 'empty'}"
            reason = str(parsed.get("reason", "")).strip() or "Evidence strategy decided by Qwen."
            return EvidenceDecisionResult(
                action=action,
                reason=reason,
                source="qwen",
                confidence=_safe_confidence(parsed.get("confidence", 0.0)),
            ), None
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            return None, f"http_status:{status}"
        except Exception as exc:
            return None, f"{type(exc).__name__}:{str(exc)[:120]}"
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

### 文件 `app/orchestrator/pipeline.py`

**文件用途**
全系统主编排器，是最关键的业务执行文件。

**关键依赖导入（节选）**
- `time -> perf_counter`
- `typing -> Callable`
- `urllib.parse -> urlparse`
- `app.core.config -> get_settings`
- `app.memory.manager -> MemoryManager`
- `app.orchestrator.decision -> DecisionResult, ReactDecisionEngine`
- `app.orchestrator.planner -> QueryPlanner`
- `app.rag.chunker -> Chunker`
- `app.rag.embedding_client -> EmbeddingClient`
- `app.rag.hybrid_ranker -> HybridRanker`
- `app.rag.kb_store -> KnowledgeBaseStore`
- `app.rag.retriever -> EvidenceRetriever`
- `app.rag.vector_store -> QdrantVectorStore`
- `app.schemas.generate -> DocumentChunk, EvidenceItem, FetchedDocument, GenerateRequest, GenerateResponse, GroundingValidation, MemorySummary, ReferenceCandidate, ReferenceItem, ReferenceSummary, RunTrace, RunTraceStep, StrategyAudit, StrategyDecisionRecord`
- `app.services.dedup -> rank_and_dedup`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`1`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `AgentOrchestrator`

- 定义位置：`app/orchestrator/pipeline.py:46`
- docstring：Tool-registry pipeline with ReAct-style iterative retrieval.
- 方法数量：`46`

#### 方法 `__init__`

**定义位置** `app/orchestrator/pipeline.py:49`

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
- 1. 赋值：`self.settings = get_settings()`。
- 2. 赋值：`self.planner = QueryPlanner()`。
- 3. 赋值：`self.decision_engine = ReactDecisionEngine()`。
- 4. 赋值：`self.search_tool = SearchTool()`。
- 5. 赋值：`self.fetch_tool = FetchTool()`。
- 6. 赋值：`self.chunker = Chunker()`。
- 7. 赋值：`self.kb_store = KnowledgeBaseStore(self.settings.kb_storage_path)`。
- 8. 赋值：`self.memory_manager = MemoryManager(self.settings.memory_storage_path)`。
- 9. 赋值：`self.evidence_retriever = EvidenceRetriever()`。
- 10. 赋值：`self.embedding_client = EmbeddingClient()`。
- 11. 赋值：`self.vector_store = QdrantVectorStore()`。
- 12. 赋值：`self.hybrid_ranker = HybridRanker()`。
- 13. 赋值：`self.evidence_reranker = EvidenceReranker()`。
- 14. 赋值：`self.quality_gate = QualityGate()`。
- 15. 赋值：`self.summarize_tool = SummarizeTool()`。
- 16. 赋值：`self.write_tool = WriteTool()`。
- 17. 赋值：`self.skill_registry = build_default_skill_registry(search_tool=self.search_tool, fetch_tool=self.fetch_tool, summarize_tool=self.summarize_tool, write_tool=sel...`。
- 18. 赋值：`self.registry = ToolRegistry()`。
- 19. 执行表达式：`self._register_tools()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`Chunker`, `EmbeddingClient`, `EvidenceReranker`, `EvidenceRetriever`, `FetchTool`, `HybridRanker`, `KnowledgeBaseStore`, `MemoryManager`, `QdrantVectorStore`, `QualityGate`, `QueryPlanner`, `ReactDecisionEngine`, `SearchTool`, `SummarizeTool`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self) -> None:
        self.settings = get_settings()
        self.planner = QueryPlanner()
        self.decision_engine = ReactDecisionEngine()
        self.search_tool = SearchTool()
        self.fetch_tool = FetchTool()
        self.chunker = Chunker()
        self.kb_store = KnowledgeBaseStore(self.settings.kb_storage_path)
        self.memory_manager = MemoryManager(self.settings.memory_storage_path)
        self.evidence_retriever = EvidenceRetriever()
        self.embedding_client = EmbeddingClient()
        self.vector_store = QdrantVectorStore()
        self.hybrid_ranker = HybridRanker()
        self.evidence_reranker = EvidenceReranker()
        self.quality_gate = QualityGate()
        self.summarize_tool = SummarizeTool()
        self.write_tool = WriteTool()
        self.skill_registry = build_default_skill_registry(
            search_tool=self.search_tool,
            fetch_tool=self.fetch_tool,
            summarize_tool=self.summarize_tool,
            write_tool=self.write_tool,
            evidence_retriever=self.evidence_retriever,
        )
        self.registry = ToolRegistry()
        self._register_tools()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `run`

**定义位置** `app/orchestrator/pipeline.py:76`

**函数签名**
```python
def run(self, payload: GenerateRequest) -> GenerateResponse
```

**作用说明**
主入口函数：触发完整流程执行。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `payload` | `GenerateRequest` | `-` | 请求体对象，通常由 API 层传入。 |

**返回值说明**
- 函数声明返回类型：`GenerateResponse`。

**执行流程（按源码顺序）**
- 1. 赋值：`started = perf_counter()`。
- 2. 注解赋值：`trace_steps: list[RunTraceStep] = []`。
- 3. 注解赋值：`retrieval_strategy_records: list[StrategyDecisionRecord] = []`。
- 4. 注解赋值：`evidence_strategy_records: list[StrategyDecisionRecord] = []`。
- 5. 赋值：`memory_summary = MemorySummary(enabled=self.settings.memory_enabled and payload.useMemory, namespace=payload.memoryNamespace, recalledCount=0, writtenCoun...`。
- 6. 赋值：`retrieval_stop_reason = 'not_started'`。
- 7. 赋值：`target_refs = max(1, min(payload.maxReferences, self.settings.react_min_references))`。
- 8. 赋值：`max_iterations = max(1, self.settings.react_max_iterations)`。
- 9. 异常处理：try 语句（except=1，finally=no）。

**关键局部变量**
- `alignment_result`、`all_candidates`、`candidates`、`chunks`、`claim_evidence_map`、`claims_total`、`coverage`、`current_search_depth`、`current_stage`、`decision`、`evidence`、`evidence_avg_score`、`evidence_decision`、`evidence_relevance_ratio`、`evidence_source_distribution`、`evidence_source_distribution_text`、`evidence_strategy_records`、`external_chunks`、`fetched_documents`、`grounded_claims`、`grounding_gate`、`grounding_signal`、`grounding_validation`、`iteration`、`lexical_evidence`、`max_iterations`、`memory_summary`、`message`、`next_depth`、`persisted_chunks`、`quality_gate_result`、`queries`、`ranked`、`ranked_raw`、`recall_result`、`reference_validation`、`references`、`relevance_ratio`、`report`、`report_text`、`reranked`、`retrieval_chunks`、`retrieval_context`、`retrieval_stop_reason`、`retrieval_strategy_records`、`should_call_decider`、`source_distribution`、`source_distribution_text`、`started`、`status`、`summaries`、`target_refs`、`token_usage`、`trace_steps`、`validation_plan`、`validation_runtime`、`vector_evidence`、`vector_upserted`、`violation_text`、`written_memories`

**代码结构要点（基于源码统计）**
- 控制结构：`if=16`、`for=0`、`while=1`、`try=2`、`return=3`。
- 主要调用：`GenerateResponse`, `MemorySummary`, `ReferenceItem`, `RunTraceStep`, `StrategyDecisionRecord`, `ToolPlanStep`, `_average_evidence_score`, `_build_failed_response`, `_build_run_trace`, `_build_strategy_audit`, `_calculate_evidence_relevance_ratio`, `_calculate_reference_relevance_ratio`, `_estimate_grounding_signal`, `_estimate_token_usage`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def run(self, payload: GenerateRequest) -> GenerateResponse:
        started = perf_counter()
        trace_steps: list[RunTraceStep] = []
        retrieval_strategy_records: list[StrategyDecisionRecord] = []
        evidence_strategy_records: list[StrategyDecisionRecord] = []
        memory_summary = MemorySummary(
            enabled=self.settings.memory_enabled and payload.useMemory,
            namespace=payload.memoryNamespace,
            recalledCount=0,
            writtenCount=0,
            queryHintCount=0,
            recalled=[],
        )
        retrieval_stop_reason = "not_started"
        target_refs = max(1, min(payload.maxReferences, self.settings.react_min_references))
        max_iterations = max(1, self.settings.react_max_iterations)

        try:
            iteration = 1
            current_stage = "init"
            current_search_depth = payload.searchDepth
            self._trace_state_transition(
                trace_steps=trace_steps,
                from_stage=current_stage,
                to_stage="planning",
                reason="Initialize query planning stage.",
                state={
                    "iteration": iteration,
                    "targetReferences": target_refs,
                    "maxIterations": max_iterations,
                },
            )
            current_stage = "planning"
            queries = self._execute_tool(
                trace_steps=trace_steps,
                tool_name="plan_queries",
                step="Thought: decompose topic into searchable queries",
                kwargs={"topic": payload.topic, "language": payload.language},
                input_summary=f"topic='{payload.topic}', language={payload.language}",
                output_summarizer=lambda items: f"{len(items)} queries generated.",
                state={
                    "iteration": iteration,
                    "targetReferences": target_refs,
                    "maxIterations": max_iterations,
                },
... # 省略 933 行 ...
                trace_steps=trace_steps,
                from_stage=current_stage if "current_stage" in locals() else "unknown",
                to_stage="failed",
                reason=f"Pipeline aborted due to tool error: {exc}",
                state={
                    "status": "failed",
                },
            )
            return self._build_failed_response(
                task_id=payload.taskId,
                message=str(exc),
                strategy_audit=self._build_strategy_audit(
                    retrieval_stop_reason=f"failed:{type(exc).__name__}",
                    retrieval_iterations=iteration if "iteration" in locals() else 1,
                    retrieval_records=retrieval_strategy_records,
                    evidence_records=evidence_strategy_records,
                ),
                memory=memory_summary,
                run_trace=self._build_run_trace(trace_steps, started),
            )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_estimate_token_usage`

**定义位置** `app/orchestrator/pipeline.py:1076`

**函数签名**
```python
def _estimate_token_usage(report: str, reference_count: int) -> int
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `report` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `reference_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return max(200, len(report) // 4 + reference_count * 80)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`len`, `max`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _estimate_token_usage(report: str, reference_count: int) -> int:
        return max(200, len(report) // 4 + reference_count * 80)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_summarize_fetch_result`

**定义位置** `app/orchestrator/pipeline.py:1080`

**函数签名**
```python
def _summarize_fetch_result(items: list) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `items` | `list` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`fulltext_sources = {'arxiv_html', 'html', 'arxiv_pdf', 'pdf'}`。
- 2. 注解赋值：`source_counts: dict[str, int] = {}`。
- 3. 循环：遍历 `items`，当前变量为 `item`。
- 4. 赋值：`fulltext_count = sum((count for source, count in source_counts.items() if source in fulltext_sources))`。
- 5. 赋值：`details = ', '.join((f'{source}={count}' for source, count in sorted(source_counts.items())))`。
- 6. 返回结果：`return f'{len(items)} documents fetched, fulltext={fulltext_count} ({details}).'`。

**关键局部变量**
- `details`、`fulltext_count`、`fulltext_sources`、`item`、`source`、`source_counts`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`get`, `getattr`, `items`, `join`, `len`, `sorted`, `str`, `strip`, `sum`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _summarize_fetch_result(items: list) -> str:
        fulltext_sources = {"arxiv_html", "html", "arxiv_pdf", "pdf"}
        source_counts: dict[str, int] = {}
        for item in items:
            source = str(getattr(item, "contentSource", "")).strip() or "unknown"
            source_counts[source] = source_counts.get(source, 0) + 1
        fulltext_count = sum(
            count for source, count in source_counts.items() if source in fulltext_sources
        )
        details = ", ".join(
            f"{source}={count}" for source, count in sorted(source_counts.items())
        )
        return f"{len(items)} documents fetched, fulltext={fulltext_count} ({details})."
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_summarize_search_result`

**定义位置** `app/orchestrator/pipeline.py:1095`

**函数签名**
```python
def _summarize_search_result(items: list[ReferenceCandidate]) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `items` | `list[ReferenceCandidate]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not items`，真分支 1 条语句，假分支 0 条语句。
- 2. 注解赋值：`source_counts: dict[str, int] = {}`。
- 3. 循环：遍历 `items`，当前变量为 `item`。
- 4. 赋值：`details = ', '.join((f'{source}={count}' for source, count in sorted(source_counts.items())))`。
- 5. 返回结果：`return f'{len(items)} candidates retrieved ({details}).'`。

**关键局部变量**
- `details`、`item`、`source`、`source_counts`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`get`, `getattr`, `items`, `join`, `len`, `sorted`, `str`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _summarize_search_result(items: list[ReferenceCandidate]) -> str:
        if not items:
            return "0 candidates retrieved."
        source_counts: dict[str, int] = {}
        for item in items:
            source = str(getattr(item, "source", "")).strip() or "unknown"
            source_counts[source] = source_counts.get(source, 0) + 1
        details = ", ".join(
            f"{source}={count}" for source, count in sorted(source_counts.items())
        )
        return f"{len(items)} candidates retrieved ({details})."
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_source_distribution_candidates`

**定义位置** `app/orchestrator/pipeline.py:1108`

**函数签名**
```python
def _source_distribution_candidates(items: list[ReferenceCandidate]) -> dict[str, int]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `items` | `list[ReferenceCandidate]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, int]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`distribution: dict[str, int] = {}`。
- 2. 循环：遍历 `items`，当前变量为 `item`。
- 3. 返回结果：`return distribution`。

**关键局部变量**
- `distribution`、`item`、`source`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`get`, `str`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _source_distribution_candidates(items: list[ReferenceCandidate]) -> dict[str, int]:
        distribution: dict[str, int] = {}
        for item in items:
            source = str(item.source).strip() or "unknown"
            distribution[source] = distribution.get(source, 0) + 1
        return distribution
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_source_distribution_evidence`

**定义位置** `app/orchestrator/pipeline.py:1116`

**函数签名**
```python
def _source_distribution_evidence(items: list[EvidenceItem]) -> dict[str, int]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `items` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, int]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`distribution: dict[str, int] = {}`。
- 2. 循环：遍历 `items`，当前变量为 `item`。
- 3. 返回结果：`return distribution`。

**关键局部变量**
- `distribution`、`item`、`source`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`get`, `str`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _source_distribution_evidence(items: list[EvidenceItem]) -> dict[str, int]:
        distribution: dict[str, int] = {}
        for item in items:
            source = str(item.source).strip() or "unknown"
            distribution[source] = distribution.get(source, 0) + 1
        return distribution
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_format_distribution`

**定义位置** `app/orchestrator/pipeline.py:1124`

**函数签名**
```python
def _format_distribution(distribution: dict[str, int]) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not distribution`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return ','.join((f'{source}:{count}' for source, count in sorted(distribution.items())))`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`items`, `join`, `sorted`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _format_distribution(distribution: dict[str, int]) -> str:
        if not distribution:
            return "none"
        return ",".join(f"{source}:{count}" for source, count in sorted(distribution.items()))
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_recall_memory`

**定义位置** `app/orchestrator/pipeline.py:1129`

**函数签名**
```python
def _recall_memory(self, topic: str, language: str, namespace: str, limit: int) -> dict[str, object]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `namespace` | `str` | `-` | 命名空间，用于区分不同记忆域。 |
| `limit` | `int` | `-` | 数量上限参数。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.memory_enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`(items, query_hints) = self.memory_manager.recall(topic=topic, language=language, namespace=namespace.strip() or 'global', limit=max(1, limit), min_score=self.s...`。
- 3. 返回结果：`return {'items': [item.model_dump() for item in items], 'queryHints': query_hints}`。

**关键局部变量**
- `items`、`query_hints`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`max`, `model_dump`, `recall`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _recall_memory(
        self,
        topic: str,
        language: str,
        namespace: str,
        limit: int,
    ) -> dict[str, object]:
        if not self.settings.memory_enabled:
            return {"items": [], "queryHints": []}
        items, query_hints = self.memory_manager.recall(
            topic=topic,
            language=language,
            namespace=namespace.strip() or "global",
            limit=max(1, limit),
            min_score=self.settings.memory_recall_min_score,
            query_hint_limit=self.settings.memory_query_hint_limit,
        )
        return {
            "items": [item.model_dump() for item in items],
            "queryHints": query_hints,
        }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_merge_memory_queries`

**定义位置** `app/orchestrator/pipeline.py:1152`

**函数签名**
```python
def _merge_memory_queries(queries: list[str], memory_query_hints: list[str], max_queries: int) -> list[str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `queries` | `list[str]` | `-` | 多条检索查询集合。 |
| `memory_query_hints` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `max_queries` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`merged: list[str] = []`。
- 2. 注解赋值：`seen: set[str] = set()`。
- 3. 循环：遍历 `[*queries, *memory_query_hints]`，当前变量为 `raw`。
- 4. 返回结果：`return merged`。

**关键局部变量**
- `key`、`merged`、`raw`、`seen`、`value`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`add`, `append`, `len`, `lower`, `max`, `set`, `str`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _merge_memory_queries(
        queries: list[str],
        memory_query_hints: list[str],
        max_queries: int,
    ) -> list[str]:
        merged: list[str] = []
        seen: set[str] = set()
        for raw in [*queries, *memory_query_hints]:
            value = str(raw).strip()
            if not value:
                continue
            key = value.lower()
            if key in seen:
                continue
            seen.add(key)
            merged.append(value)
            if len(merged) >= max(1, max_queries):
                break
        return merged
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_write_memory`

**定义位置** `app/orchestrator/pipeline.py:1172`

**函数签名**
```python
def _write_memory(self, namespace: str, topic: str, language: str, report: str, queries: list[str], reference_titles: list[str], evidence_count: int, grounded_ratio: float) -> int
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `namespace` | `str` | `-` | 命名空间，用于区分不同记忆域。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `report` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `queries` | `list[str]` | `-` | 多条检索查询集合。 |
| `reference_titles` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `grounded_ratio` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.memory_enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return self.memory_manager.write_run_memory(namespace=namespace.strip() or 'global', topic=topic, language=language, report=report, queries=quer...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`strip`, `write_run_memory`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _write_memory(
        self,
        namespace: str,
        topic: str,
        language: str,
        report: str,
        queries: list[str],
        reference_titles: list[str],
        evidence_count: int,
        grounded_ratio: float,
    ) -> int:
        if not self.settings.memory_enabled:
            return 0
        return self.memory_manager.write_run_memory(
            namespace=namespace.strip() or "global",
            topic=topic,
            language=language,
            report=report,
            queries=queries,
            reference_titles=reference_titles,
            evidence_count=evidence_count,
            grounded_ratio=grounded_ratio,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_build_retrieval_queries`

**定义位置** `app/orchestrator/pipeline.py:1196`

**函数签名**
```python
def _build_retrieval_queries(self, *, base_query: str, queries: list[str] | None) -> list[str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `base_query` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `queries` | `list[str] | None` | `-` | 多条检索查询集合。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`ordered: list[str] = []`。
- 2. 注解赋值：`seen: set[str] = set()`。
- 3. 定义内部函数：`_push`（延迟到调用时执行）。
- 4. 执行表达式：`_push(base_query)`。
- 5. 条件分支：`if self.settings.rag_multi_query_enabled and queries`，真分支 1 条语句，假分支 0 条语句。
- 6. 返回结果：`return ordered`。

**关键局部变量**
- `item`、`key`、`ordered`、`seen`、`value`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_push`, `add`, `append`, `lower`, `max`, `set`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _build_retrieval_queries(
        self,
        *,
        base_query: str,
        queries: list[str] | None,
    ) -> list[str]:
        ordered: list[str] = []
        seen: set[str] = set()

        def _push(text: str) -> None:
            value = text.strip()
            if not value:
                return
            key = value.lower()
            if key in seen:
                return
            seen.add(key)
            ordered.append(value)

        _push(base_query)
        if self.settings.rag_multi_query_enabled and queries:
            for item in queries[: max(1, self.settings.rag_multi_query_max_queries)]:
                _push(item)
        return ordered
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_calculate_reference_relevance_ratio`

**定义位置** `app/orchestrator/pipeline.py:1222`

**函数签名**
```python
def _calculate_reference_relevance_ratio(topic: str, items: list[ReferenceCandidate]) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `items` | `list[ReferenceCandidate]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not items`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`hits = 0`。
- 3. 循环：遍历 `items`，当前变量为 `item`。
- 4. 返回结果：`return round(hits / len(items), 4)`。

**关键局部变量**
- `hits`、`item`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`len`, `matches_domain_constraint`, `matches_topic_anchors`, `round`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _calculate_reference_relevance_ratio(
        topic: str, items: list[ReferenceCandidate]
    ) -> float:
        if not items:
            return 0.0
        hits = 0
        for item in items:
            if matches_topic_anchors(topic, item.title, item.abstract) and matches_domain_constraint(
                topic, item.title, item.abstract
            ):
                hits += 1
        return round(hits / len(items), 4)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_calculate_evidence_relevance_ratio`

**定义位置** `app/orchestrator/pipeline.py:1236`

**函数签名**
```python
def _calculate_evidence_relevance_ratio(topic: str, items: list[EvidenceItem]) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `items` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not items`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`hits = 0`。
- 3. 循环：遍历 `items`，当前变量为 `item`。
- 4. 返回结果：`return round(hits / len(items), 4)`。

**关键局部变量**
- `hits`、`item`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`len`, `matches_domain_constraint`, `matches_topic_anchors`, `round`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _calculate_evidence_relevance_ratio(topic: str, items: list[EvidenceItem]) -> float:
        if not items:
            return 0.0
        hits = 0
        for item in items:
            if matches_topic_anchors(topic, item.title, item.snippet) and matches_domain_constraint(
                topic, item.title, item.snippet
            ):
                hits += 1
        return round(hits / len(items), 4)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_estimate_grounding_signal`

**定义位置** `app/orchestrator/pipeline.py:1248`

**函数签名**
```python
def _estimate_grounding_signal(items: list[ReferenceCandidate]) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `items` | `list[ReferenceCandidate]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not items`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`grounded = 0`。
- 3. 循环：遍历 `items`，当前变量为 `item`。
- 4. 返回结果：`return round(grounded / len(items), 4)`。

**关键局部变量**
- `grounded`、`has_abstract`、`has_locator`、`item`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`bool`, `len`, `round`, `str`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _estimate_grounding_signal(items: list[ReferenceCandidate]) -> float:
        if not items:
            return 0.0
        grounded = 0
        for item in items:
            has_abstract = bool(str(item.abstract).strip()) and len(str(item.abstract).strip()) >= 40
            has_locator = bool(str(item.url).strip()) or bool((item.doi or "").strip())
            if has_abstract and has_locator:
                grounded += 1
        return round(grounded / len(items), 4)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_average_evidence_score`

**定义位置** `app/orchestrator/pipeline.py:1260`

**函数签名**
```python
def _average_evidence_score(items: list[EvidenceItem]) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `items` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not items`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return round(sum((item.score for item in items)) / len(items), 4)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`len`, `round`, `sum`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _average_evidence_score(items: list[EvidenceItem]) -> float:
        if not items:
            return 0.0
        return round(sum(item.score for item in items) / len(items), 4)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_register_tools`

**定义位置** `app/orchestrator/pipeline.py:1265`

**函数签名**
```python
def _register_tools(self) -> None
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
- 1. 执行表达式：`self.registry.register('plan_queries', self.planner.plan)`。
- 2. 执行表达式：`self.registry.register('recall_memory', self._recall_memory)`。
- 3. 执行表达式：`self.registry.register('merge_memory_queries', self._merge_memory_queries)`。
- 4. 执行表达式：`self.registry.register('search_literature', self.skill_registry.as_tool_handler('retrieve.search_literature'))`。
- 5. 执行表达式：`self.registry.register('rank_and_dedup', rank_and_dedup)`。
- 6. 执行表达式：`self.registry.register('rerank_candidates', self._rerank_candidates)`。
- 7. 执行表达式：`self.registry.register('topic_filter', self._apply_topic_filter)`。
- 8. 执行表达式：`self.registry.register('assess_coverage', self._assess_coverage)`。
- 9. 执行表达式：`self.registry.register('react_decide_next_step', self._react_decide_next_step)`。
- 10. 执行表达式：`self.registry.register('react_decide_evidence_strategy', self._react_decide_evidence_strategy)`。
- 11. 执行表达式：`self.registry.register('summarize_papers', self.skill_registry.as_tool_handler('compose.summarize_papers'))`。
- 12. 执行表达式：`self.registry.register('fetch_content', self.skill_registry.as_tool_handler('fetch.reference_content'))`。
- 13. 执行表达式：`self.registry.register('chunk_documents', self.chunker.chunk_documents)`。
- 14. 执行表达式：`self.registry.register('persist_chunks', self._persist_chunks)`。
- 15. 执行表达式：`self.registry.register('load_external_chunks', self._load_external_chunks)`。
- 16. 执行表达式：`self.registry.register('merge_chunks', self._merge_chunks)`。
- 17. 执行表达式：`self.registry.register('retrieve_evidence', self.skill_registry.as_tool_handler('retrieve.evidence_chunks'))`。
- 18. 执行表达式：`self.registry.register('embed_chunks', self._embed_chunks)`。
- 19. 执行表达式：`self.registry.register('vector_search', self._vector_search)`。
- 20. 执行表达式：`self.registry.register('hybrid_rank', self._hybrid_rank)`。
- 21. 执行表达式：`self.registry.register('rerank_evidence', self._rerank_evidence)`。
- 22. 执行表达式：`self.registry.register('quality_gate', self._apply_quality_gate)`。
- 23. 执行表达式：`self.registry.register('align_outputs_by_claims', self._align_outputs_by_claims)`。
- 24. 执行表达式：`self.registry.register('grounding_hard_gate', self._grounding_hard_gate)`。
- 25. 执行表达式：`self.registry.register('write_report', self.skill_registry.as_tool_handler('compose.write_report'))`。
- 26. 执行表达式：`self.registry.register('validate_references', self.skill_registry.as_tool_handler('validate.references'))`。
- 27. 执行表达式：`self.registry.register('validate_grounding', self._validate_grounding)`。
- 28. 执行表达式：`self.registry.register('write_memory', self._write_memory)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`as_tool_handler`, `register`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _register_tools(self) -> None:
        self.registry.register("plan_queries", self.planner.plan)
        self.registry.register("recall_memory", self._recall_memory)
        self.registry.register("merge_memory_queries", self._merge_memory_queries)
        self.registry.register(
            "search_literature",
            self.skill_registry.as_tool_handler("retrieve.search_literature"),
        )
        self.registry.register("rank_and_dedup", rank_and_dedup)
        self.registry.register("rerank_candidates", self._rerank_candidates)
        self.registry.register("topic_filter", self._apply_topic_filter)
        self.registry.register("assess_coverage", self._assess_coverage)
        self.registry.register("react_decide_next_step", self._react_decide_next_step)
        self.registry.register(
            "react_decide_evidence_strategy",
            self._react_decide_evidence_strategy,
        )
        self.registry.register(
            "summarize_papers",
            self.skill_registry.as_tool_handler("compose.summarize_papers"),
        )
        self.registry.register(
            "fetch_content",
            self.skill_registry.as_tool_handler("fetch.reference_content"),
        )
        self.registry.register("chunk_documents", self.chunker.chunk_documents)
        self.registry.register("persist_chunks", self._persist_chunks)
        self.registry.register("load_external_chunks", self._load_external_chunks)
        self.registry.register("merge_chunks", self._merge_chunks)
        self.registry.register(
            "retrieve_evidence",
            self.skill_registry.as_tool_handler("retrieve.evidence_chunks"),
        )
        self.registry.register("embed_chunks", self._embed_chunks)
        self.registry.register("vector_search", self._vector_search)
        self.registry.register("hybrid_rank", self._hybrid_rank)
        self.registry.register("rerank_evidence", self._rerank_evidence)
        self.registry.register("quality_gate", self._apply_quality_gate)
        self.registry.register("align_outputs_by_claims", self._align_outputs_by_claims)
        self.registry.register("grounding_hard_gate", self._grounding_hard_gate)
        self.registry.register(
            "write_report",
            self.skill_registry.as_tool_handler("compose.write_report"),
        )
        self.registry.register(
            "validate_references",
            self.skill_registry.as_tool_handler("validate.references"),
        )
        self.registry.register("validate_grounding", self._validate_grounding)
        self.registry.register("write_memory", self._write_memory)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_apply_topic_filter`

**定义位置** `app/orchestrator/pipeline.py:1316`

**函数签名**
```python
def _apply_topic_filter(self, topic: str, ranked_raw: list, max_references: int) -> list
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `ranked_raw` | `list` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `max_references` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list`。

**执行流程（按源码顺序）**
- 1. 赋值：`topical_ranked = [item for item in ranked_raw if matches_topic_anchors(topic, item.title, item.abstract)]`。
- 2. 赋值：`min_keep = min(self.settings.topic_filter_min_keep, max_references)`。
- 3. 条件分支：`if len(topical_ranked) >= min_keep`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if topical_ranked`，真分支 3 条语句，假分支 1 条语句。
- 5. 条件分支：`if not self.settings.enable_domain_constraint_filter`，真分支 1 条语句，假分支 0 条语句。
- 6. 赋值：`domain_filtered = [item for item in filtered if matches_domain_constraint(topic, item.title, item.abstract)]`。
- 7. 赋值：`min_keep_domain = min(self.settings.domain_constraint_min_keep, max_references)`。
- 8. 条件分支：`if len(domain_filtered) >= min_keep_domain`，真分支 1 条语句，假分支 0 条语句。
- 9. 条件分支：`if domain_filtered`，真分支 3 条语句，假分支 0 条语句。
- 10. 返回结果：`return filtered`。

**关键局部变量**
- `domain_filtered`、`domain_titles`、`filler`、`filtered`、`min_keep`、`min_keep_domain`、`topical_ranked`、`topical_titles`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=0`、`while=0`、`try=0`、`return=5`。
- 主要调用：`len`, `matches_domain_constraint`, `matches_topic_anchors`, `min`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _apply_topic_filter(self, topic: str, ranked_raw: list, max_references: int) -> list:
        topical_ranked = [
            item
            for item in ranked_raw
            if matches_topic_anchors(topic, item.title, item.abstract)
        ]
        min_keep = min(self.settings.topic_filter_min_keep, max_references)
        if len(topical_ranked) >= min_keep:
            return topical_ranked[:max_references]
        if topical_ranked:
            topical_titles = {item.title for item in topical_ranked}
            filler = [item for item in ranked_raw if item.title not in topical_titles]
            filtered = (topical_ranked + filler)[:max_references]
        else:
            filtered = ranked_raw[:max_references]

        if not self.settings.enable_domain_constraint_filter:
            return filtered

        domain_filtered = [
            item
            for item in filtered
            if matches_domain_constraint(topic, item.title, item.abstract)
        ]
        min_keep_domain = min(self.settings.domain_constraint_min_keep, max_references)
        if len(domain_filtered) >= min_keep_domain:
            return domain_filtered[:max_references]
        if domain_filtered:
            domain_titles = {item.title for item in domain_filtered}
            filler = [item for item in filtered if item.title not in domain_titles]
            return (domain_filtered + filler)[:max_references]
        return filtered
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_assess_coverage`

**定义位置** `app/orchestrator/pipeline.py:1350`

**函数签名**
```python
def _assess_coverage(current_count: int, target: int) -> dict[str, bool | int]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `current_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `target` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, bool | int]`。

**执行流程（按源码顺序）**
- 1. 赋值：`deficit = max(0, target - current_count)`。
- 2. 返回结果：`return {'enough': deficit == 0, 'deficit': deficit}`。

**关键局部变量**
- `deficit`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`max`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _assess_coverage(current_count: int, target: int) -> dict[str, bool | int]:
        deficit = max(0, target - current_count)
        return {"enough": deficit == 0, "deficit": deficit}
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_rerank_candidates`

**定义位置** `app/orchestrator/pipeline.py:1355`

**函数签名**
```python
def _rerank_candidates(topic: str, candidates: list[ReferenceCandidate], limit: int) -> list[ReferenceCandidate]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `candidates` | `list[ReferenceCandidate]` | `-` | 候选文献集合，通常来自检索结果。 |
| `limit` | `int` | `-` | 数量上限参数。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return rerank_candidates(topic=topic, candidates=candidates, limit=limit)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`rerank_candidates`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _rerank_candidates(
        topic: str,
        candidates: list[ReferenceCandidate],
        limit: int,
    ) -> list[ReferenceCandidate]:
        return rerank_candidates(topic=topic, candidates=candidates, limit=limit)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_apply_quality_gate`

**定义位置** `app/orchestrator/pipeline.py:1362`

**函数签名**
```python
def _apply_quality_gate(self, topic: str, ranked: list[ReferenceCandidate], summaries: list[ReferenceSummary], evidence: list[EvidenceItem]) -> dict[str, object]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `ranked` | `list[ReferenceCandidate]` | `-` | 排序后的文献集合。 |
| `summaries` | `list[ReferenceSummary]` | `-` | 结构化摘要集合。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return self.quality_gate.apply(topic=topic, ranked=ranked, summaries=summaries, evidence=evidence)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`apply`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _apply_quality_gate(
        self,
        topic: str,
        ranked: list[ReferenceCandidate],
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem],
    ) -> dict[str, object]:
        return self.quality_gate.apply(
            topic=topic,
            ranked=ranked,
            summaries=summaries,
            evidence=evidence,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_normalize_url`

**定义位置** `app/orchestrator/pipeline.py:1377`

**函数签名**
```python
def _normalize_url(url: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized = url.strip().lower()`。
- 2. 条件分支：`if not normalized`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`parsed = urlparse(normalized)`。
- 4. 条件分支：`if not parsed.netloc`，真分支 1 条语句，假分支 0 条语句。
- 5. 赋值：`result = f'{parsed.netloc}{parsed.path}'.rstrip('/')`。
- 6. 条件分支：`if parsed.query`，真分支 1 条语句，假分支 0 条语句。
- 7. 返回结果：`return result`。

**关键局部变量**
- `normalized`、`parsed`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`lower`, `rstrip`, `strip`, `urlparse`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _normalize_url(url: str) -> str:
        normalized = url.strip().lower()
        if not normalized:
            return ""
        parsed = urlparse(normalized)
        if not parsed.netloc:
            return normalized.rstrip("/")
        result = f"{parsed.netloc}{parsed.path}".rstrip("/")
        if parsed.query:
            result = f"{result}?{parsed.query}"
        return result
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_paper_key`

**定义位置** `app/orchestrator/pipeline.py:1389`

**函数签名**
```python
def _paper_key(self, *, title: str, url: str, doi: str | None) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `doi` | `str | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if doi`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`normalized_url = self._normalize_url(url)`。
- 3. 条件分支：`if normalized_url`，真分支 1 条语句，假分支 0 条语句。
- 4. 赋值：`normalized_title = ''.join((ch for ch in title.lower().strip() if ch.isalnum()))`。
- 5. 返回结果：`return f'title:{normalized_title}'`。

**关键局部变量**
- `normalized_title`、`normalized_url`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_normalize_url`, `isalnum`, `join`, `lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _paper_key(self, *, title: str, url: str, doi: str | None) -> str:
        if doi:
            return f"doi:{doi.strip().lower()}"
        normalized_url = self._normalize_url(url)
        if normalized_url:
            return f"url:{normalized_url}"
        normalized_title = "".join(ch for ch in title.lower().strip() if ch.isalnum())
        return f"title:{normalized_title}"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_align_outputs_by_claims`

**定义位置** `app/orchestrator/pipeline.py:1398`

**函数签名**
```python
def _align_outputs_by_claims(self, ranked: list[ReferenceCandidate], summaries: list[ReferenceSummary], evidence: list[EvidenceItem], claim_evidence_map: list[dict]) -> dict[str, object]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `ranked` | `list[ReferenceCandidate]` | `-` | 排序后的文献集合。 |
| `summaries` | `list[ReferenceSummary]` | `-` | 结构化摘要集合。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |
| `claim_evidence_map` | `list[dict]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`used_evidence_ids: set[str] = set()`。
- 2. 循环：遍历 `claim_evidence_map`，当前变量为 `claim`。
- 3. 赋值：`aligned_evidence = [item for item in evidence if item.chunkId in used_evidence_ids]`。
- 4. 赋值：`used_paper_keys = {self._paper_key(title=item.title, url=item.url, doi=item.doi) for item in aligned_evidence}`。
- 5. 赋值：`aligned_ranked = [item for item in ranked if self._paper_key(title=item.title, url=item.url, doi=item.doi) in used_paper_keys]`。
- 6. 赋值：`aligned_summaries = [item for item in summaries if self._paper_key(title=item.title, url=item.url, doi=item.doi) in used_paper_keys]`。
- 7. 返回结果：`return {'ranked': aligned_ranked, 'summaries': aligned_summaries, 'evidence': aligned_evidence, 'stats': {'usedEvidenceIds': len(used_evidence_i...`。

**关键局部变量**
- `aligned_evidence`、`aligned_ranked`、`aligned_summaries`、`claim`、`evidence_id`、`evidence_ids`、`used_evidence_ids`、`used_paper_keys`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=2`、`while=0`、`try=0`、`return=1`。
- 主要调用：`_paper_key`, `add`, `get`, `isinstance`, `len`, `set`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _align_outputs_by_claims(
        self,
        ranked: list[ReferenceCandidate],
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem],
        claim_evidence_map: list[dict],
    ) -> dict[str, object]:
        used_evidence_ids: set[str] = set()
        for claim in claim_evidence_map:
            if not isinstance(claim, dict):
                continue
            evidence_ids = claim.get("evidenceIds", [])
            if not isinstance(evidence_ids, list):
                continue
            for evidence_id in evidence_ids:
                if isinstance(evidence_id, str) and evidence_id.strip():
                    used_evidence_ids.add(evidence_id.strip())

        aligned_evidence = [item for item in evidence if item.chunkId in used_evidence_ids]
        used_paper_keys = {
            self._paper_key(title=item.title, url=item.url, doi=item.doi)
            for item in aligned_evidence
        }
        aligned_ranked = [
            item
            for item in ranked
            if self._paper_key(title=item.title, url=item.url, doi=item.doi) in used_paper_keys
        ]
        aligned_summaries = [
            item
            for item in summaries
            if self._paper_key(title=item.title, url=item.url, doi=item.doi) in used_paper_keys
        ]

        return {
            "ranked": aligned_ranked,
            "summaries": aligned_summaries,
            "evidence": aligned_evidence,
            "stats": {
                "usedEvidenceIds": len(used_evidence_ids),
                "rankedBefore": len(ranked),
                "rankedAfter": len(aligned_ranked),
                "summariesBefore": len(summaries),
                "summariesAfter": len(aligned_summaries),
                "evidenceBefore": len(evidence),
                "evidenceAfter": len(aligned_evidence),
                "recompose": (
                    len(aligned_ranked) != len(ranked)
                    or len(aligned_summaries) != len(summaries)
                    or len(aligned_evidence) != len(evidence)
                ),
            },
        }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_persist_chunks`

**定义位置** `app/orchestrator/pipeline.py:1452`

**函数签名**
```python
def _persist_chunks(self, chunks: list[DocumentChunk]) -> int
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `chunks` | `list[DocumentChunk]` | `-` | 文档分块结果。 |

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.kb_enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return self.kb_store.upsert_chunks(chunks)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`upsert_chunks`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _persist_chunks(self, chunks: list[DocumentChunk]) -> int:
        if not self.settings.kb_enabled:
            return 0
        return self.kb_store.upsert_chunks(chunks)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_load_external_chunks`

**定义位置** `app/orchestrator/pipeline.py:1457`

**函数签名**
```python
def _load_external_chunks(self, limit: int) -> list[DocumentChunk]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `limit` | `int` | `-` | 数量上限参数。 |

**返回值说明**
- 函数声明返回类型：`list[DocumentChunk]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.kb_enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return self.kb_store.load_chunks(limit=max(1, limit))`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`load_chunks`, `max`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _load_external_chunks(self, limit: int) -> list[DocumentChunk]:
        if not self.settings.kb_enabled:
            return []
        return self.kb_store.load_chunks(limit=max(1, limit))
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_merge_chunks`

**定义位置** `app/orchestrator/pipeline.py:1463`

**函数签名**
```python
def _merge_chunks(current_chunks: list[DocumentChunk], external_chunks: list[DocumentChunk]) -> list[DocumentChunk]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `current_chunks` | `list[DocumentChunk]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `external_chunks` | `list[DocumentChunk]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[DocumentChunk]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not external_chunks`，真分支 1 条语句，假分支 0 条语句。
- 2. 注解赋值：`merged: dict[str, DocumentChunk] = {}`。
- 3. 循环：遍历 `external_chunks`，当前变量为 `chunk`。
- 4. 循环：遍历 `current_chunks`，当前变量为 `chunk`。
- 5. 返回结果：`return list(merged.values())`。

**关键局部变量**
- `chunk`、`merged`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=2`、`while=0`、`try=0`、`return=2`。
- 主要调用：`list`, `values`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _merge_chunks(
        current_chunks: list[DocumentChunk], external_chunks: list[DocumentChunk]
    ) -> list[DocumentChunk]:
        if not external_chunks:
            return current_chunks
        merged: dict[str, DocumentChunk] = {}
        for chunk in external_chunks:
            merged[chunk.chunkId] = chunk
        for chunk in current_chunks:
            merged[chunk.chunkId] = chunk
        return list(merged.values())
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_embed_chunks`

**定义位置** `app/orchestrator/pipeline.py:1475`

**函数签名**
```python
def _embed_chunks(self, chunks: list[DocumentChunk]) -> int
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `chunks` | `list[DocumentChunk]` | `-` | 文档分块结果。 |

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.vector_retrieval_enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if not self.embedding_client.is_enabled()`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`valid_chunks = [chunk for chunk in chunks if chunk.text.strip()]`。
- 4. 条件分支：`if not valid_chunks`，真分支 1 条语句，假分支 0 条语句。
- 5. 赋值：`vectors = self.embedding_client.embed_texts([chunk.text for chunk in valid_chunks])`。
- 6. 返回结果：`return self.vector_store.upsert_chunk_vectors(chunks=valid_chunks, vectors=vectors)`。

**关键局部变量**
- `valid_chunks`、`vectors`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`RuntimeError`, `embed_texts`, `is_enabled`, `strip`, `upsert_chunk_vectors`。
- 可能抛出异常（源码中显式 `raise`）：`RuntimeError`。

**源码片段（真实代码）**
```python
    def _embed_chunks(self, chunks: list[DocumentChunk]) -> int:
        if not self.settings.vector_retrieval_enabled:
            return 0
        if not self.embedding_client.is_enabled():
            raise RuntimeError(
                "Vector retrieval is enabled but embedding config is missing. "
                "Set QWEN_API_KEY and EMBEDDING_MODEL."
            )

        valid_chunks = [chunk for chunk in chunks if chunk.text.strip()]
        if not valid_chunks:
            return 0
        vectors = self.embedding_client.embed_texts([chunk.text for chunk in valid_chunks])
        return self.vector_store.upsert_chunk_vectors(chunks=valid_chunks, vectors=vectors)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_vector_search`

**定义位置** `app/orchestrator/pipeline.py:1490`

**函数签名**
```python
def _vector_search(self, query: str, queries: list[str] | None = None) -> list[EvidenceItem]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `queries` | `list[str] | None` | `None` | 多条检索查询集合。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.vector_retrieval_enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if not self.embedding_client.is_enabled()`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`active_queries = self._build_retrieval_queries(base_query=query, queries=queries)`。
- 4. 条件分支：`if not active_queries`，真分支 1 条语句，假分支 0 条语句。
- 5. 赋值：`vectors = self.embedding_client.embed_texts(active_queries)`。
- 6. 赋值：`per_query_limit = max(self.settings.vector_top_k, self.settings.rag_top_k)`。
- 7. 注解赋值：`fused: dict[str, dict[str, object]] = {}`。
- 8. 循环：遍历 `zip(active_queries, vectors, strict=False)`，当前变量为 `(current_query, vector)`。
- 9. 条件分支：`if not fused`，真分支 1 条语句，假分支 0 条语句。
- 10. 赋值：`max_sum = max((float(item['score_sum']) for item in fused.values()))`。
- 11. 赋值：`max_peak = max((float(item['max_score']) for item in fused.values()))`。
- 12. 赋值：`max_rrf = max((float(item['rrf']) for item in fused.values()))`。
- 13. 赋值：`max_sum = max(max_sum, 1e-09)`。
- 14. 赋值：`max_peak = max(max_peak, 1e-09)`。
- 15. 赋值：`max_rrf = max(max_rrf, 1e-09)`。
- 16. 注解赋值：`fused_items: list[EvidenceItem] = []`。
- 17. 赋值：`method = 'vector_multi' if len(active_queries) > 1 else 'vector'`。
- 18. 循环：遍历 `fused.values()`，当前变量为 `item`。
- 19. 执行表达式：`fused_items.sort(key=lambda current: current.score, reverse=True)`。
- 20. 赋值：`filtered = [item for item in fused_items if item.score >= self.settings.rag_min_score]`。
- 21. 返回结果：`return filtered[:max(1, self.settings.vector_top_k)]`。

**关键局部变量**
- `active_queries`、`avg_score`、`best_item`、`current_query`、`entry`、`filtered`、`fused`、`fused_items`、`fused_score`、`item`、`max_peak`、`max_rrf`、`max_sum`、`method`、`norm_avg`、`norm_peak`、`norm_rrf`、`per_query_limit`、`rank`、`scored`、`vector`、`vectors`

**代码结构要点（基于源码统计）**
- 控制结构：`if=7`、`for=3`、`while=0`、`try=0`、`return=4`。
- 主要调用：`RuntimeError`, `_build_retrieval_queries`, `append`, `embed_texts`, `enumerate`, `float`, `get`, `int`, `is_enabled`, `len`, `max`, `model_copy`, `round`, `search`。
- 可能抛出异常（源码中显式 `raise`）：`RuntimeError`。

**源码片段（真实代码）**
```python
    def _vector_search(
        self,
        query: str,
        queries: list[str] | None = None,
    ) -> list[EvidenceItem]:
        if not self.settings.vector_retrieval_enabled:
            return []
        if not self.embedding_client.is_enabled():
            raise RuntimeError(
                "Vector retrieval is enabled but embedding config is missing. "
                "Set QWEN_API_KEY and EMBEDDING_MODEL."
            )

        active_queries = self._build_retrieval_queries(base_query=query, queries=queries)
        if not active_queries:
            return []

        vectors = self.embedding_client.embed_texts(active_queries)
        per_query_limit = max(self.settings.vector_top_k, self.settings.rag_top_k)
        fused: dict[str, dict[str, object]] = {}

        for current_query, vector in zip(active_queries, vectors, strict=False):
            scored = self.vector_store.search(
                query=current_query,
                query_vector=vector,
                limit=per_query_limit,
            )
            for rank, item in enumerate(scored, start=1):
                if item.score <= 0:
                    continue
                entry = fused.get(item.chunkId)
                if entry is None:
                    entry = {
                        "item": item,
                        "score_sum": 0.0,
                        "max_score": 0.0,
                        "rrf": 0.0,
                        "hits": 0,
                        "best_query": current_query,
                        "best_query_score": item.score,
                    }
                    fused[item.chunkId] = entry
                entry["score_sum"] = float(entry["score_sum"]) + item.score
                entry["max_score"] = max(float(entry["max_score"]), item.score)
                entry["rrf"] = float(entry["rrf"]) + (1.0 / (self.settings.rag_rrf_k + rank))
... # 省略 18 行 ...
        for item in fused.values():
            best_item = item["item"]
            avg_score = float(item["score_sum"]) / max(1, int(item["hits"]))
            norm_peak = float(item["max_score"]) / max_peak
            norm_avg = avg_score / max_sum
            norm_rrf = float(item["rrf"]) / max_rrf
            fused_score = 0.6 * norm_peak + 0.25 * norm_avg + 0.15 * norm_rrf
            fused_items.append(
                best_item.model_copy(
                    update={
                        "query": str(item["best_query"]),
                        "score": round(fused_score, 4),
                        "retrievalMethod": method,
                    }
                )
            )

        fused_items.sort(key=lambda current: current.score, reverse=True)
        filtered = [item for item in fused_items if item.score >= self.settings.rag_min_score]
        return filtered[: max(1, self.settings.vector_top_k)]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_hybrid_rank`

**定义位置** `app/orchestrator/pipeline.py:1574`

**函数签名**
```python
def _hybrid_rank(self, lexical: list[EvidenceItem], vector: list[EvidenceItem]) -> list[EvidenceItem]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `lexical` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `vector` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return self.hybrid_ranker.merge(lexical=lexical, vector=vector)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`merge`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _hybrid_rank(
        self,
        lexical: list[EvidenceItem],
        vector: list[EvidenceItem],
    ) -> list[EvidenceItem]:
        return self.hybrid_ranker.merge(lexical=lexical, vector=vector)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_rerank_evidence`

**定义位置** `app/orchestrator/pipeline.py:1581`

**函数签名**
```python
def _rerank_evidence(self, topic: str, query: str, evidence: list[EvidenceItem], enabled: bool = True) -> list[EvidenceItem]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |
| `enabled` | `bool` | `True` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return self.evidence_reranker.rerank(topic=topic, query=query, evidence=evidence)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`rerank`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _rerank_evidence(
        self,
        topic: str,
        query: str,
        evidence: list[EvidenceItem],
        enabled: bool = True,
    ) -> list[EvidenceItem]:
        if not enabled:
            return evidence
        return self.evidence_reranker.rerank(topic=topic, query=query, evidence=evidence)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_validate_grounding`

**定义位置** `app/orchestrator/pipeline.py:1593`

**函数签名**
```python
def _validate_grounding(claims_total: int, grounded_claims: int) -> GroundingValidation
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `claims_total` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `grounded_claims` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`GroundingValidation`。

**执行流程（按源码顺序）**
- 1. 赋值：`total = max(0, claims_total)`。
- 2. 赋值：`grounded = max(0, min(grounded_claims, total))`。
- 3. 赋值：`ungrounded = max(0, total - grounded)`。
- 4. 赋值：`ratio = round(grounded / total, 4) if total > 0 else 1.0`。
- 5. 返回结果：`return GroundingValidation(claimsTotal=total, groundedClaims=grounded, ungroundedClaims=ungrounded, groundedRatio=ratio)`。

**关键局部变量**
- `grounded`、`ratio`、`total`、`ungrounded`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`GroundingValidation`, `max`, `min`, `round`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _validate_grounding(claims_total: int, grounded_claims: int) -> GroundingValidation:
        total = max(0, claims_total)
        grounded = max(0, min(grounded_claims, total))
        ungrounded = max(0, total - grounded)
        ratio = round((grounded / total), 4) if total > 0 else 1.0
        return GroundingValidation(
            claimsTotal=total,
            groundedClaims=grounded,
            ungroundedClaims=ungrounded,
            groundedRatio=ratio,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_react_decide_next_step`

**定义位置** `app/orchestrator/pipeline.py:1605`

**函数签名**
```python
def _react_decide_next_step(self, topic: str, language: str, current_queries: list[str], iteration: int, max_iterations: int, target_references: int, current_references: int, deficit: int, top_titles: list[str], current_search_depth: int, source_distribution: dict[str, int], relevance_ratio: float, grounding_signal: float) -> DecisionResult
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `current_queries` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `iteration` | `int` | `-` | 当前迭代轮次。 |
| `max_iterations` | `int` | `-` | 最大迭代次数。 |
| `target_references` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `current_references` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `deficit` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `top_titles` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `current_search_depth` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source_distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `relevance_ratio` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `grounding_signal` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`DecisionResult`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return self.decision_engine.decide_next_step(topic=topic, language=language, current_queries=current_queries, iteration=iteration, max_iteration...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`decide_next_step`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _react_decide_next_step(
        self,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        max_iterations: int,
        target_references: int,
        current_references: int,
        deficit: int,
        top_titles: list[str],
        current_search_depth: int,
        source_distribution: dict[str, int],
        relevance_ratio: float,
        grounding_signal: float,
    ) -> DecisionResult:
        return self.decision_engine.decide_next_step(
            topic=topic,
            language=language,
            current_queries=current_queries,
            iteration=iteration,
            max_iterations=max_iterations,
            target_references=target_references,
            current_references=current_references,
            deficit=deficit,
            top_titles=top_titles,
            current_search_depth=current_search_depth,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
            grounding_signal=grounding_signal,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_react_decide_evidence_strategy`

**定义位置** `app/orchestrator/pipeline.py:1637`

**函数签名**
```python
def _react_decide_evidence_strategy(self, topic: str, query: str, iteration: int, retrieval_mode: str, lexical_count: int, vector_count: int, merged_count: int, avg_score: float, source_distribution: dict[str, int], relevance_ratio: float)
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `iteration` | `int` | `-` | 当前迭代轮次。 |
| `retrieval_mode` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `lexical_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `vector_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `merged_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `avg_score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `source_distribution` | `dict[str, int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `relevance_ratio` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数存在显式 `return <value>`，会返回业务数据。

**执行流程（按源码顺序）**
- 1. 返回结果：`return self.decision_engine.decide_evidence_strategy(topic=topic, query=query, iteration=iteration, retrieval_mode=retrieval_mode, lexical_count...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`decide_evidence_strategy`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _react_decide_evidence_strategy(
        self,
        topic: str,
        query: str,
        iteration: int,
        retrieval_mode: str,
        lexical_count: int,
        vector_count: int,
        merged_count: int,
        avg_score: float,
        source_distribution: dict[str, int],
        relevance_ratio: float,
    ):
        return self.decision_engine.decide_evidence_strategy(
            topic=topic,
            query=query,
            iteration=iteration,
            retrieval_mode=retrieval_mode,
            lexical_count=lexical_count,
            vector_count=vector_count,
            merged_count=merged_count,
            avg_score=avg_score,
            source_distribution=source_distribution,
            relevance_ratio=relevance_ratio,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_grounding_hard_gate`

**定义位置** `app/orchestrator/pipeline.py:1663`

**函数签名**
```python
def _grounding_hard_gate(self, report: str, claim_evidence_map: list[dict], evidence: list[EvidenceItem]) -> dict[str, object]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `report` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `claim_evidence_map` | `list[dict]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 赋值：`result = run_grounding_hard_gate(report=report, claim_evidence_map=claim_evidence_map, evidence=evidence, min_evidence_coverage_ratio=self.setting...`。
- 2. 返回结果：`return {'hardPass': result.hard_pass, 'claimsTotal': result.claims_total, 'groundedClaims': result.grounded_claims, 'ungroundedClaims': result.u...`。

**关键局部变量**
- `result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`run_grounding_hard_gate`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _grounding_hard_gate(
        self,
        report: str,
        claim_evidence_map: list[dict],
        evidence: list[EvidenceItem],
    ) -> dict[str, object]:
        result = run_grounding_hard_gate(
            report=report,
            claim_evidence_map=claim_evidence_map,
            evidence=evidence,
            min_evidence_coverage_ratio=self.settings.grounding_min_evidence_coverage_ratio,
            require_evidence_tag=self.settings.grounding_require_evidence_tag,
        )
        return {
            "hardPass": result.hard_pass,
            "claimsTotal": result.claims_total,
            "groundedClaims": result.grounded_claims,
            "ungroundedClaims": result.ungrounded_claims,
            "groundedRatio": result.grounded_ratio,
            "invalidEvidenceLinks": result.invalid_evidence_links,
            "reportClaimLines": result.report_claim_lines,
            "reportClaimLinesWithoutEvidenceTag": result.report_claim_lines_without_evidence_tag,
            "evidenceCoverageRatio": result.evidence_coverage_ratio,
            "violations": result.violations,
            "claimEvidenceMap": result.filtered_claim_evidence_map,
        }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_execute_tool`

**定义位置** `app/orchestrator/pipeline.py:1690`

**函数签名**
```python
def _execute_tool(self, *, trace_steps: list[RunTraceStep], tool_name: str, step: str, kwargs: dict, input_summary: str, output_summarizer, state: dict[str, int | float | str | bool])
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `trace_steps` | `list[RunTraceStep]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `tool_name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `step` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `kwargs` | `dict` | `-` | 可变关键字参数集合。 |
| `input_summary` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `output_summarizer` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `state` | `dict[str, int | float | str | bool]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数存在显式 `return <value>`，会返回业务数据。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=1，finally=no）。

**关键局部变量**
- `record`、`result`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=1`、`return=1`。
- 主要调用：`_to_run_trace_step`, `append`, `execute`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _execute_tool(
        self,
        *,
        trace_steps: list[RunTraceStep],
        tool_name: str,
        step: str,
        kwargs: dict,
        input_summary: str,
        output_summarizer,
        state: dict[str, int | float | str | bool],
    ):
        try:
            result, record = self.registry.execute(
                tool_name,
                step=step,
                input_summary=input_summary,
                state=state,
                kwargs=kwargs,
                output_summarizer=output_summarizer,
            )
            trace_steps.append(self._to_run_trace_step(record))
            return result
        except ToolExecutionError as exc:
            trace_steps.append(self._to_run_trace_step(exc.record))
            raise
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_execute_declarative_plan`

**定义位置** `app/orchestrator/pipeline.py:1716`

**函数签名**
```python
def _execute_declarative_plan(self, *, trace_steps: list[RunTraceStep], plan: list[ToolPlanStep], context: dict[str, object] | None = None) -> dict[str, object]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `trace_steps` | `list[RunTraceStep]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `plan` | `list[ToolPlanStep]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `context` | `dict[str, object] | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 赋值：`(runtime, records) = self.registry.run_plan(plan=plan, context=context)`。
- 2. 循环：遍历 `records`，当前变量为 `record`。
- 3. 返回结果：`return runtime`。

**关键局部变量**
- `record`、`records`、`runtime`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`_to_run_trace_step`, `append`, `run_plan`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _execute_declarative_plan(
        self,
        *,
        trace_steps: list[RunTraceStep],
        plan: list[ToolPlanStep],
        context: dict[str, object] | None = None,
    ) -> dict[str, object]:
        runtime, records = self.registry.run_plan(plan=plan, context=context)
        for record in records:
            trace_steps.append(self._to_run_trace_step(record))
        return runtime
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_execute_tool_with_retries`

**定义位置** `app/orchestrator/pipeline.py:1728`

**函数签名**
```python
def _execute_tool_with_retries(self, *, trace_steps: list[RunTraceStep], tool_name: str, step: str, kwargs: dict, input_summary: str, output_summarizer, state: dict[str, int | float | str | bool], retry_stage: str, max_retries: int, fallback_on_failure: Callable[[ToolExecutionError], object] | None = None, fallback_summary: str | None = None)
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `trace_steps` | `list[RunTraceStep]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `tool_name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `step` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `kwargs` | `dict` | `-` | 可变关键字参数集合。 |
| `input_summary` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `output_summarizer` | `-` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `state` | `dict[str, int | float | str | bool]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `retry_stage` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `max_retries` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `fallback_on_failure` | `Callable[[ToolExecutionError], object] | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |
| `fallback_summary` | `str | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数存在显式 `return <value>`，会返回业务数据。

**执行流程（按源码顺序）**
- 1. 赋值：`total_attempts = max(1, max_retries + 1)`。
- 2. 循环：遍历 `range(1, total_attempts + 1)`，当前变量为 `attempt`。
- 3. 抛出异常：`raise RuntimeError('Unreachable retry state.')`。

**关键局部变量**
- `attempt`、`fallback_result`、`record`、`result`、`total_attempts`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=1`、`return=2`。
- 主要调用：`RunTraceStep`, `RuntimeError`, `_to_run_trace_step`, `append`, `execute`, `fallback_on_failure`, `max`, `range`。
- 可能抛出异常（源码中显式 `raise`）：`RuntimeError`。

**源码片段（真实代码）**
```python
    def _execute_tool_with_retries(
        self,
        *,
        trace_steps: list[RunTraceStep],
        tool_name: str,
        step: str,
        kwargs: dict,
        input_summary: str,
        output_summarizer,
        state: dict[str, int | float | str | bool],
        retry_stage: str,
        max_retries: int,
        fallback_on_failure: Callable[[ToolExecutionError], object] | None = None,
        fallback_summary: str | None = None,
    ):
        total_attempts = max(1, max_retries + 1)
        for attempt in range(1, total_attempts + 1):
            try:
                result, record = self.registry.execute(
                    tool_name,
                    step=step,
                    input_summary=input_summary,
                    state={**state, "attempt": attempt, "maxAttempts": total_attempts},
                    kwargs=kwargs,
                    output_summarizer=output_summarizer,
                )
                trace_steps.append(self._to_run_trace_step(record))
                if attempt > 1:
                    trace_steps.append(
                        RunTraceStep(
                            step=f"Observation: recovered stage '{retry_stage}' after retry",
                            tool="stage_recovery",
                            status="success",
                            durationMs=0,
                            inputSummary=f"tool={tool_name}, attempts={attempt}/{total_attempts}",
                            outputSummary="Recovered by retry policy.",
                            error=None,
                            state={
                                "stage": retry_stage,
                                "tool": tool_name,
                                "attemptsUsed": attempt,
                                "maxAttempts": total_attempts,
                            },
                        )
                    )
... # 省略 45 行 ...
                            status="success",
                            durationMs=0,
                            inputSummary=f"tool={tool_name}, attempts={attempt}/{total_attempts}",
                            outputSummary=fallback_summary or "Fallback recovery applied.",
                            error=None,
                            state={
                                "stage": retry_stage,
                                "tool": tool_name,
                                "attemptsUsed": attempt,
                                "maxAttempts": total_attempts,
                                "fallback": True,
                            },
                        )
                    )
                    return fallback_result

                trace_steps.append(self._to_run_trace_step(exc.record))
                raise

        raise RuntimeError("Unreachable retry state.")
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_trace_state_transition`

**定义位置** `app/orchestrator/pipeline.py:1839`

**函数签名**
```python
def _trace_state_transition(self, *, trace_steps: list[RunTraceStep], from_stage: str, to_stage: str, reason: str, state: dict[str, int | float | str | bool] | None = None) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `trace_steps` | `list[RunTraceStep]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `from_stage` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `to_stage` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `reason` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `state` | `dict[str, int | float | str | bool] | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.agent_state_trace_enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 执行表达式：`trace_steps.append(RunTraceStep(step=f'State transition: {from_stage} -> {to_stage}', tool='agent_state', status='success', durationMs=0,...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`RunTraceStep`, `append`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _trace_state_transition(
        self,
        *,
        trace_steps: list[RunTraceStep],
        from_stage: str,
        to_stage: str,
        reason: str,
        state: dict[str, int | float | str | bool] | None = None,
    ) -> None:
        if not self.settings.agent_state_trace_enabled:
            return
        trace_steps.append(
            RunTraceStep(
                step=f"State transition: {from_stage} -> {to_stage}",
                tool="agent_state",
                status="success",
                durationMs=0,
                inputSummary=reason,
                outputSummary=f"currentStage={to_stage}",
                error=None,
                state={
                    "from": from_stage,
                    "to": to_stage,
                    **(state or {}),
                },
            )
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_fallback_documents_from_candidates`

**定义位置** `app/orchestrator/pipeline.py:1868`

**函数签名**
```python
def _fallback_documents_from_candidates(candidates: list[ReferenceCandidate]) -> list[FetchedDocument]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `candidates` | `list[ReferenceCandidate]` | `-` | 候选文献集合，通常来自检索结果。 |

**返回值说明**
- 函数声明返回类型：`list[FetchedDocument]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`documents: list[FetchedDocument] = []`。
- 2. 循环：遍历 `enumerate(candidates)`，当前变量为 `(index, item)`。
- 3. 返回结果：`return documents`。

**关键局部变量**
- `content`、`documents`、`index`、`item`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`FetchedDocument`, `append`, `enumerate`, `len`, `str`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _fallback_documents_from_candidates(
        candidates: list[ReferenceCandidate],
    ) -> list[FetchedDocument]:
        documents: list[FetchedDocument] = []
        for index, item in enumerate(candidates):
            content = str(item.abstract or "").strip()
            if not content:
                content = f"{item.title}. Content unavailable in source metadata."
            documents.append(
                FetchedDocument(
                    paperId=f"fallback-{index}",
                    title=item.title,
                    url=item.url,
                    doi=item.doi,
                    year=item.year,
                    source=item.source,
                    content=content,
                    contentSource="fallback",
                    contentLength=len(content),
                )
            )
        return documents
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_to_run_trace_step`

**定义位置** `app/orchestrator/pipeline.py:1892`

**函数签名**
```python
def _to_run_trace_step(record: ToolExecutionRecord) -> RunTraceStep
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `record` | `ToolExecutionRecord` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`RunTraceStep`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return RunTraceStep(step=record.step, tool=record.tool, status='success' if record.status == 'success' else 'failed', durationMs=record.duration...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`RunTraceStep`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _to_run_trace_step(record: ToolExecutionRecord) -> RunTraceStep:
        return RunTraceStep(
            step=record.step,
            tool=record.tool,
            status="success" if record.status == "success" else "failed",
            durationMs=record.duration_ms,
            inputSummary=record.input_summary,
            outputSummary=record.output_summary,
            error=record.error,
            state=record.state or {},
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_build_run_trace`

**定义位置** `app/orchestrator/pipeline.py:1904`

**函数签名**
```python
def _build_run_trace(self, steps: list[RunTraceStep], started: float) -> RunTrace | None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `steps` | `list[RunTraceStep]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `started` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`RunTrace | None`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.enable_run_trace`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`total_duration_ms = int((perf_counter() - started) * 1000)`。
- 3. 返回结果：`return RunTrace(mode=self.settings.agent_mode, totalDurationMs=total_duration_ms, steps=steps)`。

**关键局部变量**
- `total_duration_ms`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`RunTrace`, `int`, `perf_counter`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _build_run_trace(self, steps: list[RunTraceStep], started: float) -> RunTrace | None:
        if not self.settings.enable_run_trace:
            return None
        total_duration_ms = int((perf_counter() - started) * 1000)
        return RunTrace(
            mode=self.settings.agent_mode,
            totalDurationMs=total_duration_ms,
            steps=steps,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_build_strategy_audit`

**定义位置** `app/orchestrator/pipeline.py:1914`

**函数签名**
```python
def _build_strategy_audit(self, *, retrieval_stop_reason: str, retrieval_iterations: int, retrieval_records: list[StrategyDecisionRecord], evidence_records: list[StrategyDecisionRecord]) -> StrategyAudit
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `retrieval_stop_reason` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `retrieval_iterations` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `retrieval_records` | `list[StrategyDecisionRecord]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence_records` | `list[StrategyDecisionRecord]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`StrategyAudit`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return StrategyAudit(deciderMode=self.settings.react_decider_mode, retrievalStopReason=retrieval_stop_reason, retrievalIterations=max(1, retriev...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`StrategyAudit`, `max`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _build_strategy_audit(
        self,
        *,
        retrieval_stop_reason: str,
        retrieval_iterations: int,
        retrieval_records: list[StrategyDecisionRecord],
        evidence_records: list[StrategyDecisionRecord],
    ) -> StrategyAudit:
        return StrategyAudit(
            deciderMode=self.settings.react_decider_mode,
            retrievalStopReason=retrieval_stop_reason,
            retrievalIterations=max(1, retrieval_iterations),
            retrieval=retrieval_records,
            evidence=evidence_records,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `get_tool_metrics`

**定义位置** `app/orchestrator/pipeline.py:1930`

**函数签名**
```python
def get_tool_metrics(self) -> dict[str, dict[str, int | float]]
```

**作用说明**
获取器函数：返回对象或状态。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`dict[str, dict[str, int | float]]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return self.registry.snapshot_metrics()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`snapshot_metrics`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def get_tool_metrics(self) -> dict[str, dict[str, int | float]]:
        return self.registry.snapshot_metrics()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `reset_tool_metrics`

**定义位置** `app/orchestrator/pipeline.py:1933`

**函数签名**
```python
def reset_tool_metrics(self) -> None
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
- 1. 执行表达式：`self.registry.reset_metrics()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`reset_metrics`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def reset_tool_metrics(self) -> None:
        self.registry.reset_metrics()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_build_failed_response`

**定义位置** `app/orchestrator/pipeline.py:1937`

**函数签名**
```python
def _build_failed_response(*, task_id: str, message: str, strategy_audit: StrategyAudit | None, memory: MemorySummary | None, run_trace: RunTrace | None) -> GenerateResponse
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `task_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `message` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `strategy_audit` | `StrategyAudit | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `memory` | `MemorySummary | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `run_trace` | `RunTrace | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`GenerateResponse`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return GenerateResponse(taskId=task_id, status='failed', report='', references=[], referenceCount=0, tokenUsage=0, message=message, referenceVal...`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`GenerateResponse`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _build_failed_response(
        *,
        task_id: str,
        message: str,
        strategy_audit: StrategyAudit | None,
        memory: MemorySummary | None,
        run_trace: RunTrace | None,
    ) -> GenerateResponse:
        return GenerateResponse(
            taskId=task_id,
            status="failed",
            report="",
            references=[],
            referenceCount=0,
            tokenUsage=0,
            message=message,
            referenceValidation=None,
            memory=memory,
            strategyAudit=strategy_audit,
            runTrace=run_trace,
        )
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

### 文件 `app/orchestrator/planner.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `app.core.config -> get_settings`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`1`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `QueryPlanner`

- 定义位置：`app/orchestrator/planner.py:27`
- docstring：Rule-based query planner for Week 1 MVP.
- 方法数量：`4`

#### 方法 `__init__`

**定义位置** `app/orchestrator/planner.py:30`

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
- 1. 赋值：`self.settings = get_settings()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`get_settings`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self) -> None:
        self.settings = get_settings()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `plan`

**定义位置** `app/orchestrator/planner.py:33`

**函数签名**
```python
def plan(self, topic: str, language: str) -> list[str]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`base_topic = ' '.join(topic.strip().split())`。
- 2. 条件分支：`if not base_topic`，真分支 1 条语句，假分支 0 条语句。
- 3. 注解赋值：`queries: list[str] = []`。
- 4. 条件分支：`if language == 'en'`，真分支 1 条语句，假分支 3 条语句。
- 5. 赋值：`deduped = [q for q in dict.fromkeys(queries) if q]`。
- 6. 赋值：`max_q = self.settings.planner_max_queries`。
- 7. 赋值：`min_q = self.settings.planner_min_queries`。
- 8. 赋值：`bounded = deduped[:max_q]`。
- 9. 条件分支：`if len(bounded) >= min_q`，真分支 1 条语句，假分支 0 条语句。
- 10. 赋值：`filler = [f'{base_topic} review', f'{base_topic} trend analysis']`。
- 11. 循环：遍历 `filler`，当前变量为 `extra`。
- 12. 返回结果：`return bounded[:max_q]`。

**关键局部变量**
- `base_topic`、`bounded`、`deduped`、`extra`、`filler`、`hints`、`max_q`、`min_q`、`queries`

**代码结构要点（基于源码统计）**
- 控制结构：`if=6`、`for=1`、`while=0`、`try=0`、`return=3`。
- 主要调用：`append`, `extend`, `fromkeys`, `items`, `join`, `len`, `split`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def plan(self, topic: str, language: str) -> list[str]:
        base_topic = " ".join(topic.strip().split())
        if not base_topic:
            return []

        queries: list[str] = []
        if language == "en":
            queries.extend(
                [
                    f"{base_topic} survey",
                    f"{base_topic} benchmark",
                    f"{base_topic} challenges",
                    f"{base_topic} systematic review",
                ]
            )
        else:
            queries.extend(
                [
                    f"{base_topic} 综述",
                    f"{base_topic} 方法 对比",
                    f"{base_topic} 挑战 展望",
                ]
            )
            hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in base_topic]
            if hints:
                queries.append(f"{' '.join(hints)} survey")
                queries.append(f"{' '.join(hints)} benchmark")
            else:
                queries.append(f"{base_topic} survey")

        deduped = [q for q in dict.fromkeys(queries) if q]
        max_q = self.settings.planner_max_queries
        min_q = self.settings.planner_min_queries
        bounded = deduped[:max_q]
        if len(bounded) >= min_q:
            return bounded

        # Ensure minimum query count for stable retrieval.
        filler = [f"{base_topic} review", f"{base_topic} trend analysis"]
        for extra in filler:
            if extra not in bounded:
                bounded.append(extra)
            if len(bounded) >= min_q:
                break
        return bounded[:max_q]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `refine_queries`

**定义位置** `app/orchestrator/planner.py:79`

**函数签名**
```python
def refine_queries(self, topic: str, language: str, current_queries: list[str], iteration: int, deficit: int) -> list[str]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `current_queries` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `iteration` | `int` | `-` | 当前迭代轮次。 |
| `deficit` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`base = ' '.join(topic.strip().split())`。
- 2. 条件分支：`if not base`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`refined = list(dict.fromkeys(current_queries))`。
- 4. 条件分支：`if language == 'en'`，真分支 1 条语句，假分支 3 条语句。
- 5. 赋值：`refined_tagged = [f'{query} round{iteration + 1}' for query in candidates]`。
- 6. 循环：遍历 `refined_tagged`，当前变量为 `query`。
- 7. 条件分支：`if deficit >= 4 and language == 'en'`，真分支 2 条语句，假分支 1 条语句。
- 8. 返回结果：`return refined[:max(self.settings.planner_max_queries + 4, len(current_queries))]`。

**关键局部变量**
- `base`、`candidates`、`extra`、`hints`、`query`、`refined`、`refined_tagged`

**代码结构要点（基于源码统计）**
- 控制结构：`if=8`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`append`, `fromkeys`, `items`, `join`, `len`, `list`, `max`, `split`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def refine_queries(
        self,
        topic: str,
        language: str,
        current_queries: list[str],
        iteration: int,
        deficit: int,
    ) -> list[str]:
        base = " ".join(topic.strip().split())
        if not base:
            return current_queries

        refined = list(dict.fromkeys(current_queries))
        if language == "en":
            candidates = [
                f"{base} clinical evaluation",
                f"{base} reliability",
                f"{base} safety",
                f"{base} evidence grounded",
            ]
        else:
            candidates = [
                f"{base} 临床 评估",
                f"{base} 可靠性 安全性",
                f"{base} 事实 约束",
                f"{base} 应用 案例",
            ]
            hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in base]
            if hints:
                candidates.append(f"{' '.join(hints)} evidence grounded")
                candidates.append(f"{' '.join(hints)} clinical evaluation")

        # Add a deterministic refinement tag to avoid repeating exactly the same retrieval intent.
        refined_tagged = [f"{query} round{iteration+1}" for query in candidates]
        for query in refined_tagged:
            if query not in refined:
                refined.append(query)

        # Slightly expand when deficit is large.
        if deficit >= 4 and language == "en":
            extra = f"{base} recent progress"
            if extra not in refined:
                refined.append(extra)
        elif deficit >= 4:
            extra = f"{base} 最新 进展"
            if extra not in refined:
                refined.append(extra)

        return refined[: max(self.settings.planner_max_queries + 4, len(current_queries))]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `rebalance_queries`

**定义位置** `app/orchestrator/planner.py:129`

**函数签名**
```python
def rebalance_queries(self, *, topic: str, language: str, current_queries: list[str], dominant_source: str) -> list[str]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `current_queries` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `dominant_source` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`base = ' '.join(topic.strip().split())`。
- 2. 条件分支：`if not base`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`rebalanced = list(dict.fromkeys(current_queries))`。
- 4. 赋值：`dominant = dominant_source.strip().lower()`。
- 5. 条件分支：`if language == 'en'`，真分支 2 条语句，假分支 4 条语句。
- 6. 循环：遍历 `candidates`，当前变量为 `query`。
- 7. 返回结果：`return rebalanced[:max(self.settings.planner_max_queries + 6, len(current_queries))]`。

**关键局部变量**
- `base`、`candidates`、`dominant`、`hints`、`query`、`rebalanced`

**代码结构要点（基于源码统计）**
- 控制结构：`if=6`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`append`, `extend`, `fromkeys`, `items`, `join`, `len`, `list`, `lower`, `max`, `split`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def rebalance_queries(
        self,
        *,
        topic: str,
        language: str,
        current_queries: list[str],
        dominant_source: str,
    ) -> list[str]:
        base = " ".join(topic.strip().split())
        if not base:
            return current_queries

        rebalanced = list(dict.fromkeys(current_queries))
        dominant = dominant_source.strip().lower()

        if language == "en":
            candidates = [
                f"{base} systematic review",
                f"{base} evidence based",
                f"{base} clinical evaluation",
                f"{base} benchmark dataset",
            ]
            if dominant == "mock":
                candidates.extend(
                    [
                        f"{base} arxiv",
                        f"{base} pubmed",
                    ]
                )
        else:
            candidates = [
                f"{base} 系统综述",
                f"{base} 证据 评估",
                f"{base} 临床 验证",
                f"{base} 基准 数据集",
            ]
            if dominant == "mock":
                candidates.extend(
                    [
                        f"{base} arxiv",
                        f"{base} pubmed",
                    ]
                )
            hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in base]
            if hints:
                candidates.append(f"{' '.join(hints)} systematic review")

        for query in candidates:
            if query not in rebalanced:
                rebalanced.append(query)

        return rebalanced[: max(self.settings.planner_max_queries + 6, len(current_queries))]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`ZH_TO_EN_HINTS = {'大语言模型': 'large language model', '医疗': 'medical', '诊断': 'diagnosis', '决策系统': 'decision system', '临床': 'clinical', '幻觉': 'hallucination',...`。

**模块级源码片段**
```python
from app.core.config import get_settings

ZH_TO_EN_HINTS = {
    "大语言模型": "large language model",
    "医疗": "medical",
    "诊断": "diagnosis",
    "决策系统": "decision system",
    "临床": "clinical",
    "幻觉": "hallucination",
    "风险": "risk",
    "缓解": "mitigation",
    "放射科": "radiology",
    "报告生成": "report generation",
    "提示工程": "prompt engineering",
    "证据约束": "evidence grounded",
    "问答": "qa",
    "可靠性": "reliability",
    "多模态": "multimodal",
    "机器人": "robotics",
    "量子计算": "quantum computing",
    "密码学": "cryptography",
    "碳中和": "carbon neutral",
    "新能源": "new energy",
}


class QueryPlanner:
    """Rule-based query planner for Week 1 MVP."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def plan(self, topic: str, language: str) -> list[str]:
        base_topic = " ".join(topic.strip().split())
        if not base_topic:
            return []

        queries: list[str] = []
        if language == "en":
            queries.extend(
                [
                    f"{base_topic} survey",
                    f"{base_topic} benchmark",
                    f"{base_topic} challenges",
                    f"{base_topic} systematic review",
... # 省略 115 行 ...
                f"{base} 证据 评估",
                f"{base} 临床 验证",
                f"{base} 基准 数据集",
            ]
            if dominant == "mock":
                candidates.extend(
                    [
                        f"{base} arxiv",
                        f"{base} pubmed",
                    ]
                )
            hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in base]
            if hints:
                candidates.append(f"{' '.join(hints)} systematic review")

        for query in candidates:
            if query not in rebalanced:
                rebalanced.append(query)

        return rebalanced[: max(self.settings.planner_max_queries + 6, len(current_queries))]
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/orchestrator/runtime.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `app.orchestrator.pipeline -> AgentOrchestrator`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`0`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`orchestrator = AgentOrchestrator()`。

**模块级源码片段**
```python
from app.orchestrator.pipeline import AgentOrchestrator

orchestrator = AgentOrchestrator()

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

## 本章实操建议
建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。
