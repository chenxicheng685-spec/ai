# 第8章：RAG 层（函数级源码说明书）

## 本章目标
理解分块、检索、向量与混排融合的代码实现。

## 本章覆盖文件
- `app/rag/__init__.py`
- `app/rag/chunker.py`
- `app/rag/embedding_client.py`
- `app/rag/hybrid_ranker.py`
- `app/rag/index_store.py`
- `app/rag/kb_store.py`
- `app/rag/retriever.py`
- `app/rag/vector_store.py`

## 逐文件源码讲解

### 文件 `app/rag/__init__.py`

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
- 1. 执行表达式：`'RAG utilities for chunking and evidence retrieval.'`。

**模块级源码片段**
```python
"""RAG utilities for chunking and evidence retrieval."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/rag/chunker.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `hashlib`
- `app.core.config -> get_settings`
- `app.schemas.generate -> DocumentChunk, FetchedDocument`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_build_chunk_id`

**定义位置** `app/rag/chunker.py:7`

**函数签名**
```python
def _build_chunk_id(paper_id: str, order: int, text: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `paper_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `order` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`seed = f'{paper_id}|{order}|{text[:80]}'.encode('utf-8', errors='ignore')`。
- 2. 返回结果：`return hashlib.sha1(seed).hexdigest()[:20]`。

**关键局部变量**
- `seed`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`encode`, `hexdigest`, `sha1`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_chunk_id(paper_id: str, order: int, text: str) -> str:
    seed = f"{paper_id}|{order}|{text[:80]}".encode("utf-8", errors="ignore")
    return hashlib.sha1(seed).hexdigest()[:20]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `Chunker`

- 定义位置：`app/rag/chunker.py:12`
- docstring：Split fetched documents into overlapping text chunks.
- 方法数量：`2`

#### 方法 `__init__`

**定义位置** `app/rag/chunker.py:15`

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

#### 方法 `chunk_documents`

**定义位置** `app/rag/chunker.py:18`

**函数签名**
```python
def chunk_documents(self, documents: list[FetchedDocument]) -> list[DocumentChunk]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `documents` | `list[FetchedDocument]` | `-` | 抓取后的文档对象列表。 |

**返回值说明**
- 函数声明返回类型：`list[DocumentChunk]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`chunks: list[DocumentChunk] = []`。
- 2. 赋值：`max_chars = max(120, self.settings.rag_chunk_max_chars)`。
- 3. 赋值：`overlap = max(0, min(self.settings.rag_chunk_overlap_chars, max_chars // 2))`。
- 4. 赋值：`stride = max(1, max_chars - overlap)`。
- 5. 循环：遍历 `documents`，当前变量为 `document`。
- 6. 返回结果：`return chunks`。

**关键局部变量**
- `chunks`、`content`、`document`、`end`、`max_chars`、`order`、`overlap`、`start`、`stride`、`text`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=1`、`while=1`、`try=0`、`return=1`。
- 主要调用：`DocumentChunk`, `_build_chunk_id`, `append`, `len`, `max`, `min`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def chunk_documents(self, documents: list[FetchedDocument]) -> list[DocumentChunk]:
        chunks: list[DocumentChunk] = []
        max_chars = max(120, self.settings.rag_chunk_max_chars)
        overlap = max(0, min(self.settings.rag_chunk_overlap_chars, max_chars // 2))
        stride = max(1, max_chars - overlap)

        for document in documents:
            content = document.content.strip()
            if not content:
                continue
            if len(content) <= max_chars:
                chunks.append(
                    DocumentChunk(
                        chunkId=_build_chunk_id(document.paperId, 0, content),
                        paperId=document.paperId,
                        title=document.title,
                        url=document.url,
                        doi=document.doi,
                        year=document.year,
                        source=document.source,
                        text=content,
                        order=0,
                    )
                )
                continue

            order = 0
            start = 0
            while start < len(content):
                end = min(len(content), start + max_chars)
                text = content[start:end].strip()
                if text:
                    chunks.append(
                        DocumentChunk(
                            chunkId=_build_chunk_id(document.paperId, order, text),
                            paperId=document.paperId,
                            title=document.title,
                            url=document.url,
                            doi=document.doi,
                            year=document.year,
                            source=document.source,
                            text=text,
                            order=order,
                        )
                    )
                    order += 1
                if end >= len(content):
                    break
                start += stride
        return chunks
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

### 文件 `app/rag/embedding_client.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `time`
- `httpx`
- `app.core.config -> get_settings`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`1`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `EmbeddingClient`

- 定义位置：`app/rag/embedding_client.py:10`
- docstring：DashScope/OpenAI-compatible embedding client.
- 方法数量：`7`

#### 方法 `__init__`

**定义位置** `app/rag/embedding_client.py:13`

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

#### 方法 `is_enabled`

**定义位置** `app/rag/embedding_client.py:16`

**函数签名**
```python
def is_enabled(self) -> bool
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return bool(self.settings.vector_retrieval_enabled and self.settings.qwen_api_key.strip() and self.settings.embedding_model.strip())`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`bool`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def is_enabled(self) -> bool:
        return bool(
            self.settings.vector_retrieval_enabled
            and self.settings.qwen_api_key.strip()
            and self.settings.embedding_model.strip()
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `embed_texts`

**定义位置** `app/rag/embedding_client.py:23`

**函数签名**
```python
def embed_texts(self, texts: list[str]) -> list[list[float]]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `texts` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[list[float]]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not texts`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if not self.is_enabled()`，真分支 1 条语句，假分支 0 条语句。
- 3. 注解赋值：`results: list[list[float]] = []`。
- 4. 赋值：`batch_size = max(1, min(self.settings.embedding_batch_size, 10))`。
- 5. 赋值：`url = f"{self.settings.qwen_base_url.rstrip('/')}/embeddings"`。
- 6. 赋值：`headers = {'Authorization': f'Bearer {self.settings.qwen_api_key}'}`。
- 7. 循环：遍历 `range(0, len(texts), batch_size)`，当前变量为 `start`。
- 8. 条件分支：`if len(results) != len(texts)`，真分支 1 条语句，假分支 0 条语句。
- 9. 返回结果：`return results`。

**关键局部变量**
- `batch`、`batch_size`、`headers`、`payload`、`results`、`start`、`url`、`vectors`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`RuntimeError`, `_embed_batch`, `_normalize_text`, `extend`, `is_enabled`, `len`, `max`, `min`, `range`, `rstrip`。
- 可能抛出异常（源码中显式 `raise`）：`RuntimeError`。

**源码片段（真实代码）**
```python
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if not self.is_enabled():
            raise RuntimeError("Embedding client is not enabled. Check API key and config.")

        results: list[list[float]] = []
        # DashScope text-embedding-v4 supports up to 10 input lines per request.
        batch_size = max(1, min(self.settings.embedding_batch_size, 10))
        url = f"{self.settings.qwen_base_url.rstrip('/')}/embeddings"
        headers = {"Authorization": f"Bearer {self.settings.qwen_api_key}"}

        for start in range(0, len(texts), batch_size):
            batch = [self._normalize_text(item) for item in texts[start : start + batch_size]]
            payload = {
                "model": self.settings.embedding_model,
                "input": batch,
            }
            vectors = self._embed_batch(
                url=url,
                headers=headers,
                payload=payload,
                expected=len(batch),
            )
            results.extend(vectors)

        if len(results) != len(texts):
            raise RuntimeError(
                f"Embedding size mismatch: expected {len(texts)}, got {len(results)}."
            )
        return results
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `embed_query`

**定义位置** `app/rag/embedding_client.py:55`

**函数签名**
```python
def embed_query(self, query: str) -> list[float]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `query` | `str` | `-` | 单条检索查询语句。 |

**返回值说明**
- 函数声明返回类型：`list[float]`。

**执行流程（按源码顺序）**
- 1. 赋值：`vectors = self.embed_texts([query])`。
- 2. 条件分支：`if not vectors or not vectors[0]`，真分支 1 条语句，假分支 0 条语句。
- 3. 返回结果：`return vectors[0]`。

**关键局部变量**
- `vectors`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`RuntimeError`, `embed_texts`。
- 可能抛出异常（源码中显式 `raise`）：`RuntimeError`。

**源码片段（真实代码）**
```python
    def embed_query(self, query: str) -> list[float]:
        vectors = self.embed_texts([query])
        if not vectors or not vectors[0]:
            raise RuntimeError("Empty embedding vector returned for query.")
        return vectors[0]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_normalize_text`

**定义位置** `app/rag/embedding_client.py:62`

**函数签名**
```python
def _normalize_text(text: str) -> str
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
- 1. 赋值：`normalized = ' '.join(str(text).split()).strip()`。
- 2. 返回结果：`return normalized if normalized else ' '`。

**关键局部变量**
- `normalized`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`join`, `split`, `str`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _normalize_text(text: str) -> str:
        normalized = " ".join(str(text).split()).strip()
        return normalized if normalized else " "
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_embed_batch`

**定义位置** `app/rag/embedding_client.py:66`

**函数签名**
```python
def _embed_batch(self, *, url: str, headers: dict[str, str], payload: dict, expected: int) -> list[list[float]]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `headers` | `dict[str, str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `payload` | `dict` | `-` | 请求体对象，通常由 API 层传入。 |
| `expected` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[list[float]]`。

**执行流程（按源码顺序）**
- 1. 赋值：`attempts = 3`。
- 2. 注解赋值：`last_error: Exception | None = None`。
- 3. 循环：遍历 `range(1, attempts + 1)`，当前变量为 `attempt`。
- 4. 条件分支：`if last_error is None`，真分支 1 条语句，假分支 0 条语句。
- 5. 抛出异常：`raise last_error`。

**关键局部变量**
- `attempt`、`attempts`、`body`、`last_error`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=1`、`return=1`。
- 主要调用：`RuntimeError`, `_parse_embeddings`, `json`, `post`, `raise_for_status`, `range`, `sleep`。
- 可能抛出异常（源码中显式 `raise`）：`RuntimeError`, `last_error`。

**源码片段（真实代码）**
```python
    def _embed_batch(
        self,
        *,
        url: str,
        headers: dict[str, str],
        payload: dict,
        expected: int,
    ) -> list[list[float]]:
        attempts = 3
        last_error: Exception | None = None
        for attempt in range(1, attempts + 1):
            try:
                response = httpx.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=self.settings.request_timeout_seconds,
                    trust_env=False,
                )
                response.raise_for_status()
                body = response.json()
                return self._parse_embeddings(body=body, expected=expected)
            except Exception as exc:  # pragma: no cover - network dependent
                last_error = exc
                if attempt < attempts:
                    time.sleep(0.5 * attempt)
                    continue
                break
        if last_error is None:  # pragma: no cover - defensive
            raise RuntimeError("Unknown embedding request error.")
        raise last_error
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_parse_embeddings`

**定义位置** `app/rag/embedding_client.py:99`

**函数签名**
```python
def _parse_embeddings(body: dict, expected: int) -> list[list[float]]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `body` | `dict` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `expected` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[list[float]]`。

**执行流程（按源码顺序）**
- 1. 赋值：`data = body.get('data', [])`。
- 2. 条件分支：`if not isinstance(data, list) or not data`，真分支 1 条语句，假分支 0 条语句。
- 3. 注解赋值：`indexed_vectors: dict[int, list[float]] = {}`。
- 4. 注解赋值：`fallback_vectors: list[list[float]] = []`。
- 5. 循环：遍历 `data`，当前变量为 `item`。
- 6. 条件分支：`if indexed_vectors`，真分支 3 条语句，假分支 0 条语句。
- 7. 条件分支：`if len(fallback_vectors) != expected`，真分支 1 条语句，假分支 0 条语句。
- 8. 返回结果：`return fallback_vectors`。

**关键局部变量**
- `data`、`embedding`、`fallback_vectors`、`idx`、`index`、`indexed_vectors`、`item`、`vector`、`vectors`

**代码结构要点（基于源码统计）**
- 控制结构：`if=8`、`for=2`、`while=0`、`try=1`、`return=2`。
- 主要调用：`RuntimeError`, `append`, `float`, `get`, `isinstance`, `len`, `pop`, `range`。
- 可能抛出异常（源码中显式 `raise`）：`RuntimeError`。

**源码片段（真实代码）**
```python
    def _parse_embeddings(body: dict, expected: int) -> list[list[float]]:
        data = body.get("data", [])
        if not isinstance(data, list) or not data:
            raise RuntimeError("Embedding API returned empty data.")

        indexed_vectors: dict[int, list[float]] = {}
        fallback_vectors: list[list[float]] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            embedding = item.get("embedding")
            if not isinstance(embedding, list) or not embedding:
                continue
            try:
                vector = [float(value) for value in embedding]
            except Exception as exc:  # pragma: no cover - defensive
                raise RuntimeError(f"Invalid embedding vector values: {exc}") from exc
            index = item.get("index")
            if isinstance(index, int):
                indexed_vectors[index] = vector
            else:
                fallback_vectors.append(vector)

        if indexed_vectors:
            vectors: list[list[float]] = []
            for idx in range(expected):
                if idx in indexed_vectors:
                    vectors.append(indexed_vectors[idx])
                elif fallback_vectors:
                    vectors.append(fallback_vectors.pop(0))
                else:
                    raise RuntimeError(f"Missing embedding for index {idx}.")
            return vectors

        if len(fallback_vectors) != expected:
            raise RuntimeError(
                f"Unexpected embedding count: expected {expected}, got {len(fallback_vectors)}."
            )
        return fallback_vectors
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

### 文件 `app/rag/hybrid_ranker.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `collections -> defaultdict`
- `app.core.config -> get_settings`
- `app.schemas.generate -> EvidenceItem`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_normalize_scores`

**定义位置** `app/rag/hybrid_ranker.py:9`

**函数签名**
```python
def _normalize_scores(items: list[EvidenceItem]) -> dict[str, float]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `items` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`dict[str, float]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not items`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`max_score = max((item.score for item in items))`。
- 3. 条件分支：`if max_score <= 0`，真分支 1 条语句，假分支 0 条语句。
- 4. 返回结果：`return {item.chunkId: item.score / max_score for item in items}`。

**关键局部变量**
- `max_score`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`max`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _normalize_scores(items: list[EvidenceItem]) -> dict[str, float]:
    if not items:
        return {}
    max_score = max(item.score for item in items)
    if max_score <= 0:
        return {item.chunkId: 0.0 for item in items}
    return {item.chunkId: item.score / max_score for item in items}
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `HybridRanker`

- 定义位置：`app/rag/hybrid_ranker.py:18`
- docstring：Blend lexical and vector evidence scores with paper-level diversity.
- 方法数量：`3`

#### 方法 `__init__`

**定义位置** `app/rag/hybrid_ranker.py:21`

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

#### 方法 `merge`

**定义位置** `app/rag/hybrid_ranker.py:24`

**函数签名**
```python
def merge(self, *, lexical: list[EvidenceItem], vector: list[EvidenceItem]) -> list[EvidenceItem]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `lexical` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `vector` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 赋值：`mode = self.settings.retrieval_mode.strip().lower()`。
- 2. 条件分支：`if mode == 'lexical'`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if mode == 'vector'`，真分支 2 条语句，假分支 0 条语句。
- 4. 赋值：`alpha = min(1.0, max(0.0, self.settings.hybrid_alpha))`。
- 5. 赋值：`lexical_norm = _normalize_scores(lexical)`。
- 6. 赋值：`vector_norm = _normalize_scores(vector)`。
- 7. 注解赋值：`by_chunk: dict[str, EvidenceItem] = {}`。
- 8. 注解赋值：`blended_scores: dict[str, float] = {}`。
- 9. 循环：遍历 `lexical`，当前变量为 `item`。
- 10. 循环：遍历 `vector`，当前变量为 `item`。
- 11. 赋值：`merged = []`。
- 12. 循环：遍历 `by_chunk.items()`，当前变量为 `(chunk_id, item)`。
- 13. 执行表达式：`merged.sort(key=lambda item: item.score, reverse=True)`。
- 14. 返回结果：`return self._limit_per_paper(merged, top_k=self.settings.rag_top_k)`。

**关键局部变量**
- `alpha`、`blended_scores`、`by_chunk`、`chunk_id`、`item`、`lexical_norm`、`merged`、`mode`、`vector_norm`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=3`、`while=0`、`try=0`、`return=4`。
- 主要调用：`_limit_per_paper`, `_normalize_scores`, `append`, `get`, `items`, `lower`, `max`, `min`, `model_copy`, `round`, `sort`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def merge(
        self,
        *,
        lexical: list[EvidenceItem],
        vector: list[EvidenceItem],
    ) -> list[EvidenceItem]:
        mode = self.settings.retrieval_mode.strip().lower()
        if mode == "lexical":
            return self._limit_per_paper(lexical, top_k=self.settings.rag_top_k)
        if mode == "vector":
            if not vector and lexical:
                return self._limit_per_paper(lexical, top_k=self.settings.rag_top_k)
            return self._limit_per_paper(vector, top_k=self.settings.rag_top_k)

        alpha = min(1.0, max(0.0, self.settings.hybrid_alpha))
        lexical_norm = _normalize_scores(lexical)
        vector_norm = _normalize_scores(vector)
        by_chunk: dict[str, EvidenceItem] = {}
        blended_scores: dict[str, float] = {}

        for item in lexical:
            by_chunk[item.chunkId] = item
            blended_scores[item.chunkId] = (1 - alpha) * lexical_norm.get(item.chunkId, 0.0)

        for item in vector:
            if item.chunkId not in by_chunk:
                by_chunk[item.chunkId] = item
                blended_scores[item.chunkId] = 0.0
            blended_scores[item.chunkId] += alpha * vector_norm.get(item.chunkId, 0.0)

        merged = []
        for chunk_id, item in by_chunk.items():
            merged.append(
                item.model_copy(
                    update={
                        "score": round(blended_scores.get(chunk_id, 0.0), 4),
                        "retrievalMethod": "hybrid",
                    }
                )
            )
        merged.sort(key=lambda item: item.score, reverse=True)
        return self._limit_per_paper(merged, top_k=self.settings.rag_top_k)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_limit_per_paper`

**定义位置** `app/rag/hybrid_ranker.py:67`

**函数签名**
```python
def _limit_per_paper(self, items: list[EvidenceItem], top_k: int) -> list[EvidenceItem]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `items` | `list[EvidenceItem]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `top_k` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 赋值：`per_paper_limit = max(1, self.settings.rag_per_paper_limit)`。
- 2. 注解赋值：`counts: dict[str, int] = defaultdict(int)`。
- 3. 注解赋值：`selected: list[EvidenceItem] = []`。
- 4. 循环：遍历 `items`，当前变量为 `item`。
- 5. 返回结果：`return selected`。

**关键局部变量**
- `counts`、`item`、`per_paper_limit`、`selected`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`append`, `defaultdict`, `len`, `max`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _limit_per_paper(self, items: list[EvidenceItem], top_k: int) -> list[EvidenceItem]:
        per_paper_limit = max(1, self.settings.rag_per_paper_limit)
        counts: dict[str, int] = defaultdict(int)
        selected: list[EvidenceItem] = []
        for item in items:
            if counts[item.paperId] >= per_paper_limit:
                continue
            counts[item.paperId] += 1
            selected.append(item)
            if len(selected) >= max(1, top_k):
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

### 文件 `app/rag/index_store.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `math`
- `collections -> Counter`
- `app.schemas.generate -> DocumentChunk`
- `app.tools.search_utils -> expand_query`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_tokenize`

**定义位置** `app/rag/index_store.py:8`

**函数签名**
```python
def _tokenize(text: str) -> list[str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`lowered = text.lower()`。
- 2. 注解赋值：`tokens: list[str] = []`。
- 3. 赋值：`current = []`。
- 4. 循环：遍历 `lowered`，当前变量为 `char`。
- 5. 条件分支：`if current`，真分支 2 条语句，假分支 0 条语句。
- 6. 返回结果：`return tokens`。

**关键局部变量**
- `char`、`current`、`lowered`、`token`、`tokens`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`append`, `isalnum`, `join`, `len`, `lower`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _tokenize(text: str) -> list[str]:
    lowered = text.lower()
    tokens: list[str] = []
    current = []
    for char in lowered:
        if char.isalnum() or "\u4e00" <= char <= "\u9fff":
            current.append(char)
        else:
            if current:
                token = "".join(current)
                if len(token) >= 2:
                    tokens.append(token)
                current = []
    if current:
        token = "".join(current)
        if len(token) >= 2:
            tokens.append(token)
    return tokens
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_cosine_similarity`

**定义位置** `app/rag/index_store.py:28`

**函数签名**
```python
def _cosine_similarity(lhs: Counter[str], rhs: Counter[str]) -> float
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `lhs` | `Counter[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `rhs` | `Counter[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not lhs or not rhs`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`dot = sum((lhs[token] * rhs[token] for token in lhs.keys() & rhs.keys()))`。
- 3. 条件分支：`if dot == 0`，真分支 1 条语句，假分支 0 条语句。
- 4. 赋值：`lhs_norm = math.sqrt(sum((value * value for value in lhs.values())))`。
- 5. 赋值：`rhs_norm = math.sqrt(sum((value * value for value in rhs.values())))`。
- 6. 条件分支：`if lhs_norm == 0 or rhs_norm == 0`，真分支 1 条语句，假分支 0 条语句。
- 7. 返回结果：`return dot / (lhs_norm * rhs_norm)`。

**关键局部变量**
- `dot`、`lhs_norm`、`rhs_norm`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=0`、`while=0`、`try=0`、`return=4`。
- 主要调用：`keys`, `sqrt`, `sum`, `values`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _cosine_similarity(lhs: Counter[str], rhs: Counter[str]) -> float:
    if not lhs or not rhs:
        return 0.0
    dot = sum(lhs[token] * rhs[token] for token in lhs.keys() & rhs.keys())
    if dot == 0:
        return 0.0
    lhs_norm = math.sqrt(sum(value * value for value in lhs.values()))
    rhs_norm = math.sqrt(sum(value * value for value in rhs.values()))
    if lhs_norm == 0 or rhs_norm == 0:
        return 0.0
    return dot / (lhs_norm * rhs_norm)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `ChunkIndexStore`

- 定义位置：`app/rag/index_store.py:41`
- docstring：In-memory lexical vector index for chunk retrieval.
- 方法数量：`2`

#### 方法 `__init__`

**定义位置** `app/rag/index_store.py:44`

**函数签名**
```python
def __init__(self, chunks: list[DocumentChunk]) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `chunks` | `list[DocumentChunk]` | `-` | 文档分块结果。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`self.chunks = chunks`。
- 2. 赋值：`self.chunk_vectors = [Counter(_tokenize(chunk.text)) for chunk in chunks]`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`Counter`, `_tokenize`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self, chunks: list[DocumentChunk]) -> None:
        self.chunks = chunks
        self.chunk_vectors = [Counter(_tokenize(chunk.text)) for chunk in chunks]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `search`

**定义位置** `app/rag/index_store.py:48`

**函数签名**
```python
def search(self, query: str, top_k: int) -> list[tuple[DocumentChunk, float]]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `top_k` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[tuple[DocumentChunk, float]]`。

**执行流程（按源码顺序）**
- 1. 赋值：`expanded_query = expand_query(query)`。
- 2. 赋值：`query_vector = Counter(_tokenize(f'{query} {expanded_query}'))`。
- 3. 注解赋值：`scored: list[tuple[DocumentChunk, float]] = []`。
- 4. 循环：遍历 `zip(self.chunks, self.chunk_vectors, strict=False)`，当前变量为 `(chunk, vector)`。
- 5. 执行表达式：`scored.sort(key=lambda item: item[1], reverse=True)`。
- 6. 返回结果：`return scored[:max(1, top_k)]`。

**关键局部变量**
- `chunk`、`expanded_query`、`query_vector`、`score`、`scored`、`title_vector`、`vector`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`Counter`, `_cosine_similarity`, `_tokenize`, `append`, `expand_query`, `max`, `sort`, `zip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def search(self, query: str, top_k: int) -> list[tuple[DocumentChunk, float]]:
        expanded_query = expand_query(query)
        query_vector = Counter(_tokenize(f"{query} {expanded_query}"))
        scored: list[tuple[DocumentChunk, float]] = []
        for chunk, vector in zip(self.chunks, self.chunk_vectors, strict=False):
            score = _cosine_similarity(query_vector, vector)
            if score <= 0:
                continue
            # Small title bonus when query tokens overlap paper title.
            title_vector = Counter(_tokenize(chunk.title))
            score += _cosine_similarity(query_vector, title_vector) * 0.15
            scored.append((chunk, score))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[: max(1, top_k)]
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

### 文件 `app/rag/kb_store.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `json`
- `pathlib -> Path`
- `threading -> Lock`
- `app.schemas.generate -> DocumentChunk`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`1`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `KnowledgeBaseStore`

- 定义位置：`app/rag/kb_store.py:10`
- docstring：Simple JSONL-based persistent store for external knowledge chunks.
- 方法数量：`6`

#### 方法 `__init__`

**定义位置** `app/rag/kb_store.py:13`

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

**定义位置** `app/rag/kb_store.py:17`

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

#### 方法 `_read_existing_chunk_ids`

**定义位置** `app/rag/kb_store.py:20`

**函数签名**
```python
def _read_existing_chunk_ids(self) -> set[str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`set[str]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.path.exists()`，真分支 1 条语句，假分支 0 条语句。
- 2. 注解赋值：`chunk_ids: set[str] = set()`。
- 3. 上下文管理：`with self.path.open('r', encoding='utf-8')`。
- 4. 返回结果：`return chunk_ids`。

**关键局部变量**
- `chunk_id`、`chunk_ids`、`handle`、`line`、`payload`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=1`、`return=2`。
- 主要调用：`add`, `exists`, `get`, `isinstance`, `loads`, `open`, `set`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _read_existing_chunk_ids(self) -> set[str]:
        if not self.path.exists():
            return set()

        chunk_ids: set[str] = set()
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    payload = json.loads(line)
                except json.JSONDecodeError:
                    continue
                chunk_id = payload.get("chunkId")
                if isinstance(chunk_id, str) and chunk_id:
                    chunk_ids.add(chunk_id)
        return chunk_ids
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `upsert_chunks`

**定义位置** `app/rag/kb_store.py:39`

**函数签名**
```python
def upsert_chunks(self, chunks: list[DocumentChunk]) -> int
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。
- 源码 docstring：Append new chunks that are not already present by chunkId.

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `chunks` | `list[DocumentChunk]` | `-` | 文档分块结果。 |

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`'Append new chunks that are not already present by chunkId.'`。
- 2. 条件分支：`if not chunks`，真分支 1 条语句，假分支 0 条语句。
- 3. 上下文管理：`with self._lock`。

**关键局部变量**
- `added`、`chunk`、`existing_ids`、`handle`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_ensure_parent_dir`, `_read_existing_chunk_ids`, `add`, `dumps`, `model_dump`, `open`, `write`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def upsert_chunks(self, chunks: list[DocumentChunk]) -> int:
        """Append new chunks that are not already present by chunkId."""
        if not chunks:
            return 0

        with self._lock:
            self._ensure_parent_dir()
            existing_ids = self._read_existing_chunk_ids()
            added = 0
            with self.path.open("a", encoding="utf-8") as handle:
                for chunk in chunks:
                    if chunk.chunkId in existing_ids:
                        continue
                    handle.write(json.dumps(chunk.model_dump(), ensure_ascii=False) + "\n")
                    existing_ids.add(chunk.chunkId)
                    added += 1
            return added
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `load_chunks`

**定义位置** `app/rag/kb_store.py:57`

**函数签名**
```python
def load_chunks(self, limit: int | None = None) -> list[DocumentChunk]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `limit` | `int | None` | `None` | 数量上限参数。 |

**返回值说明**
- 函数声明返回类型：`list[DocumentChunk]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.path.exists()`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`capped_limit = None if limit is None else max(1, limit)`。
- 3. 注解赋值：`chunks: list[DocumentChunk] = []`。
- 4. 上下文管理：`with self.path.open('r', encoding='utf-8')`。
- 5. 条件分支：`if capped_limit is None`，真分支 1 条语句，假分支 0 条语句。
- 6. 条件分支：`if len(chunks) <= capped_limit`，真分支 1 条语句，假分支 0 条语句。
- 7. 返回结果：`return chunks[-capped_limit:]`。

**关键局部变量**
- `capped_limit`、`chunks`、`handle`、`line`、`payload`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=1`、`while=0`、`try=1`、`return=4`。
- 主要调用：`append`, `exists`, `len`, `loads`, `max`, `model_validate`, `open`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def load_chunks(self, limit: int | None = None) -> list[DocumentChunk]:
        if not self.path.exists():
            return []

        capped_limit = None if limit is None else max(1, limit)
        chunks: list[DocumentChunk] = []
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    payload = json.loads(line)
                    chunks.append(DocumentChunk.model_validate(payload))
                except Exception:
                    continue
        if capped_limit is None:
            return chunks
        if len(chunks) <= capped_limit:
            return chunks
        # Keep the newest subset by tail slicing because JSONL appends in order.
        return chunks[-capped_limit:]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `stats`

**定义位置** `app/rag/kb_store.py:80`

**函数签名**
```python
def stats(self) -> dict[str, int]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`dict[str, int]`。

**执行流程（按源码顺序）**
- 1. 赋值：`chunks = self.load_chunks()`。
- 2. 返回结果：`return {'totalChunks': len(chunks), 'totalPapers': len({chunk.paperId for chunk in chunks})}`。

**关键局部变量**
- `chunks`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`len`, `load_chunks`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def stats(self) -> dict[str, int]:
        chunks = self.load_chunks()
        return {
            "totalChunks": len(chunks),
            "totalPapers": len({chunk.paperId for chunk in chunks}),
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

### 文件 `app/rag/retriever.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `collections -> defaultdict`
- `app.core.config -> get_settings`
- `app.rag.index_store -> ChunkIndexStore`
- `app.schemas.generate -> DocumentChunk, EvidenceItem`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_short_snippet`

**定义位置** `app/rag/retriever.py:8`

**函数签名**
```python
def _short_snippet(text: str, max_len: int = 260) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `max_len` | `int` | `260` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized = ' '.join(text.split())`。
- 2. 条件分支：`if len(normalized) <= max_len`，真分支 1 条语句，假分支 0 条语句。
- 3. 返回结果：`return normalized[:max_len - 3].rstrip() + '...'`。

**关键局部变量**
- `normalized`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`join`, `len`, `rstrip`, `split`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _short_snippet(text: str, max_len: int = 260) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= max_len:
        return normalized
    return normalized[: max_len - 3].rstrip() + "..."
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `EvidenceRetriever`

- 定义位置：`app/rag/retriever.py:15`
- docstring：Retrieve top evidence chunks with paper-level diversity control.
- 方法数量：`3`

#### 方法 `__init__`

**定义位置** `app/rag/retriever.py:18`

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

#### 方法 `retrieve`

**定义位置** `app/rag/retriever.py:21`

**函数签名**
```python
def retrieve(self, *, query: str, chunks: list[DocumentChunk], queries: list[str] | None = None) -> list[EvidenceItem]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `chunks` | `list[DocumentChunk]` | `-` | 文档分块结果。 |
| `queries` | `list[str] | None` | `None` | 多条检索查询集合。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not chunks`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`index = ChunkIndexStore(chunks)`。
- 3. 赋值：`active_queries = self._build_active_queries(base_query=query, queries=queries)`。
- 4. 赋值：`per_query_top_k = max(self.settings.rag_top_k * 3, 12)`。
- 5. 注解赋值：`fused: dict[str, dict[str, object]] = {}`。
- 6. 循环：遍历 `active_queries`，当前变量为 `q`。
- 7. 条件分支：`if not fused`，真分支 1 条语句，假分支 0 条语句。
- 8. 赋值：`max_sum = max((float(item['score_sum']) for item in fused.values()))`。
- 9. 赋值：`max_peak = max((float(item['max_score']) for item in fused.values()))`。
- 10. 赋值：`max_rrf = max((float(item['rrf']) for item in fused.values()))`。
- 11. 赋值：`max_sum = max(max_sum, 1e-09)`。
- 12. 赋值：`max_peak = max(max_peak, 1e-09)`。
- 13. 赋值：`max_rrf = max(max_rrf, 1e-09)`。
- 14. 注解赋值：`candidates: list[tuple[DocumentChunk, float, str]] = []`。
- 15. 循环：遍历 `fused.values()`，当前变量为 `item`。
- 16. 执行表达式：`candidates.sort(key=lambda row: row[1], reverse=True)`。
- 17. 赋值：`per_paper_limit = max(1, self.settings.rag_per_paper_limit)`。
- 18. 注解赋值：`counts_by_paper: dict[str, int] = defaultdict(int)`。
- 19. 注解赋值：`evidence: list[EvidenceItem] = []`。
- 20. 赋值：`method = 'lexical_multi' if len(active_queries) > 1 else 'lexical'`。
- 21. 循环：遍历 `candidates`，当前变量为 `(chunk, score, matched_query)`。
- 22. 返回结果：`return evidence`。

**关键局部变量**
- `active_queries`、`avg_score`、`candidates`、`chunk`、`counts_by_paper`、`entry`、`evidence`、`fused`、`fused_score`、`index`、`item`、`matched_query`、`max_peak`、`max_rrf`、`max_sum`、`method`、`norm_avg`、`norm_peak`、`norm_rrf`、`per_paper_limit`、`per_query_top_k`、`q`、`rank`、`score`、`scored`

**代码结构要点（基于源码统计）**
- 控制结构：`if=8`、`for=4`、`while=0`、`try=0`、`return=3`。
- 主要调用：`ChunkIndexStore`, `EvidenceItem`, `_build_active_queries`, `_short_snippet`, `append`, `defaultdict`, `enumerate`, `float`, `get`, `int`, `len`, `max`, `round`, `search`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def retrieve(
        self,
        *,
        query: str,
        chunks: list[DocumentChunk],
        queries: list[str] | None = None,
    ) -> list[EvidenceItem]:
        if not chunks:
            return []
        index = ChunkIndexStore(chunks)
        active_queries = self._build_active_queries(base_query=query, queries=queries)
        per_query_top_k = max(self.settings.rag_top_k * 3, 12)
        fused: dict[str, dict[str, object]] = {}

        for q in active_queries:
            scored = index.search(query=q, top_k=per_query_top_k)
            for rank, (chunk, score) in enumerate(scored, start=1):
                if score <= 0:
                    continue
                entry = fused.get(chunk.chunkId)
                if entry is None:
                    entry = {
                        "chunk": chunk,
                        "score_sum": 0.0,
                        "max_score": 0.0,
                        "rrf": 0.0,
                        "hits": 0,
                        "best_query": q,
                        "best_query_score": score,
                    }
                    fused[chunk.chunkId] = entry
                entry["score_sum"] = float(entry["score_sum"]) + score
                entry["max_score"] = max(float(entry["max_score"]), score)
                entry["rrf"] = float(entry["rrf"]) + (1.0 / (self.settings.rag_rrf_k + rank))
                entry["hits"] = int(entry["hits"]) + 1
                if score > float(entry["best_query_score"]):
                    entry["best_query_score"] = score
                    entry["best_query"] = q

        if not fused:
            return []

        max_sum = max(float(item["score_sum"]) for item in fused.values())
        max_peak = max(float(item["max_score"]) for item in fused.values())
        max_rrf = max(float(item["rrf"]) for item in fused.values())
... # 省略 24 行 ...
                continue
            counts_by_paper[chunk.paperId] += 1
            evidence.append(
                EvidenceItem(
                    chunkId=chunk.chunkId,
                    paperId=chunk.paperId,
                    title=chunk.title,
                    url=chunk.url,
                    doi=chunk.doi,
                    year=chunk.year,
                    source=chunk.source,
                    query=matched_query,
                    score=round(score, 4),
                    snippet=_short_snippet(chunk.text),
                    retrievalMethod=method,
                )
            )
            if len(evidence) >= self.settings.rag_top_k:
                break
        return evidence
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_build_active_queries`

**定义位置** `app/rag/retriever.py:111`

**函数签名**
```python
def _build_active_queries(self, *, base_query: str, queries: list[str] | None) -> list[str]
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
- `key`、`ordered`、`seen`、`text`、`value`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_push`, `add`, `append`, `lower`, `max`, `set`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _build_active_queries(self, *, base_query: str, queries: list[str] | None) -> list[str]:
        ordered: list[str] = []
        seen: set[str] = set()

        def _push(value: str) -> None:
            text = value.strip()
            if not text:
                return
            key = text.lower()
            if key in seen:
                return
            seen.add(key)
            ordered.append(text)

        _push(base_query)
        if self.settings.rag_multi_query_enabled and queries:
            for value in queries[: max(1, self.settings.rag_multi_query_max_queries)]:
                _push(value)
        return ordered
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

### 文件 `app/rag/vector_store.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `__future__ -> annotations`
- `hashlib`
- `httpx`
- `app.core.config -> get_settings`
- `app.schemas.generate -> DocumentChunk, EvidenceItem`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_point_id_from_chunk_id`

**定义位置** `app/rag/vector_store.py:11`

**函数签名**
```python
def _point_id_from_chunk_id(chunk_id: str) -> int
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `chunk_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 赋值：`digest = hashlib.sha1(chunk_id.encode('utf-8', errors='ignore')).hexdigest()`。
- 2. 返回结果：`return int(digest[:15], 16)`。

**关键局部变量**
- `digest`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`encode`, `hexdigest`, `int`, `sha1`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _point_id_from_chunk_id(chunk_id: str) -> int:
    digest = hashlib.sha1(chunk_id.encode("utf-8", errors="ignore")).hexdigest()
    # Keep it within 64-bit positive integer range.
    return int(digest[:15], 16)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_short_snippet`

**定义位置** `app/rag/vector_store.py:17`

**函数签名**
```python
def _short_snippet(text: str, max_len: int = 260) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `max_len` | `int` | `260` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized = ' '.join(text.split())`。
- 2. 条件分支：`if len(normalized) <= max_len`，真分支 1 条语句，假分支 0 条语句。
- 3. 返回结果：`return normalized[:max_len - 3].rstrip() + '...'`。

**关键局部变量**
- `normalized`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`join`, `len`, `rstrip`, `split`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _short_snippet(text: str, max_len: int = 260) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= max_len:
        return normalized
    return normalized[: max_len - 3].rstrip() + "..."
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `QdrantVectorStore`

- 定义位置：`app/rag/vector_store.py:24`
- docstring：HTTP-based minimal Qdrant client for upsert and vector search.
- 方法数量：`7`

#### 方法 `__init__`

**定义位置** `app/rag/vector_store.py:27`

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

#### 方法 `is_enabled`

**定义位置** `app/rag/vector_store.py:30`

**函数签名**
```python
def is_enabled(self) -> bool
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return bool(self.settings.vector_retrieval_enabled and self.settings.qdrant_url.strip())`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`bool`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def is_enabled(self) -> bool:
        return bool(self.settings.vector_retrieval_enabled and self.settings.qdrant_url.strip())
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `ensure_collection`

**定义位置** `app/rag/vector_store.py:33`

**函数签名**
```python
def ensure_collection(self, vector_size: int) -> None
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `vector_size` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if vector_size <= 0`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if not self.is_enabled()`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`collection_url = self._collection_url`。
- 4. 赋值：`response = httpx.get(collection_url, headers=self._headers, timeout=self.settings.qdrant_timeout_seconds, trust_env=False)`。
- 5. 条件分支：`if response.status_code == 200`，真分支 1 条语句，假分支 0 条语句。
- 6. 条件分支：`if response.status_code != 404`，真分支 1 条语句，假分支 0 条语句。
- 7. 赋值：`payload = {'vectors': {'size': vector_size, 'distance': self.settings.qdrant_distance}}`。
- 8. 赋值：`create_response = httpx.put(collection_url, headers=self._headers, json=payload, timeout=self.settings.qdrant_timeout_seconds, trust_env=False)`。
- 9. 执行表达式：`create_response.raise_for_status()`。

**关键局部变量**
- `collection_url`、`create_response`、`payload`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`RuntimeError`, `ValueError`, `get`, `is_enabled`, `put`, `raise_for_status`。
- 可能抛出异常（源码中显式 `raise`）：`RuntimeError`, `ValueError`。

**源码片段（真实代码）**
```python
    def ensure_collection(self, vector_size: int) -> None:
        if vector_size <= 0:
            raise ValueError("vector_size must be > 0.")
        if not self.is_enabled():
            raise RuntimeError("Qdrant store is not enabled.")

        collection_url = self._collection_url
        response = httpx.get(
            collection_url,
            headers=self._headers,
            timeout=self.settings.qdrant_timeout_seconds,
            trust_env=False,
        )
        if response.status_code == 200:
            return
        if response.status_code != 404:
            response.raise_for_status()

        payload = {
            "vectors": {
                "size": vector_size,
                "distance": self.settings.qdrant_distance,
            }
        }
        create_response = httpx.put(
            collection_url,
            headers=self._headers,
            json=payload,
            timeout=self.settings.qdrant_timeout_seconds,
            trust_env=False,
        )
        create_response.raise_for_status()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `upsert_chunk_vectors`

**定义位置** `app/rag/vector_store.py:66`

**函数签名**
```python
def upsert_chunk_vectors(self, *, chunks: list[DocumentChunk], vectors: list[list[float]]) -> int
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `chunks` | `list[DocumentChunk]` | `-` | 文档分块结果。 |
| `vectors` | `list[list[float]]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`int`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not chunks`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if len(chunks) != len(vectors)`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if not vectors or not vectors[0]`，真分支 1 条语句，假分支 0 条语句。
- 4. 执行表达式：`self.ensure_collection(vector_size=len(vectors[0]))`。
- 5. 赋值：`points = []`。
- 6. 循环：遍历 `zip(chunks, vectors, strict=False)`，当前变量为 `(chunk, vector)`。
- 7. 赋值：`upsert_url = f'{self._collection_url}/points?wait=true'`。
- 8. 赋值：`response = httpx.put(upsert_url, headers=self._headers, json={'points': points}, timeout=self.settings.qdrant_timeout_seconds, trust_env=False)`。
- 9. 执行表达式：`response.raise_for_status()`。
- 10. 返回结果：`return len(points)`。

**关键局部变量**
- `chunk`、`points`、`response`、`upsert_url`、`vector`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=0`、`return=3`。
- 主要调用：`ValueError`, `_point_id_from_chunk_id`, `append`, `ensure_collection`, `len`, `put`, `raise_for_status`, `zip`。
- 可能抛出异常（源码中显式 `raise`）：`ValueError`。

**源码片段（真实代码）**
```python
    def upsert_chunk_vectors(
        self,
        *,
        chunks: list[DocumentChunk],
        vectors: list[list[float]],
    ) -> int:
        if not chunks:
            return 0
        if len(chunks) != len(vectors):
            raise ValueError("chunks and vectors length mismatch.")
        if not vectors or not vectors[0]:
            return 0

        self.ensure_collection(vector_size=len(vectors[0]))
        points = []
        for chunk, vector in zip(chunks, vectors, strict=False):
            points.append(
                {
                    "id": _point_id_from_chunk_id(chunk.chunkId),
                    "vector": vector,
                    "payload": {
                        "chunkId": chunk.chunkId,
                        "paperId": chunk.paperId,
                        "title": chunk.title,
                        "url": chunk.url,
                        "doi": chunk.doi,
                        "year": chunk.year,
                        "source": chunk.source,
                        "text": chunk.text,
                        "order": chunk.order,
                    },
                }
            )

        upsert_url = f"{self._collection_url}/points?wait=true"
        response = httpx.put(
            upsert_url,
            headers=self._headers,
            json={"points": points},
            timeout=self.settings.qdrant_timeout_seconds,
            trust_env=False,
        )
        response.raise_for_status()
        return len(points)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `search`

**定义位置** `app/rag/vector_store.py:111`

**函数签名**
```python
def search(self, *, query: str, query_vector: list[float], limit: int) -> list[EvidenceItem]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `query_vector` | `list[float]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `limit` | `int` | `-` | 数量上限参数。 |

**返回值说明**
- 函数声明返回类型：`list[EvidenceItem]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not query_vector`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if limit <= 0`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`payload = {'vector': query_vector, 'limit': limit, 'with_payload': True}`。
- 4. 赋值：`search_url = f'{self._collection_url}/points/search'`。
- 5. 赋值：`response = httpx.post(search_url, headers=self._headers, json=payload, timeout=self.settings.qdrant_timeout_seconds, trust_env=False)`。
- 6. 条件分支：`if response.status_code == 404`，真分支 3 条语句，假分支 0 条语句。
- 7. 执行表达式：`response.raise_for_status()`。
- 8. 赋值：`body = response.json()`。
- 9. 赋值：`hits = body.get('result', [])`。
- 10. 条件分支：`if not isinstance(hits, list)`，真分支 1 条语句，假分支 0 条语句。
- 11. 注解赋值：`evidence: list[EvidenceItem] = []`。
- 12. 循环：遍历 `hits`，当前变量为 `item`。
- 13. 返回结果：`return evidence`。

**关键局部变量**
- `body`、`chunk_id`、`evidence`、`hits`、`item`、`paper_id`、`payload`、`payload_data`、`query_payload`、`query_url`、`response`、`score`、`search_url`、`text`、`title`、`url`

**代码结构要点（基于源码统计）**
- 控制结构：`if=7`、`for=1`、`while=0`、`try=0`、`return=4`。
- 主要调用：`EvidenceItem`, `_short_snippet`, `append`, `float`, `get`, `isinstance`, `json`, `post`, `raise_for_status`, `round`, `str`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def search(
        self,
        *,
        query: str,
        query_vector: list[float],
        limit: int,
    ) -> list[EvidenceItem]:
        if not query_vector:
            return []
        if limit <= 0:
            return []

        payload = {
            "vector": query_vector,
            "limit": limit,
            "with_payload": True,
        }
        search_url = f"{self._collection_url}/points/search"
        response = httpx.post(
            search_url,
            headers=self._headers,
            json=payload,
            timeout=self.settings.qdrant_timeout_seconds,
            trust_env=False,
        )
        if response.status_code == 404:
            # Newer Qdrant versions prefer /points/query.
            query_url = f"{self._collection_url}/points/query"
            query_payload = {
                "query": query_vector,
                "limit": limit,
                "with_payload": True,
            }
            response = httpx.post(
                query_url,
                headers=self._headers,
                json=query_payload,
                timeout=self.settings.qdrant_timeout_seconds,
                trust_env=False,
            )
        response.raise_for_status()
        body = response.json()
        hits = body.get("result", [])
        if not isinstance(hits, list):
            return []
... # 省略 12 行 ...
            if not chunk_id or not paper_id or not title or not url:
                continue
            text = str(payload_data.get("text", "")).strip()
            score = float(item.get("score", 0.0))
            evidence.append(
                EvidenceItem(
                    chunkId=chunk_id,
                    paperId=paper_id,
                    title=title,
                    url=url,
                    doi=payload_data.get("doi"),
                    year=payload_data.get("year"),
                    source=str(payload_data.get("source", "qdrant")),
                    query=query,
                    score=round(score, 4),
                    snippet=_short_snippet(text),
                    retrievalMethod="vector",
                )
            )
        return evidence
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_collection_url`

**定义位置** `app/rag/vector_store.py:190`

**函数签名**
```python
def _collection_url(self) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return f"{self.settings.qdrant_url.rstrip('/')}/collections/{self.settings.qdrant_collection}"`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`rstrip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _collection_url(self) -> str:
        return (
            f"{self.settings.qdrant_url.rstrip('/')}/collections/"
            f"{self.settings.qdrant_collection}"
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_headers`

**定义位置** `app/rag/vector_store.py:197`

**函数签名**
```python
def _headers(self) -> dict[str, str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`dict[str, str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`headers = {'Content-Type': 'application/json'}`。
- 2. 条件分支：`if self.settings.qdrant_api_key.strip()`，真分支 1 条语句，假分支 0 条语句。
- 3. 返回结果：`return headers`。

**关键局部变量**
- `headers`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.settings.qdrant_api_key.strip():
            headers["api-key"] = self.settings.qdrant_api_key
        return headers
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
