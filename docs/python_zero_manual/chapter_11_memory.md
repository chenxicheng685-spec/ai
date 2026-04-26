# 第11章：Memory 层（函数级源码说明书）

## 本章目标
理解记忆写入、召回、打分与统计。

## 本章覆盖文件
- `app/memory/__init__.py`
- `app/memory/manager.py`
- `app/memory/store.py`

## 逐文件源码讲解

### 文件 `app/memory/__init__.py`

**文件用途**
包初始化文件，主要用于声明模块与导出符号。

**关键依赖导入（节选）**
- `app.memory.manager -> MemoryManager`
- `app.memory.store -> MemoryRecord, MemoryStore`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`0`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`__all__ = ['MemoryManager', 'MemoryRecord', 'MemoryStore']`。

**模块级源码片段**
```python
from app.memory.manager import MemoryManager
from app.memory.store import MemoryRecord, MemoryStore

__all__ = ["MemoryManager", "MemoryRecord", "MemoryStore"]
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/memory/manager.py`

**文件用途**
记忆策略层，负责 recall 与 write 逻辑。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `hashlib`
- `re`
- `datetime -> datetime, timezone`
- `app.memory.store -> MemoryRecord, MemoryStore`
- `app.schemas.generate -> MemoryRecallItem`

**结构概览**
- 顶层函数数量：`3`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_tokenize`

**定义位置** `app/memory/manager.py:11`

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

#### 函数 `_safe_ratio`

**定义位置** `app/memory/manager.py:16`

**函数签名**
```python
def _safe_ratio(numerator: int, denominator: int) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `numerator` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `denominator` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if denominator <= 0`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return numerator / denominator`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _safe_ratio(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    return numerator / denominator
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_recency_score`

**定义位置** `app/memory/manager.py:22`

**函数签名**
```python
def _recency_score(created_at_iso: str) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `created_at_iso` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=1，finally=no）。
- 2. 赋值：`age_days = max(0.0, (datetime.now(timezone.utc) - created_at.astimezone(timezone.utc)).total_seconds() / 86400.0)`。
- 3. 条件分支：`if age_days <= 3`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if age_days <= 14`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if age_days <= 30`，真分支 1 条语句，假分支 0 条语句。
- 6. 条件分支：`if age_days <= 90`，真分支 1 条语句，假分支 0 条语句。
- 7. 返回结果：`return 0.2`。

**关键局部变量**
- `age_days`、`created_at`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=0`、`while=0`、`try=1`、`return=6`。
- 主要调用：`astimezone`, `fromisoformat`, `max`, `now`, `replace`, `total_seconds`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _recency_score(created_at_iso: str) -> float:
    try:
        created_at = datetime.fromisoformat(created_at_iso.replace("Z", "+00:00"))
    except Exception:
        return 0.0
    age_days = max(
        0.0,
        (datetime.now(timezone.utc) - created_at.astimezone(timezone.utc)).total_seconds()
        / 86400.0,
    )
    if age_days <= 3:
        return 1.0
    if age_days <= 14:
        return 0.8
    if age_days <= 30:
        return 0.6
    if age_days <= 90:
        return 0.4
    return 0.2
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `MemoryManager`

- 定义位置：`app/memory/manager.py:43`
- docstring：Recall and write episodic memory snapshots.
- 方法数量：`4`

#### 方法 `__init__`

**定义位置** `app/memory/manager.py:46`

**函数签名**
```python
def __init__(self, storage_path: str) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `storage_path` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`self.store = MemoryStore(storage_path)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`MemoryStore`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self, storage_path: str) -> None:
        self.store = MemoryStore(storage_path)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `recall`

**定义位置** `app/memory/manager.py:49`

**函数签名**
```python
def recall(self, *, topic: str, language: str, namespace: str, limit: int, min_score: float, query_hint_limit: int) -> tuple[list[MemoryRecallItem], list[str]]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `namespace` | `str` | `-` | 命名空间，用于区分不同记忆域。 |
| `limit` | `int` | `-` | 数量上限参数。 |
| `min_score` | `float` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `query_hint_limit` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`tuple[list[MemoryRecallItem], list[str]]`。

**执行流程（按源码顺序）**
- 1. 赋值：`topic_tokens = _tokenize(topic)`。
- 2. 条件分支：`if not topic_tokens`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`candidates = self.store.load_records(limit=max(100, limit * 10), namespace=namespace)`。
- 4. 注解赋值：`scored: list[tuple[MemoryRecord, float]] = []`。
- 5. 循环：遍历 `candidates`，当前变量为 `record`。
- 6. 执行表达式：`scored.sort(key=lambda item: item[1], reverse=True)`。
- 7. 赋值：`selected = scored[:max(1, limit)]`。
- 8. 赋值：`recall_items = [MemoryRecallItem(memoryId=record.memoryId, namespace=record.namespace, topic=record.topic, language=record.language, summary=record.summ...`。
- 9. 注解赋值：`hints: list[str] = []`。
- 10. 注解赋值：`seen: set[str] = set()`。
- 11. 循环：遍历 `recall_items`，当前变量为 `item`。
- 12. 返回结果：`return (recall_items, hints)`。

**关键局部变量**
- `candidates`、`hint`、`hints`、`item`、`language_bonus`、`normalized`、`overlap`、`overlap_ratio`、`recall_items`、`recency`、`record`、`record_tokens`、`score`、`scored`、`seen`、`selected`、`topic_tokens`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=3`、`while=0`、`try=0`、`return=3`。
- 主要调用：`MemoryRecallItem`, `_recency_score`, `_safe_ratio`, `_tokenize`, `add`, `append`, `len`, `load_records`, `lower`, `max`, `round`, `set`, `sort`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def recall(
        self,
        *,
        topic: str,
        language: str,
        namespace: str,
        limit: int,
        min_score: float,
        query_hint_limit: int,
    ) -> tuple[list[MemoryRecallItem], list[str]]:
        topic_tokens = _tokenize(topic)
        if not topic_tokens:
            return [], []

        candidates = self.store.load_records(limit=max(100, limit * 10), namespace=namespace)
        scored: list[tuple[MemoryRecord, float]] = []
        for record in candidates:
            record_tokens = _tokenize(f"{record.topic} {record.summary}")
            overlap = len(topic_tokens & record_tokens)
            overlap_ratio = _safe_ratio(overlap, len(topic_tokens))
            recency = _recency_score(record.createdAt)
            language_bonus = 1.0 if record.language == language else 0.7
            score = 0.7 * overlap_ratio + 0.2 * recency + 0.1 * language_bonus
            if score >= min_score:
                scored.append((record, round(score, 4)))
        scored.sort(key=lambda item: item[1], reverse=True)

        selected = scored[: max(1, limit)]
        recall_items = [
            MemoryRecallItem(
                memoryId=record.memoryId,
                namespace=record.namespace,
                topic=record.topic,
                language=record.language,
                summary=record.summary,
                queryHints=record.queryHints,
                score=score,
                createdAt=record.createdAt,
            )
            for record, score in selected
        ]
        hints: list[str] = []
        seen: set[str] = set()
        for item in recall_items:
            for hint in item.queryHints:
                normalized = hint.strip().lower()
                if not normalized or normalized in seen:
                    continue
                seen.add(normalized)
                hints.append(hint.strip())
                if len(hints) >= max(1, query_hint_limit):
                    return recall_items, hints
        return recall_items, hints
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `write_run_memory`

**定义位置** `app/memory/manager.py:103`

**函数签名**
```python
def write_run_memory(self, *, namespace: str, topic: str, language: str, report: str, queries: list[str], reference_titles: list[str], evidence_count: int, grounded_ratio: float) -> int
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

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
- 1. 赋值：`normalized_topic = ' '.join(topic.split()).strip()`。
- 2. 条件分支：`if not normalized_topic`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`report_summary = ' '.join(report.split())[:480]`。
- 4. 赋值：`created_at = datetime.now(timezone.utc).isoformat()`。
- 5. 赋值：`identity_seed = f"{namespace}|{normalized_topic}|{language}|{'|'.join(reference_titles[:5])}|{len(report_summary)}"`。
- 6. 赋值：`memory_id = hashlib.sha1(identity_seed.encode('utf-8', errors='ignore')).hexdigest()[:24]`。
- 7. 赋值：`record = MemoryRecord(memoryId=memory_id, namespace=namespace, topic=normalized_topic, language=language, summary=report_summary, queryHints=queri...`。
- 8. 返回结果：`return self.store.append_records([record])`。

**关键局部变量**
- `created_at`、`identity_seed`、`memory_id`、`normalized_topic`、`record`、`report_summary`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`MemoryRecord`, `append_records`, `encode`, `hexdigest`, `isoformat`, `join`, `len`, `max`, `min`, `now`, `sha1`, `split`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def write_run_memory(
        self,
        *,
        namespace: str,
        topic: str,
        language: str,
        report: str,
        queries: list[str],
        reference_titles: list[str],
        evidence_count: int,
        grounded_ratio: float,
    ) -> int:
        normalized_topic = " ".join(topic.split()).strip()
        if not normalized_topic:
            return 0

        report_summary = " ".join(report.split())[:480]
        created_at = datetime.now(timezone.utc).isoformat()
        identity_seed = (
            f"{namespace}|{normalized_topic}|{language}|"
            f"{'|'.join(reference_titles[:5])}|{len(report_summary)}"
        )
        memory_id = hashlib.sha1(identity_seed.encode("utf-8", errors="ignore")).hexdigest()[:24]

        record = MemoryRecord(
            memoryId=memory_id,
            namespace=namespace,
            topic=normalized_topic,
            language=language,
            summary=report_summary,
            queryHints=queries[:8],
            referenceTitles=reference_titles[:12],
            evidenceCount=max(0, evidence_count),
            groundedRatio=max(0.0, min(1.0, grounded_ratio)),
            createdAt=created_at,
        )
        return self.store.append_records([record])
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `stats`

**定义位置** `app/memory/manager.py:141`

**函数签名**
```python
def stats(self, namespace: str | None = None) -> dict[str, int]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `namespace` | `str | None` | `None` | 命名空间，用于区分不同记忆域。 |

**返回值说明**
- 函数声明返回类型：`dict[str, int]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return self.store.stats(namespace=namespace)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`stats`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def stats(self, namespace: str | None = None) -> dict[str, int]:
        return self.store.stats(namespace=namespace)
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

### 文件 `app/memory/store.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `json`
- `pathlib -> Path`
- `threading -> Lock`
- `pydantic -> BaseModel, Field`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`2`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `MemoryRecord`

- 定义位置：`app/memory/store.py:10`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `MemoryStore`

- 定义位置：`app/memory/store.py:23`
- docstring：JSONL-backed memory store for episodic run snapshots.
- 方法数量：`5`

#### 方法 `__init__`

**定义位置** `app/memory/store.py:26`

**函数签名**
```python
def __init__(self, storage_path: str) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `storage_path` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`self.path = Path(storage_path)`。
- 2. 赋值：`self._lock = Lock()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`Lock`, `Path`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self, storage_path: str) -> None:
        self.path = Path(storage_path)
        self._lock = Lock()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_ensure_parent_dir`

**定义位置** `app/memory/store.py:30`

**函数签名**
```python
def _ensure_parent_dir(self) -> None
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
- 1. 执行表达式：`self.path.parent.mkdir(parents=True, exist_ok=True)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`mkdir`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _ensure_parent_dir(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `append_records`

**定义位置** `app/memory/store.py:33`

**函数签名**
```python
def append_records(self, records: list[MemoryRecord]) -> int
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `records` | `list[MemoryRecord]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not records`，真分支 1 条语句，假分支 0 条语句。
- 2. 上下文管理：`with self._lock`。

**关键局部变量**
- `existing_ids`、`handle`、`record`、`written`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_ensure_parent_dir`, `add`, `dumps`, `load_records`, `model_dump`, `open`, `write`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def append_records(self, records: list[MemoryRecord]) -> int:
        if not records:
            return 0
        with self._lock:
            self._ensure_parent_dir()
            existing_ids = {record.memoryId for record in self.load_records(limit=None)}
            written = 0
            with self.path.open("a", encoding="utf-8") as handle:
                for record in records:
                    if record.memoryId in existing_ids:
                        continue
                    handle.write(json.dumps(record.model_dump(), ensure_ascii=False) + "\n")
                    existing_ids.add(record.memoryId)
                    written += 1
            return written
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `load_records`

**定义位置** `app/memory/store.py:49`

**函数签名**
```python
def load_records(self, *, limit: int | None = None, namespace: str | None = None) -> list[MemoryRecord]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `limit` | `int | None` | `None` | 数量上限参数。 |
| `namespace` | `str | None` | `None` | 命名空间，用于区分不同记忆域。 |

**返回值说明**
- 函数声明返回类型：`list[MemoryRecord]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.path.exists()`，真分支 1 条语句，假分支 0 条语句。
- 2. 注解赋值：`records: list[MemoryRecord] = []`。
- 3. 上下文管理：`with self.path.open('r', encoding='utf-8')`。
- 4. 条件分支：`if limit is None`，真分支 1 条语句，假分支 0 条语句。
- 5. 赋值：`capped = max(1, limit)`。
- 6. 条件分支：`if len(records) <= capped`，真分支 1 条语句，假分支 0 条语句。
- 7. 返回结果：`return records[-capped:]`。

**关键局部变量**
- `capped`、`handle`、`line`、`payload`、`raw`、`record`、`records`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=1`、`while=0`、`try=1`、`return=4`。
- 主要调用：`append`, `exists`, `len`, `loads`, `max`, `model_validate`, `open`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def load_records(
        self,
        *,
        limit: int | None = None,
        namespace: str | None = None,
    ) -> list[MemoryRecord]:
        if not self.path.exists():
            return []
        records: list[MemoryRecord] = []
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                raw = line.strip()
                if not raw:
                    continue
                try:
                    payload = json.loads(raw)
                    record = MemoryRecord.model_validate(payload)
                except Exception:
                    continue
                if namespace and record.namespace != namespace:
                    continue
                records.append(record)
        if limit is None:
            return records
        capped = max(1, limit)
        if len(records) <= capped:
            return records
        return records[-capped:]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `stats`

**定义位置** `app/memory/store.py:78`

**函数签名**
```python
def stats(self, namespace: str | None = None) -> dict[str, int]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `namespace` | `str | None` | `None` | 命名空间，用于区分不同记忆域。 |

**返回值说明**
- 函数声明返回类型：`dict[str, int]`。

**执行流程（按源码顺序）**
- 1. 赋值：`records = self.load_records(limit=None, namespace=namespace)`。
- 2. 返回结果：`return {'totalMemories': len(records), 'totalTopics': len({record.topic for record in records}), 'totalNamespaces': len({record.namespace for re...`。

**关键局部变量**
- `records`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`len`, `load_records`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def stats(self, namespace: str | None = None) -> dict[str, int]:
        records = self.load_records(limit=None, namespace=namespace)
        return {
            "totalMemories": len(records),
            "totalTopics": len({record.topic for record in records}),
            "totalNamespaces": len({record.namespace for record in records}),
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

## 本章实操建议
建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。
