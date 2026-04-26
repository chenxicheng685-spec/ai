# 第12章：Eval 层（函数级源码说明书）

## 本章目标
理解回归评测和检索评测的具体指标计算实现。

## 本章覆盖文件
- `app/eval/__init__.py`
- `app/eval/regression_suite.py`
- `app/eval/retrieval_eval_suite.py`
- `app/eval/run_regression.py`
- `app/eval/run_retrieval_eval.py`

## 逐文件源码讲解

### 文件 `app/eval/__init__.py`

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
- 1. 执行表达式：`'Evaluation utilities for deterministic quality checks and retrieval benchmarking.'`。

**模块级源码片段**
```python
"""Evaluation utilities for deterministic quality checks and retrieval benchmarking."""
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/eval/regression_suite.py`

**文件用途**
生成质量回归评测实现。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `json`
- `os`
- `dataclasses -> asdict, dataclass, field`
- `datetime -> datetime, timezone`
- `pathlib -> Path`
- `statistics -> mean`
- `typing -> Any`
- `pydantic -> BaseModel, Field`
- `app.core.config -> get_settings`
- `app.orchestrator.pipeline -> AgentOrchestrator`
- `app.schemas.generate -> GenerateRequest, GenerateResponse`
- `app.tools.search_utils -> matches_domain_constraint, matches_topic_anchors`

**结构概览**
- 顶层函数数量：`9`，顶层类数量：`4`。

**顶层函数逐个讲解**
#### 函数 `load_regression_cases`

**定义位置** `app/eval/regression_suite.py:91`

**函数签名**
```python
def load_regression_cases(path: str | Path) -> RegressionSuiteDataset
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `path` | `str | Path` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`RegressionSuiteDataset`。

**执行流程（按源码顺序）**
- 1. 赋值：`raw = json.loads(Path(path).read_text(encoding='utf-8'))`。
- 2. 返回结果：`return RegressionSuiteDataset.model_validate(raw)`。

**关键局部变量**
- `raw`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`Path`, `loads`, `model_validate`, `read_text`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def load_regression_cases(path: str | Path) -> RegressionSuiteDataset:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return RegressionSuiteDataset.model_validate(raw)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_extract_tool_names`

**定义位置** `app/eval/regression_suite.py:96`

**函数签名**
```python
def _extract_tool_names(response: GenerateResponse) -> list[str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `response` | `GenerateResponse` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if response.runTrace is None`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return [step.tool for step in response.runTrace.steps]`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _extract_tool_names(response: GenerateResponse) -> list[str]:
    if response.runTrace is None:
        return []
    return [step.tool for step in response.runTrace.steps]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_calc_relevance_ratio`

**定义位置** `app/eval/regression_suite.py:102`

**函数签名**
```python
def _calc_relevance_ratio(topic: str, references: list[dict[str, Any]]) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `references` | `list[dict[str, Any]]` | `-` | 引用列表。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not references`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`hits = 0`。
- 3. 循环：遍历 `references`，当前变量为 `ref`。
- 4. 返回结果：`return round(hits / len(references), 4)`。

**关键局部变量**
- `hits`、`ref`、`title`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`get`, `len`, `matches_topic_anchors`, `round`, `str`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _calc_relevance_ratio(topic: str, references: list[dict[str, Any]]) -> float:
    if not references:
        return 0.0
    hits = 0
    for ref in references:
        title = str(ref.get("title", ""))
        if matches_topic_anchors(topic, title, ""):
            hits += 1
    return round(hits / len(references), 4)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_calc_domain_ratio`

**定义位置** `app/eval/regression_suite.py:113`

**函数签名**
```python
def _calc_domain_ratio(topic: str, references: list[dict[str, Any]]) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `references` | `list[dict[str, Any]]` | `-` | 引用列表。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not references`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`hits = 0`。
- 3. 循环：遍历 `references`，当前变量为 `ref`。
- 4. 返回结果：`return round(hits / len(references), 4)`。

**关键局部变量**
- `hits`、`ref`、`title`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`get`, `len`, `matches_domain_constraint`, `round`, `str`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _calc_domain_ratio(topic: str, references: list[dict[str, Any]]) -> float:
    if not references:
        return 0.0
    hits = 0
    for ref in references:
        title = str(ref.get("title", ""))
        if matches_domain_constraint(topic, title, ""):
            hits += 1
    return round(hits / len(references), 4)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_check_alignment`

**定义位置** `app/eval/regression_suite.py:124`

**函数签名**
```python
def _check_alignment(references: list[dict[str, Any]], evidence: list[dict[str, Any]], claim_map: list[dict[str, Any]]) -> bool
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `references` | `list[dict[str, Any]]` | `-` | 引用列表。 |
| `evidence` | `list[dict[str, Any]]` | `-` | 证据块集合（RAG 召回结果）。 |
| `claim_map` | `list[dict[str, Any]]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 赋值：`used_evidence_ids = {evidence_id for item in claim_map for evidence_id in item.get('evidenceIds', []) if isinstance(evidence_id, str)}`。
- 2. 赋值：`used_titles = {item.get('title', '') for item in evidence if item.get('chunkId', '') in used_evidence_ids}`。
- 3. 赋值：`ref_titles = {item.get('title', '') for item in references}`。
- 4. 返回结果：`return ref_titles == used_titles`。

**关键局部变量**
- `ref_titles`、`used_evidence_ids`、`used_titles`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`get`, `isinstance`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _check_alignment(
    references: list[dict[str, Any]],
    evidence: list[dict[str, Any]],
    claim_map: list[dict[str, Any]],
) -> bool:
    used_evidence_ids = {
        evidence_id
        for item in claim_map
        for evidence_id in item.get("evidenceIds", [])
        if isinstance(evidence_id, str)
    }
    used_titles = {
        item.get("title", "")
        for item in evidence
        if item.get("chunkId", "") in used_evidence_ids
    }
    ref_titles = {item.get("title", "") for item in references}
    return ref_titles == used_titles
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `evaluate_case_response`

**定义位置** `app/eval/regression_suite.py:144`

**函数签名**
```python
def evaluate_case_response(case: RegressionCase, response: GenerateResponse) -> CaseResult
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `case` | `RegressionCase` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `response` | `GenerateResponse` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`CaseResult`。

**执行流程（按源码顺序）**
- 1. 赋值：`payload = response.model_dump()`。
- 2. 赋值：`references = payload.get('references', [])`。
- 3. 赋值：`evidence = payload.get('evidence', [])`。
- 4. 赋值：`claim_map = payload.get('claimEvidenceMap', [])`。
- 5. 赋值：`grounding = payload.get('groundingValidation', {}) or {}`。
- 6. 赋值：`tool_names = _extract_tool_names(response)`。
- 7. 赋值：`missing_tools = [tool for tool in case.requiredTools if tool not in tool_names]`。
- 8. 赋值：`reference_count = int(payload.get('referenceCount', len(references)))`。
- 9. 赋值：`grounded_ratio = float(grounding.get('groundedRatio', 0.0))`。
- 10. 赋值：`relevance_ratio = _calc_relevance_ratio(case.topic, references)`。
- 11. 赋值：`domain_ratio = _calc_domain_ratio(case.topic, references)`。
- 12. 赋值：`aligned_references = _check_alignment(references, evidence, claim_map)`。
- 13. 赋值：`claims_total = int(grounding.get('claimsTotal', 0))`。
- 14. 赋值：`evidence_count = len(evidence)`。
- 15. 赋值：`checks = {'status_success': payload.get('status') == 'success', 'reference_count_ok': reference_count >= case.minReferenceCount, 'grounded_ratio_o...`。
- 16. 注解赋值：`failures: list[str] = []`。
- 17. 条件分支：`if not checks['status_success']`，真分支 1 条语句，假分支 0 条语句。
- 18. 条件分支：`if not checks['reference_count_ok']`，真分支 1 条语句，假分支 0 条语句。
- 19. 条件分支：`if not checks['grounded_ratio_ok']`，真分支 1 条语句，假分支 0 条语句。
- 20. 条件分支：`if not checks['relevance_ratio_ok']`，真分支 1 条语句，假分支 0 条语句。
- 21. 条件分支：`if not checks['required_tools_ok']`，真分支 1 条语句，假分支 0 条语句。
- 22. 条件分支：`if not checks['aligned_references_ok']`，真分支 1 条语句，假分支 0 条语句。
- 23. 返回结果：`return CaseResult(case_id=case.id, topic=case.topic, status=str(payload.get('status', '')), passed=all(checks.values()), failures=failures, chec...`。

**关键局部变量**
- `aligned_references`、`checks`、`claim_map`、`claims_total`、`domain_ratio`、`evidence`、`evidence_count`、`failures`、`grounded_ratio`、`grounding`、`missing_tools`、`payload`、`reference_count`、`references`、`relevance_ratio`、`tool_names`

**代码结构要点（基于源码统计）**
- 控制结构：`if=6`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`CaseMetrics`, `CaseResult`, `_calc_domain_ratio`, `_calc_relevance_ratio`, `_check_alignment`, `_extract_tool_names`, `all`, `append`, `float`, `get`, `int`, `join`, `len`, `model_dump`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def evaluate_case_response(case: RegressionCase, response: GenerateResponse) -> CaseResult:
    payload = response.model_dump()
    references = payload.get("references", [])
    evidence = payload.get("evidence", [])
    claim_map = payload.get("claimEvidenceMap", [])
    grounding = payload.get("groundingValidation", {}) or {}
    tool_names = _extract_tool_names(response)
    missing_tools = [tool for tool in case.requiredTools if tool not in tool_names]

    reference_count = int(payload.get("referenceCount", len(references)))
    grounded_ratio = float(grounding.get("groundedRatio", 0.0))
    relevance_ratio = _calc_relevance_ratio(case.topic, references)
    domain_ratio = _calc_domain_ratio(case.topic, references)
    aligned_references = _check_alignment(references, evidence, claim_map)
    claims_total = int(grounding.get("claimsTotal", 0))
    evidence_count = len(evidence)

    checks = {
        "status_success": payload.get("status") == "success",
        "reference_count_ok": reference_count >= case.minReferenceCount,
        "grounded_ratio_ok": grounded_ratio >= case.minGroundedRatio,
        "relevance_ratio_ok": relevance_ratio >= case.minRelevanceRatio,
        "required_tools_ok": len(missing_tools) == 0,
        "aligned_references_ok": (
            aligned_references if case.requireAlignedReferences else True
        ),
    }

    failures: list[str] = []
    if not checks["status_success"]:
        failures.append("status!=success")
    if not checks["reference_count_ok"]:
        failures.append(
            f"reference_count<{case.minReferenceCount} (actual={reference_count})"
        )
    if not checks["grounded_ratio_ok"]:
        failures.append(
            f"grounded_ratio<{case.minGroundedRatio} (actual={grounded_ratio})"
        )
    if not checks["relevance_ratio_ok"]:
        failures.append(
            f"relevance_ratio<{case.minRelevanceRatio} (actual={relevance_ratio})"
        )
    if not checks["required_tools_ok"]:
        failures.append(f"missing_tools={','.join(missing_tools)}")
    if not checks["aligned_references_ok"]:
        failures.append("references_not_aligned_with_claims")

    return CaseResult(
        case_id=case.id,
        topic=case.topic,
        status=str(payload.get("status", "")),
        passed=all(checks.values()),
        failures=failures,
        checks=checks,
        metrics=CaseMetrics(
            reference_count=reference_count,
            grounded_ratio=grounded_ratio,
            relevance_ratio=relevance_ratio,
            domain_ratio=domain_ratio,
            aligned_references=aligned_references,
            claims_total=claims_total,
            evidence_count=evidence_count,
        ),
        required_tools_missing=missing_tools,
        tool_names=tool_names,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_build_summary`

**定义位置** `app/eval/regression_suite.py:213`

**函数签名**
```python
def _build_summary(results: list[CaseResult]) -> dict[str, Any]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `results` | `list[CaseResult]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, Any]`。

**执行流程（按源码顺序）**
- 1. 赋值：`total = len(results)`。
- 2. 赋值：`passed_results = [item for item in results if item.passed]`。
- 3. 赋值：`metrics = [item.metrics for item in results if item.metrics is not None]`。
- 4. 赋值：`reference_counts = [metric.reference_count for metric in metrics]`。
- 5. 赋值：`grounded_ratios = [metric.grounded_ratio for metric in metrics]`。
- 6. 赋值：`relevance_ratios = [metric.relevance_ratio for metric in metrics]`。
- 7. 赋值：`domain_ratios = [metric.domain_ratio for metric in metrics]`。
- 8. 赋值：`evidence_counts = [metric.evidence_count for metric in metrics]`。
- 9. 赋值：`aligned_count = sum((1 for metric in metrics if metric.aligned_references))`。
- 10. 返回结果：`return {'totalCases': total, 'passedCases': len(passed_results), 'failedCases': total - len(passed_results), 'passRate': round(len(passed_result...`。

**关键局部变量**
- `aligned_count`、`domain_ratios`、`evidence_counts`、`grounded_ratios`、`metrics`、`passed_results`、`reference_counts`、`relevance_ratios`、`total`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`len`, `mean`, `round`, `sum`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_summary(results: list[CaseResult]) -> dict[str, Any]:
    total = len(results)
    passed_results = [item for item in results if item.passed]
    metrics = [item.metrics for item in results if item.metrics is not None]
    reference_counts = [metric.reference_count for metric in metrics]
    grounded_ratios = [metric.grounded_ratio for metric in metrics]
    relevance_ratios = [metric.relevance_ratio for metric in metrics]
    domain_ratios = [metric.domain_ratio for metric in metrics]
    evidence_counts = [metric.evidence_count for metric in metrics]
    aligned_count = sum(1 for metric in metrics if metric.aligned_references)

    return {
        "totalCases": total,
        "passedCases": len(passed_results),
        "failedCases": total - len(passed_results),
        "passRate": round((len(passed_results) / total), 4) if total else 0.0,
        "avgReferenceCount": round(mean(reference_counts), 4) if reference_counts else 0.0,
        "avgGroundedRatio": round(mean(grounded_ratios), 4) if grounded_ratios else 0.0,
        "avgRelevanceRatio": round(mean(relevance_ratios), 4) if relevance_ratios else 0.0,
        "avgDomainRatio": round(mean(domain_ratios), 4) if domain_ratios else 0.0,
        "avgEvidenceCount": round(mean(evidence_counts), 4) if evidence_counts else 0.0,
        "alignedReferenceRate": round((aligned_count / total), 4) if total else 0.0,
    }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_apply_deterministic_overrides`

**定义位置** `app/eval/regression_suite.py:238`

**函数签名**
```python
def _apply_deterministic_overrides() -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`os.environ['VECTOR_RETRIEVAL_ENABLED'] = 'false'`。
- 2. 赋值：`os.environ['RETRIEVAL_MODE'] = 'lexical'`。
- 3. 赋值：`os.environ['SEARCH_MODE'] = 'mock'`。
- 4. 赋值：`os.environ['SEARCH_FALLBACK_TO_MOCK'] = 'true'`。
- 5. 赋值：`os.environ['MEMORY_ENABLED'] = 'false'`。
- 6. 赋值：`os.environ['REACT_DECIDER_MODE'] = 'rule'`。
- 7. 赋值：`os.environ['REACT_FORCE_DECIDER'] = 'false'`。
- 8. 赋值：`os.environ['KB_ENABLED'] = 'false'`。
- 9. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _apply_deterministic_overrides() -> None:
    os.environ["VECTOR_RETRIEVAL_ENABLED"] = "false"
    os.environ["RETRIEVAL_MODE"] = "lexical"
    os.environ["SEARCH_MODE"] = "mock"
    os.environ["SEARCH_FALLBACK_TO_MOCK"] = "true"
    os.environ["MEMORY_ENABLED"] = "false"
    os.environ["REACT_DECIDER_MODE"] = "rule"
    os.environ["REACT_FORCE_DECIDER"] = "false"
    os.environ["KB_ENABLED"] = "false"
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `run_regression_suite`

**定义位置** `app/eval/regression_suite.py:250`

**函数签名**
```python
def run_regression_suite(*, dataset_path: str | Path, output_path: str | Path, deterministic: bool = True, max_cases: int | None = None) -> dict[str, Any]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `dataset_path` | `str | Path` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `output_path` | `str | Path` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `deterministic` | `bool` | `True` | 普通参数，具体语义请结合调用上下文理解。 |
| `max_cases` | `int | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, Any]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if deterministic`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`dataset = load_regression_cases(dataset_path)`。
- 3. 赋值：`cases = dataset.cases[:max_cases] if max_cases else dataset.cases`。
- 4. 赋值：`orchestrator = AgentOrchestrator()`。
- 5. 注解赋值：`results: list[CaseResult] = []`。
- 6. 循环：遍历 `cases`，当前变量为 `case`。
- 7. 赋值：`summary = _build_summary(results)`。
- 8. 赋值：`report = {'generatedAt': datetime.now(timezone.utc).isoformat(), 'datasetVersion': dataset.version, 'datasetDescription': dataset.description, 'de...`。
- 9. 赋值：`output_file = Path(output_path)`。
- 10. 执行表达式：`output_file.parent.mkdir(parents=True, exist_ok=True)`。
- 11. 执行表达式：`output_file.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')`。
- 12. 返回结果：`return report`。

**关键局部变量**
- `case`、`cases`、`dataset`、`orchestrator`、`output_file`、`payload`、`report`、`response`、`results`、`summary`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`AgentOrchestrator`, `GenerateRequest`, `Path`, `_apply_deterministic_overrides`, `_build_summary`, `append`, `dumps`, `evaluate_case_response`, `isoformat`, `load_regression_cases`, `mkdir`, `now`, `run`, `to_dict`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def run_regression_suite(
    *,
    dataset_path: str | Path,
    output_path: str | Path,
    deterministic: bool = True,
    max_cases: int | None = None,
) -> dict[str, Any]:
    if deterministic:
        _apply_deterministic_overrides()

    dataset = load_regression_cases(dataset_path)
    cases = dataset.cases[:max_cases] if max_cases else dataset.cases
    orchestrator = AgentOrchestrator()
    results: list[CaseResult] = []

    for case in cases:
        payload = GenerateRequest(
            taskId=f"regression-{case.id}",
            topic=case.topic,
            language=case.language,
            maxReferences=case.maxReferences,
            searchDepth=case.searchDepth,
            useExternalKnowledge=case.useExternalKnowledge,
        )
        response = orchestrator.run(payload)
        results.append(evaluate_case_response(case, response))

    summary = _build_summary(results)
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "datasetVersion": dataset.version,
        "datasetDescription": dataset.description,
        "deterministic": deterministic,
        "summary": summary,
        "results": [item.to_dict() for item in results],
    }

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `RegressionCase`

- 定义位置：`app/eval/regression_suite.py:41`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `RegressionSuiteDataset`

- 定义位置：`app/eval/regression_suite.py:55`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `CaseMetrics`

- 定义位置：`app/eval/regression_suite.py:62`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `CaseResult`

- 定义位置：`app/eval/regression_suite.py:73`
- 方法数量：`1`

#### 方法 `to_dict`

**定义位置** `app/eval/regression_suite.py:84`

**函数签名**
```python
def to_dict(self) -> dict[str, Any]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`dict[str, Any]`。

**执行流程（按源码顺序）**
- 1. 赋值：`payload = asdict(self)`。
- 2. 条件分支：`if self.metrics is not None`，真分支 1 条语句，假分支 0 条语句。
- 3. 返回结果：`return payload`。

**关键局部变量**
- `payload`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`asdict`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        if self.metrics is not None:
            payload["metrics"] = asdict(self.metrics)
        return payload
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`DEFAULT_REQUIRED_TOOLS = ['plan_queries', 'search_literature', 'rank_and_dedup', 'rerank_candidates', 'topic_filter', 'summarize_papers', 'fetch_content', 'chunk_...`。

**模块级源码片段**
```python
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any

from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.orchestrator.pipeline import AgentOrchestrator
from app.schemas.generate import GenerateRequest, GenerateResponse
from app.tools.search_utils import matches_domain_constraint, matches_topic_anchors

DEFAULT_REQUIRED_TOOLS = [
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


class RegressionCase(BaseModel):
    id: str = Field(..., min_length=1)
    topic: str = Field(..., min_length=3)
    language: str = Field(default="zh")
    maxReferences: int = Field(default=10, ge=5, le=50)
... # 省略 228 行 ...
        response = orchestrator.run(payload)
        results.append(evaluate_case_response(case, response))

    summary = _build_summary(results)
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "datasetVersion": dataset.version,
        "datasetDescription": dataset.description,
        "deterministic": deterministic,
        "summary": summary,
        "results": [item.to_dict() for item in results],
    }

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/eval/retrieval_eval_suite.py`

**文件用途**
检索质量评测实现（Recall@K/MRR/nDCG）。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `json`
- `math`
- `os`
- `dataclasses -> asdict, dataclass, field`
- `datetime -> datetime, timezone`
- `pathlib -> Path`
- `statistics -> mean`
- `typing -> Any`
- `pydantic -> BaseModel, Field`
- `app.core.config -> get_settings`
- `app.rag.chunker -> Chunker`
- `app.rag.retriever -> EvidenceRetriever`
- `app.schemas.generate -> FetchedDocument`

**结构概览**
- 顶层函数数量：`8`，顶层类数量：`5`。

**顶层函数逐个讲解**
#### 函数 `load_retrieval_dataset`

**定义位置** `app/eval/retrieval_eval_suite.py:74`

**函数签名**
```python
def load_retrieval_dataset(path: str | Path) -> RetrievalEvalDataset
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `path` | `str | Path` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`RetrievalEvalDataset`。

**执行流程（按源码顺序）**
- 1. 赋值：`raw = json.loads(Path(path).read_text(encoding='utf-8'))`。
- 2. 返回结果：`return RetrievalEvalDataset.model_validate(raw)`。

**关键局部变量**
- `raw`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`Path`, `loads`, `model_validate`, `read_text`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def load_retrieval_dataset(path: str | Path) -> RetrievalEvalDataset:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return RetrievalEvalDataset.model_validate(raw)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_apply_deterministic_overrides`

**定义位置** `app/eval/retrieval_eval_suite.py:79`

**函数签名**
```python
def _apply_deterministic_overrides() -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`os.environ['RAG_MIN_SCORE'] = '0.0'`。
- 2. 赋值：`os.environ['RAG_TOP_K'] = '12'`。
- 3. 赋值：`os.environ['RAG_PER_PAPER_LIMIT'] = '4'`。
- 4. 赋值：`os.environ['RAG_MULTI_QUERY_ENABLED'] = 'true'`。
- 5. 赋值：`os.environ['RAG_MULTI_QUERY_MAX_QUERIES'] = '5'`。
- 6. 执行表达式：`get_settings.cache_clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`cache_clear`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _apply_deterministic_overrides() -> None:
    os.environ["RAG_MIN_SCORE"] = "0.0"
    os.environ["RAG_TOP_K"] = "12"
    os.environ["RAG_PER_PAPER_LIMIT"] = "4"
    os.environ["RAG_MULTI_QUERY_ENABLED"] = "true"
    os.environ["RAG_MULTI_QUERY_MAX_QUERIES"] = "5"
    get_settings.cache_clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_unique_preserve_order`

**定义位置** `app/eval/retrieval_eval_suite.py:88`

**函数签名**
```python
def _unique_preserve_order(items: list[str]) -> list[str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `items` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`seen: set[str] = set()`。
- 2. 注解赋值：`ordered: list[str] = []`。
- 3. 循环：遍历 `items`，当前变量为 `item`。
- 4. 返回结果：`return ordered`。

**关键局部变量**
- `item`、`ordered`、`seen`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`add`, `append`, `set`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _unique_preserve_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        ordered.append(item)
    return ordered
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_dcg`

**定义位置** `app/eval/retrieval_eval_suite.py:99`

**函数签名**
```python
def _dcg(binary_hits: list[int]) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `binary_hits` | `list[int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 赋值：`total = 0.0`。
- 2. 循环：遍历 `enumerate(binary_hits, start=1)`，当前变量为 `(idx, hit)`。
- 3. 返回结果：`return total`。

**关键局部变量**
- `hit`、`idx`、`total`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`enumerate`, `log2`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _dcg(binary_hits: list[int]) -> float:
    total = 0.0
    for idx, hit in enumerate(binary_hits, start=1):
        if hit:
            total += 1.0 / math.log2(idx + 1)
    return total
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_compute_metrics_at_k`

**定义位置** `app/eval/retrieval_eval_suite.py:107`

**函数签名**
```python
def _compute_metrics_at_k(*, ranked_papers: list[str], relevant_set: set[str], k: int) -> dict[str, float | int | bool]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `ranked_papers` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `relevant_set` | `set[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `k` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, float | int | bool]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if k <= 0`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`top_k = ranked_papers[:k]`。
- 3. 赋值：`hit_count = sum((1 for pid in top_k if pid in relevant_set))`。
- 4. 赋值：`recall = hit_count / max(1, len(relevant_set))`。
- 5. 赋值：`precision = hit_count / k`。
- 6. 赋值：`hit = hit_count > 0`。
- 7. 赋值：`reciprocal_rank = 0.0`。
- 8. 循环：遍历 `enumerate(top_k, start=1)`，当前变量为 `(idx, pid)`。
- 9. 赋值：`gains = [1 if pid in relevant_set else 0 for pid in top_k]`。
- 10. 赋值：`dcg = _dcg(gains)`。
- 11. 赋值：`ideal_hits = min(len(relevant_set), k)`。
- 12. 赋值：`idcg = _dcg([1] * ideal_hits) if ideal_hits > 0 else 1.0`。
- 13. 赋值：`ndcg = dcg / idcg if idcg > 0 else 0.0`。
- 14. 返回结果：`return {'hit': hit, 'hitCount': hit_count, 'recall': round(recall, 4), 'precision': round(precision, 4), 'mrr': round(reciprocal_rank, 4), 'ndcg...`。

**关键局部变量**
- `dcg`、`gains`、`hit`、`hit_count`、`idcg`、`ideal_hits`、`idx`、`ndcg`、`pid`、`precision`、`recall`、`reciprocal_rank`、`top_k`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ValueError`, `_dcg`, `enumerate`, `len`, `max`, `min`, `round`, `sum`。
- 可能抛出异常（源码中显式 `raise`）：`ValueError`。

**源码片段（真实代码）**
```python
def _compute_metrics_at_k(
    *,
    ranked_papers: list[str],
    relevant_set: set[str],
    k: int,
) -> dict[str, float | int | bool]:
    if k <= 0:
        raise ValueError("k must be positive")

    top_k = ranked_papers[:k]
    hit_count = sum(1 for pid in top_k if pid in relevant_set)
    recall = hit_count / max(1, len(relevant_set))
    precision = hit_count / k
    hit = hit_count > 0

    reciprocal_rank = 0.0
    for idx, pid in enumerate(top_k, start=1):
        if pid in relevant_set:
            reciprocal_rank = 1.0 / idx
            break

    gains = [1 if pid in relevant_set else 0 for pid in top_k]
    dcg = _dcg(gains)
    ideal_hits = min(len(relevant_set), k)
    idcg = _dcg([1] * ideal_hits) if ideal_hits > 0 else 1.0
    ndcg = dcg / idcg if idcg > 0 else 0.0

    return {
        "hit": hit,
        "hitCount": hit_count,
        "recall": round(recall, 4),
        "precision": round(precision, 4),
        "mrr": round(reciprocal_rank, 4),
        "ndcg": round(ndcg, 4),
    }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `evaluate_retrieval_case`

**定义位置** `app/eval/retrieval_eval_suite.py:144`

**函数签名**
```python
def evaluate_retrieval_case(*, case: RetrievalEvalCase, ranked_papers: list[str], evidence_count: int) -> RetrievalCaseResult
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `case` | `RetrievalEvalCase` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `ranked_papers` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence_count` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`RetrievalCaseResult`。

**执行流程（按源码顺序）**
- 1. 赋值：`relevant = _unique_preserve_order(case.relevantPaperIds)`。
- 2. 赋值：`relevant_set = set(relevant)`。
- 3. 赋值：`predicted = _unique_preserve_order(ranked_papers)`。
- 4. 赋值：`k_values = sorted({max(1, int(k)) for k in case.kValues})`。
- 5. 赋值：`max_k = k_values[-1]`。
- 6. 赋值：`metrics_at_k = {str(k): _compute_metrics_at_k(ranked_papers=predicted, relevant_set=relevant_set, k=k) for k in k_values}`。
- 7. 赋值：`max_k_metrics = metrics_at_k[str(max_k)]`。
- 8. 赋值：`checks = {'non_empty_evidence': evidence_count > 0, 'recall_at_max_k_ok': float(max_k_metrics['recall']) >= case.minRecallAtMaxK, 'mrr_at_max_k_ok...`。
- 9. 注解赋值：`failures: list[str] = []`。
- 10. 条件分支：`if not checks['non_empty_evidence']`，真分支 1 条语句，假分支 0 条语句。
- 11. 条件分支：`if not checks['recall_at_max_k_ok']`，真分支 1 条语句，假分支 0 条语句。
- 12. 条件分支：`if not checks['mrr_at_max_k_ok']`，真分支 1 条语句，假分支 0 条语句。
- 13. 条件分支：`if not checks['ndcg_at_max_k_ok']`，真分支 1 条语句，假分支 0 条语句。
- 14. 赋值：`missing_relevant = [pid for pid in relevant if pid not in predicted[:max_k]]`。
- 15. 返回结果：`return RetrievalCaseResult(case_id=case.id, query=case.query, passed=all(checks.values()), failures=failures, checks=checks, metrics=CaseMetrics...`。

**关键局部变量**
- `checks`、`failures`、`k_values`、`max_k`、`max_k_metrics`、`metrics_at_k`、`missing_relevant`、`predicted`、`relevant`、`relevant_set`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`CaseMetrics`, `RetrievalCaseResult`, `_compute_metrics_at_k`, `_unique_preserve_order`, `all`, `append`, `float`, `int`, `len`, `max`, `set`, `sorted`, `str`, `values`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def evaluate_retrieval_case(
    *,
    case: RetrievalEvalCase,
    ranked_papers: list[str],
    evidence_count: int,
) -> RetrievalCaseResult:
    relevant = _unique_preserve_order(case.relevantPaperIds)
    relevant_set = set(relevant)
    predicted = _unique_preserve_order(ranked_papers)
    k_values = sorted({max(1, int(k)) for k in case.kValues})
    max_k = k_values[-1]

    metrics_at_k = {
        str(k): _compute_metrics_at_k(ranked_papers=predicted, relevant_set=relevant_set, k=k)
        for k in k_values
    }
    max_k_metrics = metrics_at_k[str(max_k)]

    checks = {
        "non_empty_evidence": evidence_count > 0,
        "recall_at_max_k_ok": float(max_k_metrics["recall"]) >= case.minRecallAtMaxK,
        "mrr_at_max_k_ok": float(max_k_metrics["mrr"]) >= case.minMrrAtMaxK,
        "ndcg_at_max_k_ok": float(max_k_metrics["ndcg"]) >= case.minNdcgAtMaxK,
    }

    failures: list[str] = []
    if not checks["non_empty_evidence"]:
        failures.append("empty_evidence")
    if not checks["recall_at_max_k_ok"]:
        failures.append(
            f"recall@{max_k}<{case.minRecallAtMaxK} (actual={max_k_metrics['recall']})"
        )
    if not checks["mrr_at_max_k_ok"]:
        failures.append(f"mrr@{max_k}<{case.minMrrAtMaxK} (actual={max_k_metrics['mrr']})")
    if not checks["ndcg_at_max_k_ok"]:
        failures.append(
            f"ndcg@{max_k}<{case.minNdcgAtMaxK} (actual={max_k_metrics['ndcg']})"
        )

    missing_relevant = [pid for pid in relevant if pid not in predicted[:max_k]]
    return RetrievalCaseResult(
        case_id=case.id,
        query=case.query,
        passed=all(checks.values()),
        failures=failures,
        checks=checks,
        metrics=CaseMetrics(
            evidence_count=evidence_count,
            unique_papers_count=len(predicted),
            metrics_at_k=metrics_at_k,
        ),
        relevant_paper_ids=relevant,
        predicted_paper_ids=predicted,
        missing_relevant_paper_ids=missing_relevant,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_build_summary`

**定义位置** `app/eval/retrieval_eval_suite.py:201`

**函数签名**
```python
def _build_summary(results: list[RetrievalCaseResult]) -> dict[str, Any]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `results` | `list[RetrievalCaseResult]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, Any]`。

**执行流程（按源码顺序）**
- 1. 赋值：`total = len(results)`。
- 2. 赋值：`passed = [item for item in results if item.passed]`。
- 3. 赋值：`metrics = [item.metrics for item in results if item.metrics is not None]`。
- 4. 注解赋值：`recall_values_by_k: dict[str, list[float]] = {}`。
- 5. 注解赋值：`mrr_values_by_k: dict[str, list[float]] = {}`。
- 6. 注解赋值：`ndcg_values_by_k: dict[str, list[float]] = {}`。
- 7. 注解赋值：`precision_values_by_k: dict[str, list[float]] = {}`。
- 8. 注解赋值：`hit_values_by_k: dict[str, list[float]] = {}`。
- 9. 循环：遍历 `metrics`，当前变量为 `metric`。
- 10. 定义内部函数：`_avg`（延迟到调用时执行）。
- 11. 赋值：`evidence_counts = [metric.evidence_count for metric in metrics]`。
- 12. 赋值：`unique_papers_counts = [metric.unique_papers_count for metric in metrics]`。
- 13. 返回结果：`return {'totalCases': total, 'passedCases': len(passed), 'failedCases': total - len(passed), 'passRate': round(len(passed) / total, 4) if total ...`。

**关键局部变量**
- `evidence_counts`、`hit_values_by_k`、`item`、`k`、`metric`、`metrics`、`mrr_values_by_k`、`ndcg_values_by_k`、`passed`、`precision_values_by_k`、`recall_values_by_k`、`total`、`unique_papers_counts`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=2`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_avg`, `append`, `bool`, `float`, `int`, `items`, `len`, `mean`, `round`, `setdefault`, `sorted`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_summary(results: list[RetrievalCaseResult]) -> dict[str, Any]:
    total = len(results)
    passed = [item for item in results if item.passed]
    metrics = [item.metrics for item in results if item.metrics is not None]

    recall_values_by_k: dict[str, list[float]] = {}
    mrr_values_by_k: dict[str, list[float]] = {}
    ndcg_values_by_k: dict[str, list[float]] = {}
    precision_values_by_k: dict[str, list[float]] = {}
    hit_values_by_k: dict[str, list[float]] = {}

    for metric in metrics:
        for k, item in metric.metrics_at_k.items():
            recall_values_by_k.setdefault(k, []).append(float(item["recall"]))
            mrr_values_by_k.setdefault(k, []).append(float(item["mrr"]))
            ndcg_values_by_k.setdefault(k, []).append(float(item["ndcg"]))
            precision_values_by_k.setdefault(k, []).append(float(item["precision"]))
            hit_values_by_k.setdefault(k, []).append(1.0 if bool(item["hit"]) else 0.0)

    def _avg(values_by_k: dict[str, list[float]]) -> dict[str, float]:
        return {
            k: round(mean(values), 4) if values else 0.0
            for k, values in sorted(values_by_k.items(), key=lambda row: int(row[0]))
        }

    evidence_counts = [metric.evidence_count for metric in metrics]
    unique_papers_counts = [metric.unique_papers_count for metric in metrics]

    return {
        "totalCases": total,
        "passedCases": len(passed),
        "failedCases": total - len(passed),
        "passRate": round((len(passed) / total), 4) if total else 0.0,
        "avgRecallAtK": _avg(recall_values_by_k),
        "avgMRRAtK": _avg(mrr_values_by_k),
        "avgNDCGAtK": _avg(ndcg_values_by_k),
        "avgPrecisionAtK": _avg(precision_values_by_k),
        "hitRateAtK": _avg(hit_values_by_k),
        "avgEvidenceCount": round(mean(evidence_counts), 4) if evidence_counts else 0.0,
        "avgUniquePapersCount": (
            round(mean(unique_papers_counts), 4) if unique_papers_counts else 0.0
        ),
    }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `run_retrieval_eval_suite`

**定义位置** `app/eval/retrieval_eval_suite.py:246`

**函数签名**
```python
def run_retrieval_eval_suite(*, dataset_path: str | Path, output_path: str | Path, deterministic: bool = True, max_cases: int | None = None) -> dict[str, Any]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `dataset_path` | `str | Path` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `output_path` | `str | Path` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `deterministic` | `bool` | `True` | 普通参数，具体语义请结合调用上下文理解。 |
| `max_cases` | `int | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, Any]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if deterministic`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`dataset = load_retrieval_dataset(dataset_path)`。
- 3. 赋值：`cases = dataset.cases[:max_cases] if max_cases else dataset.cases`。
- 4. 赋值：`retriever = EvidenceRetriever()`。
- 5. 赋值：`chunker = Chunker()`。
- 6. 赋值：`documents = [FetchedDocument(paperId=item.paperId, title=item.title, url=item.url or f'https://example.org/{item.paperId}', doi=item.doi, year=item.y...`。
- 7. 赋值：`chunks = chunker.chunk_documents(documents)`。
- 8. 注解赋值：`results: list[RetrievalCaseResult] = []`。
- 9. 循环：遍历 `cases`，当前变量为 `case`。
- 10. 赋值：`summary = _build_summary(results)`。
- 11. 赋值：`report = {'generatedAt': datetime.now(timezone.utc).isoformat(), 'datasetVersion': dataset.version, 'datasetDescription': dataset.description, 'de...`。
- 12. 赋值：`output_file = Path(output_path)`。
- 13. 执行表达式：`output_file.parent.mkdir(parents=True, exist_ok=True)`。
- 14. 执行表达式：`output_file.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')`。
- 15. 返回结果：`return report`。

**关键局部变量**
- `case`、`cases`、`chunker`、`chunks`、`dataset`、`documents`、`evidence`、`output_file`、`ranked_papers`、`report`、`results`、`retriever`、`summary`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`Chunker`, `EvidenceRetriever`, `FetchedDocument`, `Path`, `_apply_deterministic_overrides`, `_build_summary`, `append`, `chunk_documents`, `dumps`, `evaluate_retrieval_case`, `isoformat`, `len`, `load_retrieval_dataset`, `mkdir`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def run_retrieval_eval_suite(
    *,
    dataset_path: str | Path,
    output_path: str | Path,
    deterministic: bool = True,
    max_cases: int | None = None,
) -> dict[str, Any]:
    if deterministic:
        _apply_deterministic_overrides()

    dataset = load_retrieval_dataset(dataset_path)
    cases = dataset.cases[:max_cases] if max_cases else dataset.cases
    retriever = EvidenceRetriever()
    chunker = Chunker()
    documents = [
        FetchedDocument(
            paperId=item.paperId,
            title=item.title,
            url=item.url or f"https://example.org/{item.paperId}",
            doi=item.doi,
            year=item.year,
            source=item.source,
            content=item.content,
            contentSource="benchmark",
            contentLength=len(item.content),
        )
        for item in dataset.documents
    ]
    chunks = chunker.chunk_documents(documents)
    results: list[RetrievalCaseResult] = []

    for case in cases:
        evidence = retriever.retrieve(
            query=case.query,
            queries=case.queries,
            chunks=chunks,
        )
        ranked_papers = [item.paperId for item in evidence]
        results.append(
            evaluate_retrieval_case(
                case=case,
                ranked_papers=ranked_papers,
                evidence_count=len(evidence),
            )
        )

    summary = _build_summary(results)
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "datasetVersion": dataset.version,
        "datasetDescription": dataset.description,
        "deterministic": deterministic,
        "documentsCount": len(dataset.documents),
        "chunksCount": len(chunks),
        "summary": summary,
        "results": [item.to_dict() for item in results],
    }

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `RetrievalEvalDocument`

- 定义位置：`app/eval/retrieval_eval_suite.py:20`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `RetrievalEvalCase`

- 定义位置：`app/eval/retrieval_eval_suite.py:30`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `RetrievalEvalDataset`

- 定义位置：`app/eval/retrieval_eval_suite.py:41`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `CaseMetrics`

- 定义位置：`app/eval/retrieval_eval_suite.py:49`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `RetrievalCaseResult`

- 定义位置：`app/eval/retrieval_eval_suite.py:56`
- 方法数量：`1`

#### 方法 `to_dict`

**定义位置** `app/eval/retrieval_eval_suite.py:67`

**函数签名**
```python
def to_dict(self) -> dict[str, Any]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`dict[str, Any]`。

**执行流程（按源码顺序）**
- 1. 赋值：`payload = asdict(self)`。
- 2. 条件分支：`if self.metrics is not None`，真分支 1 条语句，假分支 0 条语句。
- 3. 返回结果：`return payload`。

**关键局部变量**
- `payload`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`asdict`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        if self.metrics is not None:
            payload["metrics"] = asdict(self.metrics)
        return payload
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

### 文件 `app/eval/run_regression.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `argparse`
- `json`
- `pathlib -> Path`
- `app.eval.regression_suite -> run_regression_suite`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `main`

**定义位置** `app/eval/run_regression.py:10`

**函数签名**
```python
def main() -> int
```

**作用说明**
主入口函数：触发完整流程执行。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 赋值：`parser = argparse.ArgumentParser(description='Run deterministic regression evaluation suite.')`。
- 2. 执行表达式：`parser.add_argument('--dataset', default='data/eval/regression_cases.json', help='Path to regression dataset JSON.')`。
- 3. 执行表达式：`parser.add_argument('--output', default='data/eval/reports/regression_latest.json', help='Path to output report JSON.')`。
- 4. 执行表达式：`parser.add_argument('--max-cases', type=int, default=None, help='Optional max number of cases to run.')`。
- 5. 执行表达式：`parser.add_argument('--non-deterministic', action='store_true', help='Use current environment settings instead of deterministic overrides.')`。
- 6. 赋值：`args = parser.parse_args()`。
- 7. 赋值：`report = run_regression_suite(dataset_path=Path(args.dataset), output_path=Path(args.output), deterministic=not args.non_deterministic, max_cases=...`。
- 8. 赋值：`summary = report['summary']`。
- 9. 执行表达式：`print(json.dumps(summary, ensure_ascii=False, indent=2))`。
- 10. 返回结果：`return 0 if summary.get('failedCases', 0) == 0 else 2`。

**关键局部变量**
- `args`、`parser`、`report`、`summary`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ArgumentParser`, `Path`, `add_argument`, `dumps`, `get`, `parse_args`, `print`, `run_regression_suite`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic regression evaluation suite.")
    parser.add_argument(
        "--dataset",
        default="data/eval/regression_cases.json",
        help="Path to regression dataset JSON.",
    )
    parser.add_argument(
        "--output",
        default="data/eval/reports/regression_latest.json",
        help="Path to output report JSON.",
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        default=None,
        help="Optional max number of cases to run.",
    )
    parser.add_argument(
        "--non-deterministic",
        action="store_true",
        help="Use current environment settings instead of deterministic overrides.",
    )
    args = parser.parse_args()

    report = run_regression_suite(
        dataset_path=Path(args.dataset),
        output_path=Path(args.output),
        deterministic=not args.non_deterministic,
        max_cases=args.max_cases,
    )
    summary = report["summary"]
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary.get("failedCases", 0) == 0 else 2
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 条件分支：`if __name__ == '__main__'`，真分支 1 条语句，假分支 0 条语句。

**模块级源码片段**
```python
from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.eval.regression_suite import run_regression_suite


def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic regression evaluation suite.")
    parser.add_argument(
        "--dataset",
        default="data/eval/regression_cases.json",
        help="Path to regression dataset JSON.",
    )
    parser.add_argument(
        "--output",
        default="data/eval/reports/regression_latest.json",
        help="Path to output report JSON.",
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        default=None,
        help="Optional max number of cases to run.",
    )
    parser.add_argument(
        "--non-deterministic",
        action="store_true",
        help="Use current environment settings instead of deterministic overrides.",
    )
    args = parser.parse_args()

    report = run_regression_suite(
        dataset_path=Path(args.dataset),
        output_path=Path(args.output),
        deterministic=not args.non_deterministic,
        max_cases=args.max_cases,
    )
    summary = report["summary"]
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary.get("failedCases", 0) == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/eval/run_retrieval_eval.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `argparse`
- `json`
- `pathlib -> Path`
- `app.eval.retrieval_eval_suite -> run_retrieval_eval_suite`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `main`

**定义位置** `app/eval/run_retrieval_eval.py:10`

**函数签名**
```python
def main() -> int
```

**作用说明**
主入口函数：触发完整流程执行。

**参数详解**
无参数。

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 赋值：`parser = argparse.ArgumentParser(description='Run deterministic RAG retrieval benchmark.')`。
- 2. 执行表达式：`parser.add_argument('--dataset', default='data/eval/retrieval_cases.json', help='Path to retrieval benchmark dataset JSON.')`。
- 3. 执行表达式：`parser.add_argument('--output', default='data/eval/reports/retrieval_latest.json', help='Path to output report JSON.')`。
- 4. 执行表达式：`parser.add_argument('--max-cases', type=int, default=None, help='Optional max number of benchmark cases to run.')`。
- 5. 执行表达式：`parser.add_argument('--non-deterministic', action='store_true', help='Use current environment settings instead of deterministic overrides.')`。
- 6. 赋值：`args = parser.parse_args()`。
- 7. 赋值：`report = run_retrieval_eval_suite(dataset_path=Path(args.dataset), output_path=Path(args.output), deterministic=not args.non_deterministic, max_ca...`。
- 8. 赋值：`summary = report['summary']`。
- 9. 执行表达式：`print(json.dumps(summary, ensure_ascii=False, indent=2))`。
- 10. 返回结果：`return 0 if summary.get('failedCases', 0) == 0 else 2`。

**关键局部变量**
- `args`、`parser`、`report`、`summary`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ArgumentParser`, `Path`, `add_argument`, `dumps`, `get`, `parse_args`, `print`, `run_retrieval_eval_suite`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic RAG retrieval benchmark.")
    parser.add_argument(
        "--dataset",
        default="data/eval/retrieval_cases.json",
        help="Path to retrieval benchmark dataset JSON.",
    )
    parser.add_argument(
        "--output",
        default="data/eval/reports/retrieval_latest.json",
        help="Path to output report JSON.",
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        default=None,
        help="Optional max number of benchmark cases to run.",
    )
    parser.add_argument(
        "--non-deterministic",
        action="store_true",
        help="Use current environment settings instead of deterministic overrides.",
    )
    args = parser.parse_args()

    report = run_retrieval_eval_suite(
        dataset_path=Path(args.dataset),
        output_path=Path(args.output),
        deterministic=not args.non_deterministic,
        max_cases=args.max_cases,
    )
    summary = report["summary"]
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary.get("failedCases", 0) == 0 else 2
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 条件分支：`if __name__ == '__main__'`，真分支 1 条语句，假分支 0 条语句。

**模块级源码片段**
```python
from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.eval.retrieval_eval_suite import run_retrieval_eval_suite


def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic RAG retrieval benchmark.")
    parser.add_argument(
        "--dataset",
        default="data/eval/retrieval_cases.json",
        help="Path to retrieval benchmark dataset JSON.",
    )
    parser.add_argument(
        "--output",
        default="data/eval/reports/retrieval_latest.json",
        help="Path to output report JSON.",
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        default=None,
        help="Optional max number of benchmark cases to run.",
    )
    parser.add_argument(
        "--non-deterministic",
        action="store_true",
        help="Use current environment settings instead of deterministic overrides.",
    )
    args = parser.parse_args()

    report = run_retrieval_eval_suite(
        dataset_path=Path(args.dataset),
        output_path=Path(args.output),
        deterministic=not args.non_deterministic,
        max_cases=args.max_cases,
    )
    summary = report["summary"]
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary.get("failedCases", 0) == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

## 本章实操建议
运行评测脚本并对照函数逻辑理解指标变化：

```powershell
.\.venv311\Scripts\python.exe -m app.eval.run_regression
.\.venv311\Scripts\python.exe -m app.eval.run_retrieval_eval
```
