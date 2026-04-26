# 第7章：Service 层（函数级源码说明书）

## 本章目标
理解质量门禁、校验和重排等核心策略函数。

## 本章覆盖文件
- `app/services/__init__.py`
- `app/services/dedup.py`
- `app/services/evidence_reranker.py`
- `app/services/grounding_guard.py`
- `app/services/quality_gate.py`
- `app/services/reference_validator.py`
- `app/services/retrieval_reranker.py`

## 逐文件源码讲解

### 文件 `app/services/__init__.py`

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
- 1. 执行表达式：`'Service-level helpers.'`。

**模块级源码片段**
```python
"""Service-level helpers."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/services/dedup.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `re`
- `app.schemas.generate -> ReferenceCandidate`

**结构概览**
- 顶层函数数量：`3`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_normalize_text`

**定义位置** `app/services/dedup.py:6`

**函数签名**
```python
def _normalize_text(value: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `value` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`lowered = value.lower().strip()`。
- 2. 返回结果：`return re.sub('[^a-z0-9\\u4e00-\\u9fff]+', '', lowered)`。

**关键局部变量**
- `lowered`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`lower`, `strip`, `sub`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _normalize_text(value: str) -> str:
    lowered = value.lower().strip()
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", lowered)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_build_key`

**定义位置** `app/services/dedup.py:11`

**函数签名**
```python
def _build_key(candidate: ReferenceCandidate) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `candidate` | `ReferenceCandidate` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if candidate.doi`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if candidate.url`，真分支 1 条语句，假分支 0 条语句。
- 3. 返回结果：`return f'title:{_normalize_text(candidate.title)}'`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_normalize_text`, `lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_key(candidate: ReferenceCandidate) -> str:
    if candidate.doi:
        return f"doi:{candidate.doi.lower().strip()}"
    if candidate.url:
        return f"url:{candidate.url.lower().strip()}"
    return f"title:{_normalize_text(candidate.title)}"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `rank_and_dedup`

**定义位置** `app/services/dedup.py:19`

**函数签名**
```python
def rank_and_dedup(candidates: list[ReferenceCandidate], limit: int) -> list[ReferenceCandidate]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `candidates` | `list[ReferenceCandidate]` | `-` | 候选文献集合，通常来自检索结果。 |
| `limit` | `int` | `-` | 数量上限参数。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`best_by_key: dict[str, ReferenceCandidate] = {}`。
- 2. 循环：遍历 `candidates`，当前变量为 `candidate`。
- 3. 赋值：`ranked = sorted(best_by_key.values(), key=lambda item: (item.score, item.year or 0, item.title.lower()), reverse=True)`。
- 4. 返回结果：`return ranked[:limit]`。

**关键局部变量**
- `best_by_key`、`candidate`、`existing`、`key`、`ranked`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`_build_key`, `get`, `lower`, `sorted`, `values`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def rank_and_dedup(candidates: list[ReferenceCandidate], limit: int) -> list[ReferenceCandidate]:
    best_by_key: dict[str, ReferenceCandidate] = {}

    for candidate in candidates:
        key = _build_key(candidate)
        existing = best_by_key.get(key)
        if existing is None:
            best_by_key[key] = candidate
            continue
        if (candidate.score, candidate.year or 0) > (existing.score, existing.year or 0):
            best_by_key[key] = candidate

    ranked = sorted(
        best_by_key.values(),
        key=lambda item: (item.score, item.year or 0, item.title.lower()),
        reverse=True,
    )
    return ranked[:limit]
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

### 文件 `app/services/evidence_reranker.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `re`
- `datetime -> datetime, timezone`
- `app.core.config -> get_settings`
- `app.schemas.generate -> EvidenceItem`
- `app.tools.search_utils -> expand_query`

**结构概览**
- 顶层函数数量：`4`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_tokenize`

**定义位置** `app/services/evidence_reranker.py:11`

**函数签名**
```python
def _tokenize(text: str) -> set[str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`set[str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`tokens = re.findall('[a-zA-Z][a-zA-Z0-9\\-]{2,}|[\\u4e00-\\u9fff]{2,}', text.lower())`。
- 2. 返回结果：`return set(tokens)`。

**关键局部变量**
- `tokens`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`findall`, `lower`, `set`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9\-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())
    return set(tokens)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_source_reliability_score`

**定义位置** `app/services/evidence_reranker.py:16`

**函数签名**
```python
def _source_reliability_score(source: str) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `source` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized = source.strip().lower()`。
- 2. 条件分支：`if not normalized`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if normalized in {'arxiv', 'pubmed', 'crossref', 'openalex'}`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if normalized in {'semantic_scholar'}`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if normalized == 'mock'`，真分支 1 条语句，假分支 0 条语句。
- 6. 返回结果：`return 0.6`。

**关键局部变量**
- `normalized`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=0`、`while=0`、`try=0`、`return=5`。
- 主要调用：`lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _source_reliability_score(source: str) -> float:
    normalized = source.strip().lower()
    if not normalized:
        return 0.5
    if normalized in {"arxiv", "pubmed", "crossref", "openalex"}:
        return 1.0
    if normalized in {"semantic_scholar"}:
        return 0.9
    if normalized == "mock":
        return 0.2
    return 0.6
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_recency_score`

**定义位置** `app/services/evidence_reranker.py:29`

**函数签名**
```python
def _recency_score(year: int | None) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `year` | `int | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if year is None`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`current_year = datetime.now(timezone.utc).year`。
- 3. 赋值：`age = current_year - year`。
- 4. 条件分支：`if age <= 1`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if age <= 3`，真分支 1 条语句，假分支 0 条语句。
- 6. 条件分支：`if age <= 5`，真分支 1 条语句，假分支 0 条语句。
- 7. 条件分支：`if age <= 8`，真分支 1 条语句，假分支 0 条语句。
- 8. 返回结果：`return 0.1`。

**关键局部变量**
- `age`、`current_year`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=0`、`while=0`、`try=0`、`return=6`。
- 主要调用：`now`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _recency_score(year: int | None) -> float:
    if year is None:
        return 0.0
    current_year = datetime.now(timezone.utc).year
    age = current_year - year
    if age <= 1:
        return 1.0
    if age <= 3:
        return 0.75
    if age <= 5:
        return 0.5
    if age <= 8:
        return 0.25
    return 0.1
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_overlap_score`

**定义位置** `app/services/evidence_reranker.py:45`

**函数签名**
```python
def _overlap_score(query_tokens: set[str], text_tokens: set[str]) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `query_tokens` | `set[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `text_tokens` | `set[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not query_tokens or not text_tokens`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`overlap = len(query_tokens & text_tokens)`。
- 3. 返回结果：`return overlap / max(1, len(query_tokens))`。

**关键局部变量**
- `overlap`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`len`, `max`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _overlap_score(query_tokens: set[str], text_tokens: set[str]) -> float:
    if not query_tokens or not text_tokens:
        return 0.0
    overlap = len(query_tokens & text_tokens)
    return overlap / max(1, len(query_tokens))
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `EvidenceReranker`

- 定义位置：`app/services/evidence_reranker.py:52`
- docstring：Rerank evidence chunks using query/topic relevance and source reliability.
- 方法数量：`2`

#### 方法 `__init__`

**定义位置** `app/services/evidence_reranker.py:55`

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

#### 方法 `rerank`

**定义位置** `app/services/evidence_reranker.py:58`

**函数签名**
```python
def rerank(self, *, topic: str, query: str, evidence: list[EvidenceItem]) -> list[EvidenceItem]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not evidence`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if not self.settings.evidence_rerank_enabled`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`max_raw_score = max((item.score for item in evidence))`。
- 4. 赋值：`denominator = max(max_raw_score, 1e-06)`。
- 5. 赋值：`query_tokens = _tokenize(expand_query(query))`。
- 6. 赋值：`topic_tokens = _tokenize(expand_query(topic))`。
- 7. 注解赋值：`reranked: list[EvidenceItem] = []`。
- 8. 循环：遍历 `evidence`，当前变量为 `item`。
- 9. 执行表达式：`reranked.sort(key=lambda item: item.score, reverse=True)`。
- 10. 赋值：`per_paper_limit = max(1, self.settings.rag_per_paper_limit)`。
- 11. 赋值：`top_k = max(1, self.settings.rag_top_k)`。
- 12. 注解赋值：`counts: dict[str, int] = {}`。
- 13. 注解赋值：`selected: list[EvidenceItem] = []`。
- 14. 循环：遍历 `reranked`，当前变量为 `item`。
- 15. 返回结果：`return selected`。

**关键局部变量**
- `base`、`blob_tokens`、`counts`、`current`、`denominator`、`final_score`、`item`、`max_raw_score`、`per_paper_limit`、`query_overlap`、`query_tokens`、`recency`、`reranked`、`selected`、`source_score`、`top_k`、`topic_overlap`、`topic_tokens`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=2`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_overlap_score`, `_recency_score`, `_source_reliability_score`, `_tokenize`, `append`, `expand_query`, `get`, `len`, `max`, `model_copy`, `round`, `sort`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def rerank(
        self,
        *,
        topic: str,
        query: str,
        evidence: list[EvidenceItem],
    ) -> list[EvidenceItem]:
        if not evidence:
            return []
        if not self.settings.evidence_rerank_enabled:
            return evidence[: max(1, self.settings.rag_top_k)]

        max_raw_score = max(item.score for item in evidence)
        denominator = max(max_raw_score, 1e-6)

        query_tokens = _tokenize(expand_query(query))
        topic_tokens = _tokenize(expand_query(topic))

        reranked: list[EvidenceItem] = []
        for item in evidence:
            base = max(0.0, item.score) / denominator
            blob_tokens = _tokenize(f"{item.title} {item.snippet}")
            query_overlap = _overlap_score(query_tokens, blob_tokens)
            topic_overlap = _overlap_score(topic_tokens, blob_tokens)
            source_score = _source_reliability_score(item.source)
            recency = _recency_score(item.year)

            final_score = (
                0.52 * base
                + 0.22 * query_overlap
                + 0.16 * topic_overlap
                + 0.07 * source_score
                + 0.03 * recency
            )
            if query_overlap > 0 and topic_overlap > 0:
                final_score += 0.03

            reranked.append(
                item.model_copy(
                    update={
                        "score": round(final_score, 4),
                        "retrievalMethod": "hybrid-rerank",
                    }
                )
            )

        reranked.sort(key=lambda item: item.score, reverse=True)

        per_paper_limit = max(1, self.settings.rag_per_paper_limit)
        top_k = max(1, self.settings.rag_top_k)
        counts: dict[str, int] = {}
        selected: list[EvidenceItem] = []
        for item in reranked:
            current = counts.get(item.paperId, 0)
            if current >= per_paper_limit:
                continue
            counts[item.paperId] = current + 1
            selected.append(item)
            if len(selected) >= top_k:
                break
        return selected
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

### 文件 `app/services/grounding_guard.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `re`
- `dataclasses -> dataclass`
- `app.schemas.generate -> EvidenceItem`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `run_grounding_hard_gate`

**定义位置** `app/services/grounding_guard.py:27`

**函数签名**
```python
def run_grounding_hard_gate(*, report: str, claim_evidence_map: list[dict], evidence: list[EvidenceItem], min_evidence_coverage_ratio: float = 0.95, require_evidence_tag: bool = True) -> GroundingHardGateResult
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `report` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `claim_evidence_map` | `list[dict]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |
| `min_evidence_coverage_ratio` | `float` | `0.95` | 普通参数，具体语义请结合调用上下文理解。 |
| `require_evidence_tag` | `bool` | `True` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`GroundingHardGateResult`。

**执行流程（按源码顺序）**
- 1. 赋值：`evidence_ids = {item.chunkId for item in evidence}`。
- 2. 注解赋值：`used_ids: set[str] = set()`。
- 3. 注解赋值：`valid_claims: list[dict] = []`。
- 4. 赋值：`ungrounded_claims = 0`。
- 5. 赋值：`invalid_links = 0`。
- 6. 循环：遍历 `claim_evidence_map`，当前变量为 `claim`。
- 7. 赋值：`report_claim_lines = 0`。
- 8. 赋值：`report_claim_lines_without_tag = 0`。
- 9. 循环：遍历 `report.splitlines()`，当前变量为 `line`。
- 10. 赋值：`claims_total = len(claim_evidence_map)`。
- 11. 赋值：`grounded_claims = len(valid_claims)`。
- 12. 赋值：`grounded_ratio = round(grounded_claims / claims_total, 4) if claims_total > 0 else 1.0`。
- 13. 赋值：`evidence_coverage_ratio = round(len(used_ids) / len(evidence_ids), 4) if evidence_ids else 1.0`。
- 14. 注解赋值：`violations: list[str] = []`。
- 15. 条件分支：`if ungrounded_claims > 0`，真分支 1 条语句，假分支 0 条语句。
- 16. 条件分支：`if invalid_links > 0`，真分支 1 条语句，假分支 0 条语句。
- 17. 条件分支：`if report_claim_lines_without_tag > 0`，真分支 1 条语句，假分支 0 条语句。
- 18. 条件分支：`if evidence_coverage_ratio < max(0.0, min(1.0, min_evidence_coverage_ratio))`，真分支 1 条语句，假分支 0 条语句。
- 19. 赋值：`hard_pass = len(violations) == 0`。
- 20. 返回结果：`return GroundingHardGateResult(hard_pass=hard_pass, claims_total=claims_total, grounded_claims=grounded_claims, ungrounded_claims=claims_total -...`。

**关键局部变量**
- `claim`、`claims_total`、`evidence_coverage_ratio`、`evidence_id`、`evidence_ids`、`grounded_claims`、`grounded_ratio`、`hard_pass`、`ids`、`invalid_links`、`line`、`local_valid_ids`、`normalized`、`normalized_claim`、`report_claim_lines`、`report_claim_lines_without_tag`、`ungrounded_claims`、`used_ids`、`valid_claims`、`violations`

**代码结构要点（基于源码统计）**
- 控制结构：`if=11`、`for=3`、`while=0`、`try=0`、`return=1`。
- 主要调用：`GroundingHardGateResult`, `add`, `append`, `dict`, `fromkeys`, `get`, `isinstance`, `len`, `list`, `match`, `max`, `min`, `round`, `search`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def run_grounding_hard_gate(
    *,
    report: str,
    claim_evidence_map: list[dict],
    evidence: list[EvidenceItem],
    min_evidence_coverage_ratio: float = 0.95,
    require_evidence_tag: bool = True,
) -> GroundingHardGateResult:
    evidence_ids = {item.chunkId for item in evidence}
    used_ids: set[str] = set()
    valid_claims: list[dict] = []
    ungrounded_claims = 0
    invalid_links = 0

    for claim in claim_evidence_map:
        if not isinstance(claim, dict):
            ungrounded_claims += 1
            continue
        ids = claim.get("evidenceIds", [])
        if not isinstance(ids, list) or not ids:
            ungrounded_claims += 1
            continue
        local_valid_ids: list[str] = []
        for evidence_id in ids:
            if isinstance(evidence_id, str) and evidence_id.strip():
                normalized = evidence_id.strip()
                if normalized in evidence_ids:
                    local_valid_ids.append(normalized)
                    used_ids.add(normalized)
                else:
                    invalid_links += 1
        if not local_valid_ids:
            ungrounded_claims += 1
            continue
        normalized_claim = dict(claim)
        normalized_claim["evidenceIds"] = list(dict.fromkeys(local_valid_ids))
        valid_claims.append(normalized_claim)

    report_claim_lines = 0
    report_claim_lines_without_tag = 0
    for line in report.splitlines():
        if not _CLAIM_LINE_PATTERN.match(line):
            continue
        report_claim_lines += 1
        if require_evidence_tag and _EVIDENCE_TAG_PATTERN.search(line) is None:
... # 省略 18 行 ...
    if evidence_coverage_ratio < max(0.0, min(1.0, min_evidence_coverage_ratio)):
        violations.append(
            f"evidence_coverage_ratio={evidence_coverage_ratio}"
            f"<{round(min_evidence_coverage_ratio, 4)}"
        )

    hard_pass = len(violations) == 0
    return GroundingHardGateResult(
        hard_pass=hard_pass,
        claims_total=claims_total,
        grounded_claims=grounded_claims,
        ungrounded_claims=claims_total - grounded_claims,
        grounded_ratio=grounded_ratio,
        invalid_evidence_links=invalid_links,
        report_claim_lines=report_claim_lines,
        report_claim_lines_without_evidence_tag=report_claim_lines_without_tag,
        evidence_coverage_ratio=evidence_coverage_ratio,
        violations=violations,
        filtered_claim_evidence_map=valid_claims,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `GroundingHardGateResult`

- 定义位置：`app/services/grounding_guard.py:13`
- 方法数量：`0`

- 该类无显式方法。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`_CLAIM_LINE_PATTERN = re.compile('^\\s*-\\s*\\[\\d+\\]')`。
- 2. 赋值：`_EVIDENCE_TAG_PATTERN = re.compile('\\[E\\d+\\]')`。

**模块级源码片段**
```python
from __future__ import annotations

import re
from dataclasses import dataclass

from app.schemas.generate import EvidenceItem

_CLAIM_LINE_PATTERN = re.compile(r"^\s*-\s*\[\d+\]")
_EVIDENCE_TAG_PATTERN = re.compile(r"\[E\d+\]")


@dataclass
class GroundingHardGateResult:
    hard_pass: bool
    claims_total: int
    grounded_claims: int
    ungrounded_claims: int
    grounded_ratio: float
    invalid_evidence_links: int
    report_claim_lines: int
    report_claim_lines_without_evidence_tag: int
    evidence_coverage_ratio: float
    violations: list[str]
    filtered_claim_evidence_map: list[dict]


def run_grounding_hard_gate(
    *,
    report: str,
    claim_evidence_map: list[dict],
    evidence: list[EvidenceItem],
    min_evidence_coverage_ratio: float = 0.95,
    require_evidence_tag: bool = True,
) -> GroundingHardGateResult:
    evidence_ids = {item.chunkId for item in evidence}
    used_ids: set[str] = set()
    valid_claims: list[dict] = []
    ungrounded_claims = 0
    invalid_links = 0

    for claim in claim_evidence_map:
        if not isinstance(claim, dict):
            ungrounded_claims += 1
            continue
        ids = claim.get("evidenceIds", [])
... # 省略 45 行 ...
        violations.append(
            f"evidence_coverage_ratio={evidence_coverage_ratio}"
            f"<{round(min_evidence_coverage_ratio, 4)}"
        )

    hard_pass = len(violations) == 0
    return GroundingHardGateResult(
        hard_pass=hard_pass,
        claims_total=claims_total,
        grounded_claims=grounded_claims,
        ungrounded_claims=claims_total - grounded_claims,
        grounded_ratio=grounded_ratio,
        invalid_evidence_links=invalid_links,
        report_claim_lines=report_claim_lines,
        report_claim_lines_without_evidence_tag=report_claim_lines_without_tag,
        evidence_coverage_ratio=evidence_coverage_ratio,
        violations=violations,
        filtered_claim_evidence_map=valid_claims,
    )

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/services/quality_gate.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `re`
- `app.core.config -> get_settings`
- `app.schemas.generate -> EvidenceItem, ReferenceCandidate, ReferenceSummary`
- `app.tools.search_utils -> matches_domain_constraint, matches_topic_anchors`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_title_key`

**定义位置** `app/services/quality_gate.py:8`

**函数签名**
```python
def _title_key(text: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return re.sub('[^a-z0-9\\u4e00-\\u9fff]+', '', text.lower().strip())`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`lower`, `strip`, `sub`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _title_key(text: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", text.lower().strip())
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_dedup_evidence`

**定义位置** `app/services/quality_gate.py:12`

**函数签名**
```python
def _dedup_evidence(items: list[EvidenceItem]) -> list[EvidenceItem]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `items` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`seen: set[str] = set()`。
- 2. 注解赋值：`output: list[EvidenceItem] = []`。
- 3. 循环：遍历 `items`，当前变量为 `item`。
- 4. 返回结果：`return output`。

**关键局部变量**
- `item`、`output`、`seen`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`add`, `append`, `set`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _dedup_evidence(items: list[EvidenceItem]) -> list[EvidenceItem]:
    seen: set[str] = set()
    output: list[EvidenceItem] = []
    for item in items:
        if item.chunkId in seen:
            continue
        seen.add(item.chunkId)
        output.append(item)
    return output
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `QualityGate`

- 定义位置：`app/services/quality_gate.py:23`
- docstring：Apply post-retrieval quality constraints before report writing.
- 方法数量：`2`

#### 方法 `__init__`

**定义位置** `app/services/quality_gate.py:26`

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

#### 方法 `apply`

**定义位置** `app/services/quality_gate.py:29`

**函数签名**
```python
def apply(self, *, topic: str, ranked: list[ReferenceCandidate], summaries: list[ReferenceSummary], evidence: list[EvidenceItem]) -> dict[str, object]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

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
- 1. 条件分支：`if not self.settings.quality_gate_enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`ranked_before = len(ranked)`。
- 3. 赋值：`summaries_before = len(summaries)`。
- 4. 赋值：`evidence_before = len(evidence)`。
- 5. 赋值：`evidence_sorted = sorted(evidence, key=lambda item: item.score, reverse=True)`。
- 6. 赋值：`evidence_after_score = [item for item in evidence_sorted if item.score >= max(0.0, self.settings.quality_min_evidence_score)]`。
- 7. 赋值：`fallback_used = False`。
- 8. 条件分支：`if not evidence_after_score and evidence_sorted`，真分支 3 条语句，假分支 0 条语句。
- 9. 赋值：`evidence_after_topic = [item for item in evidence_after_score if matches_topic_anchors(topic, item.title, item.snippet) and matches_domain_constraint(topic, ite...`。
- 10. 条件分支：`if evidence_after_topic`，真分支 1 条语句，假分支 2 条语句。
- 11. 赋值：`evidence_kept = _dedup_evidence(evidence_kept)`。
- 12. 赋值：`evidence_limit = max(1, self.settings.rag_top_k)`。
- 13. 赋值：`evidence_kept = evidence_kept[:evidence_limit]`。
- 14. 赋值：`paper_title_keys = {_title_key(item.title) for item in evidence_kept}`。
- 15. 赋值：`ranked_kept = [item for item in ranked if _title_key(item.title) in paper_title_keys]`。
- 16. 赋值：`min_refs = max(1, min(self.settings.quality_min_references_keep, len(ranked)))`。
- 17. 条件分支：`if len(ranked_kept) < min_refs`，真分支 4 条语句，假分支 0 条语句。
- 18. 条件分支：`if not ranked_kept and ranked`，真分支 2 条语句，假分支 0 条语句。
- 19. 赋值：`ranked_keys = {_title_key(item.title) for item in ranked_kept}`。
- 20. 赋值：`summaries_kept = [item for item in summaries if _title_key(item.title) in ranked_keys]`。
- 21. 条件分支：`if not summaries_kept and summaries`，真分支 2 条语句，假分支 0 条语句。
- 22. 赋值：`summary_keys = {_title_key(item.title) for item in summaries_kept}`。
- 23. 赋值：`evidence_final = [item for item in evidence_kept if _title_key(item.title) in summary_keys]`。
- 24. 条件分支：`if not evidence_final and evidence_kept`，真分支 3 条语句，假分支 0 条语句。
- 25. 赋值：`evidence_final = evidence_final[:evidence_limit]`。
- 26. 返回结果：`return {'ranked': ranked_kept, 'summaries': summaries_kept, 'evidence': evidence_final, 'stats': {'enabled': True, 'fallbackUsed': fallback_used...`。

**关键局部变量**
- `evidence_after_score`、`evidence_after_topic`、`evidence_before`、`evidence_final`、`evidence_kept`、`evidence_limit`、`evidence_sorted`、`existing_keys`、`fallback_used`、`fillers`、`item`、`keep`、`key`、`min_refs`、`paper_title_keys`、`ranked_before`、`ranked_kept`、`ranked_keys`、`summaries_before`、`summaries_kept`、`summary_keys`

**代码结构要点（基于源码统计）**
- 控制结构：`if=11`、`for=2`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_dedup_evidence`, `_title_key`, `add`, `append`, `len`, `matches_domain_constraint`, `matches_topic_anchors`, `max`, `min`, `sorted`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def apply(
        self,
        *,
        topic: str,
        ranked: list[ReferenceCandidate],
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem],
    ) -> dict[str, object]:
        if not self.settings.quality_gate_enabled:
            return {
                "ranked": ranked,
                "summaries": summaries,
                "evidence": evidence,
                "stats": {
                    "enabled": False,
                    "rankedBefore": len(ranked),
                    "rankedAfter": len(ranked),
                    "summariesBefore": len(summaries),
                    "summariesAfter": len(summaries),
                    "evidenceBefore": len(evidence),
                    "evidenceAfter": len(evidence),
                },
            }

        ranked_before = len(ranked)
        summaries_before = len(summaries)
        evidence_before = len(evidence)

        evidence_sorted = sorted(evidence, key=lambda item: item.score, reverse=True)
        evidence_after_score = [
            item
            for item in evidence_sorted
            if item.score >= max(0.0, self.settings.quality_min_evidence_score)
        ]
        fallback_used = False
        if not evidence_after_score and evidence_sorted:
            keep = max(1, self.settings.quality_min_evidence_keep)
            evidence_after_score = evidence_sorted[:keep]
            fallback_used = True

        evidence_after_topic = [
            item
            for item in evidence_after_score
            if matches_topic_anchors(topic, item.title, item.snippet)
            and matches_domain_constraint(topic, item.title, item.snippet)
... # 省略 53 行 ...
            evidence_final = evidence_kept[:keep]
            fallback_used = True
        evidence_final = evidence_final[:evidence_limit]

        return {
            "ranked": ranked_kept,
            "summaries": summaries_kept,
            "evidence": evidence_final,
            "stats": {
                "enabled": True,
                "fallbackUsed": fallback_used,
                "rankedBefore": ranked_before,
                "rankedAfter": len(ranked_kept),
                "summariesBefore": summaries_before,
                "summariesAfter": len(summaries_kept),
                "evidenceBefore": evidence_before,
                "evidenceAfter": len(evidence_final),
                "evidenceAfterScore": len(evidence_after_score),
            },
        }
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

### 文件 `app/services/reference_validator.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `re`
- `urllib.parse -> urlparse`
- `app.schemas.generate -> InvalidReference, ReferenceItem, ReferenceValidation`

**结构概览**
- 顶层函数数量：`3`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_is_valid_url`

**定义位置** `app/services/reference_validator.py:9`

**函数签名**
```python
def _is_valid_url(url: str) -> bool
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=1，finally=no）。
- 2. 返回结果：`return parsed.scheme in {'http', 'https'} and bool(parsed.netloc)`。

**关键局部变量**
- `parsed`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=1`、`return=2`。
- 主要调用：`bool`, `strip`, `urlparse`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_is_valid_doi`

**定义位置** `app/services/reference_validator.py:17`

**函数签名**
```python
def _is_valid_doi(doi: str | None) -> bool
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `doi` | `str | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not doi`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return DOI_PATTERN.match(doi.strip()) is not None`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`match`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _is_valid_doi(doi: str | None) -> bool:
    if not doi:
        return False
    return DOI_PATTERN.match(doi.strip()) is not None
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `validate_references`

**定义位置** `app/services/reference_validator.py:23`

**函数签名**
```python
def validate_references(references: list[ReferenceItem]) -> ReferenceValidation
```

**作用说明**
校验函数：用于规则检查与错误拦截。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `references` | `list[ReferenceItem]` | `-` | 引用列表。 |

**返回值说明**
- 函数声明返回类型：`ReferenceValidation`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`invalid_refs: list[InvalidReference] = []`。
- 2. 赋值：`valid_doi_count = 0`。
- 3. 赋值：`valid_url_count = 0`。
- 4. 循环：遍历 `enumerate(references, start=1)`，当前变量为 `(idx, reference)`。
- 5. 返回结果：`return ReferenceValidation(totalReferences=len(references), validDoiCount=valid_doi_count, validUrlCount=valid_url_count, invalidReferenceCount=...`。

**关键局部变量**
- `has_valid_doi`、`has_valid_url`、`idx`、`invalid_refs`、`reference`、`valid_doi_count`、`valid_url_count`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`InvalidReference`, `ReferenceValidation`, `_is_valid_doi`, `_is_valid_url`, `append`, `enumerate`, `len`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def validate_references(references: list[ReferenceItem]) -> ReferenceValidation:
    invalid_refs: list[InvalidReference] = []
    valid_doi_count = 0
    valid_url_count = 0

    for idx, reference in enumerate(references, start=1):
        has_valid_doi = _is_valid_doi(reference.doi)
        has_valid_url = _is_valid_url(reference.url)

        if has_valid_doi:
            valid_doi_count += 1
        if has_valid_url:
            valid_url_count += 1

        if not has_valid_doi and not has_valid_url:
            invalid_refs.append(
                InvalidReference(
                    index=idx,
                    title=reference.title,
                    reason="Neither DOI nor URL is valid.",
                )
            )

    return ReferenceValidation(
        totalReferences=len(references),
        validDoiCount=valid_doi_count,
        validUrlCount=valid_url_count,
        invalidReferenceCount=len(invalid_refs),
        invalidReferences=invalid_refs,
    )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`DOI_PATTERN = re.compile('^10\\.\\d{4,9}/[-._;()/:A-Z0-9]+$', re.IGNORECASE)`。

**模块级源码片段**
```python
import re
from urllib.parse import urlparse

from app.schemas.generate import InvalidReference, ReferenceItem, ReferenceValidation

DOI_PATTERN = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Z0-9]+$", re.IGNORECASE)


def _is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _is_valid_doi(doi: str | None) -> bool:
    if not doi:
        return False
    return DOI_PATTERN.match(doi.strip()) is not None


def validate_references(references: list[ReferenceItem]) -> ReferenceValidation:
    invalid_refs: list[InvalidReference] = []
    valid_doi_count = 0
    valid_url_count = 0

    for idx, reference in enumerate(references, start=1):
        has_valid_doi = _is_valid_doi(reference.doi)
        has_valid_url = _is_valid_url(reference.url)

        if has_valid_doi:
            valid_doi_count += 1
        if has_valid_url:
            valid_url_count += 1

        if not has_valid_doi and not has_valid_url:
            invalid_refs.append(
                InvalidReference(
                    index=idx,
                    title=reference.title,
                    reason="Neither DOI nor URL is valid.",
                )
            )

    return ReferenceValidation(
        totalReferences=len(references),
        validDoiCount=valid_doi_count,
        validUrlCount=valid_url_count,
        invalidReferenceCount=len(invalid_refs),
        invalidReferences=invalid_refs,
    )

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/services/retrieval_reranker.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `datetime -> datetime, timezone`
- `app.schemas.generate -> ReferenceCandidate`
- `app.tools.search_utils -> matches_domain_constraint, matches_topic_anchors`

**结构概览**
- 顶层函数数量：`3`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `_source_reliability_score`

**定义位置** `app/services/retrieval_reranker.py:9`

**函数签名**
```python
def _source_reliability_score(source: str) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `source` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized = source.strip().lower()`。
- 2. 条件分支：`if not normalized`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if normalized in {'arxiv', 'pubmed', 'crossref', 'openalex'}`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if normalized in {'semantic_scholar'}`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if normalized == 'mock'`，真分支 1 条语句，假分支 0 条语句。
- 6. 返回结果：`return 0.6`。

**关键局部变量**
- `normalized`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=0`、`while=0`、`try=0`、`return=5`。
- 主要调用：`lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _source_reliability_score(source: str) -> float:
    normalized = source.strip().lower()
    if not normalized:
        return 0.5
    if normalized in {"arxiv", "pubmed", "crossref", "openalex"}:
        return 1.0
    if normalized in {"semantic_scholar"}:
        return 0.9
    if normalized == "mock":
        return 0.2
    return 0.6
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_recency_score`

**定义位置** `app/services/retrieval_reranker.py:22`

**函数签名**
```python
def _recency_score(year: int | None) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `year` | `int | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if year is None`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`current_year = datetime.now(timezone.utc).year`。
- 3. 赋值：`age = current_year - year`。
- 4. 条件分支：`if age <= 1`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if age <= 3`，真分支 1 条语句，假分支 0 条语句。
- 6. 条件分支：`if age <= 5`，真分支 1 条语句，假分支 0 条语句。
- 7. 条件分支：`if age <= 8`，真分支 1 条语句，假分支 0 条语句。
- 8. 返回结果：`return 0.1`。

**关键局部变量**
- `age`、`current_year`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=0`、`while=0`、`try=0`、`return=6`。
- 主要调用：`now`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _recency_score(year: int | None) -> float:
    if year is None:
        return 0.0
    current_year = datetime.now(timezone.utc).year
    age = current_year - year
    if age <= 1:
        return 1.0
    if age <= 3:
        return 0.75
    if age <= 5:
        return 0.5
    if age <= 8:
        return 0.25
    return 0.1
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `rerank_candidates`

**定义位置** `app/services/retrieval_reranker.py:38`

**函数签名**
```python
def rerank_candidates(*, topic: str, candidates: list[ReferenceCandidate], limit: int) -> list[ReferenceCandidate]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `candidates` | `list[ReferenceCandidate]` | `-` | 候选文献集合，通常来自检索结果。 |
| `limit` | `int` | `-` | 数量上限参数。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not candidates`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`max_raw_score = max((item.score for item in candidates))`。
- 3. 赋值：`normalized_denominator = max(max_raw_score, 1e-06)`。
- 4. 注解赋值：`reranked: list[ReferenceCandidate] = []`。
- 5. 循环：遍历 `candidates`，当前变量为 `item`。
- 6. 执行表达式：`reranked.sort(key=lambda entry: (entry.score, entry.year or 0, entry.title.lower()), reverse=True)`。
- 7. 返回结果：`return reranked[:max(1, limit)]`。

**关键局部变量**
- `base_score`、`domain`、`final_score`、`item`、`max_raw_score`、`normalized_denominator`、`recency`、`reranked`、`source`、`topical`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_recency_score`, `_source_reliability_score`, `append`, `lower`, `matches_domain_constraint`, `matches_topic_anchors`, `max`, `model_copy`, `round`, `sort`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def rerank_candidates(
    *,
    topic: str,
    candidates: list[ReferenceCandidate],
    limit: int,
) -> list[ReferenceCandidate]:
    if not candidates:
        return []

    max_raw_score = max(item.score for item in candidates)
    normalized_denominator = max(max_raw_score, 1e-6)

    reranked: list[ReferenceCandidate] = []
    for item in candidates:
        base_score = max(0.0, item.score) / normalized_denominator
        topical = 1.0 if matches_topic_anchors(topic, item.title, item.abstract) else 0.0
        domain = 1.0 if matches_domain_constraint(topic, item.title, item.abstract) else 0.0
        source = _source_reliability_score(item.source)
        recency = _recency_score(item.year)

        final_score = (
            0.58 * base_score
            + 0.20 * topical
            + 0.12 * domain
            + 0.07 * source
            + 0.03 * recency
        )

        if topical > 0 and domain > 0:
            final_score += 0.03

        reranked.append(item.model_copy(update={"score": round(final_score, 4)}))

    reranked.sort(
        key=lambda entry: (entry.score, entry.year or 0, entry.title.lower()),
        reverse=True,
    )
    return reranked[: max(1, limit)]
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
建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。
