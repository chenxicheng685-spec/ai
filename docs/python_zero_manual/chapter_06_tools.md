# 第6章：Tool 层（函数级源码说明书）

## 本章目标
理解工具的注册、执行、契约与真实业务逻辑。

## 本章覆盖文件
- `app/tools/__init__.py`
- `app/tools/contract.py`
- `app/tools/fetch_tool.py`
- `app/tools/providers/__init__.py`
- `app/tools/providers/arxiv_provider.py`
- `app/tools/providers/base.py`
- `app/tools/providers/mock_provider.py`
- `app/tools/registry.py`
- `app/tools/search_tool.py`
- `app/tools/search_utils.py`
- `app/tools/summarize_tool.py`
- `app/tools/write_tool.py`

## 逐文件源码讲解

### 文件 `app/tools/__init__.py`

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
- 1. 执行表达式：`'Tool implementations used by the orchestrator.'`。

**模块级源码片段**
```python
"""Tool implementations used by the orchestrator."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/tools/contract.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `dataclasses -> dataclass, field`
- `typing -> Any, Callable`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`2`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `ToolContract`

- 定义位置：`app/tools/contract.py:6`
- docstring：Unified tool contract metadata.
- 方法数量：`0`

- 该类无显式方法。

#### 类 `ToolPlanStep`

- 定义位置：`app/tools/contract.py:18`
- docstring：Declarative tool-plan step.
- 方法数量：`0`

- 该类无显式方法。

**模块级执行逻辑（非函数代码）**
- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/tools/fetch_tool.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `hashlib`
- `html`
- `io`
- `re`
- `urllib.parse -> urlparse`
- `httpx`
- `app.core.config -> get_settings`
- `app.schemas.generate -> FetchedDocument, ReferenceCandidate`

**结构概览**
- 顶层函数数量：`10`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_normalize_text`

**定义位置** `app/tools/fetch_tool.py:56`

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
- 1. 赋值：`cleaned = text.replace('\r', ' ').replace('\n', ' ')`。
- 2. 赋值：`cleaned = re.sub('\\s+', ' ', cleaned).strip()`。
- 3. 返回结果：`return cleaned`。

**关键局部变量**
- `cleaned`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`replace`, `strip`, `sub`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _normalize_text(text: str) -> str:
    cleaned = text.replace("\r", " ").replace("\n", " ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_truncate_text`

**定义位置** `app/tools/fetch_tool.py:62`

**函数签名**
```python
def _truncate_text(text: str, limit: int) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `limit` | `int` | `-` | 数量上限参数。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if len(text) <= limit`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return text[:limit].rstrip() + ' ...'`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`len`, `rstrip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _truncate_text(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + " ..."
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_build_paper_id`

**定义位置** `app/tools/fetch_tool.py:68`

**函数签名**
```python
def _build_paper_id(url: str, title: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`seed = f'{url}|{title}'.encode('utf-8', errors='ignore')`。
- 2. 返回结果：`return hashlib.sha1(seed).hexdigest()[:16]`。

**关键局部变量**
- `seed`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`encode`, `hexdigest`, `sha1`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_paper_id(url: str, title: str) -> str:
    seed = f"{url}|{title}".encode("utf-8", errors="ignore")
    return hashlib.sha1(seed).hexdigest()[:16]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_extract_arxiv_id`

**定义位置** `app/tools/fetch_tool.py:73`

**函数签名**
```python
def _extract_arxiv_id(url: str) -> str | None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str | None`。

**执行流程（按源码顺序）**
- 1. 赋值：`match = _ARXIV_ID_PATTERN.search(url)`。
- 2. 条件分支：`if not match`，真分支 1 条语句，假分支 0 条语句。
- 3. 返回结果：`return match.group('id')`。

**关键局部变量**
- `match`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`group`, `search`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _extract_arxiv_id(url: str) -> str | None:
    match = _ARXIV_ID_PATTERN.search(url)
    if not match:
        return None
    return match.group("id")
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_build_arxiv_fulltext_urls`

**定义位置** `app/tools/fetch_tool.py:80`

**函数签名**
```python
def _build_arxiv_fulltext_urls(arxiv_id: str) -> list[str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `arxiv_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`clean_id = arxiv_id.strip()`。
- 2. 赋值：`without_version = clean_id.split('v')[0]`。
- 3. 返回结果：`return [f'https://arxiv.org/html/{clean_id}', f'https://ar5iv.org/html/{without_version}']`。

**关键局部变量**
- `clean_id`、`without_version`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`split`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_arxiv_fulltext_urls(arxiv_id: str) -> list[str]:
    clean_id = arxiv_id.strip()
    without_version = clean_id.split("v")[0]
    return [
        f"https://arxiv.org/html/{clean_id}",
        f"https://ar5iv.org/html/{without_version}",
    ]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_build_arxiv_pdf_urls`

**定义位置** `app/tools/fetch_tool.py:89`

**函数签名**
```python
def _build_arxiv_pdf_urls(arxiv_id: str) -> list[str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `arxiv_id` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`clean_id = arxiv_id.strip()`。
- 2. 返回结果：`return [f'https://arxiv.org/pdf/{clean_id}.pdf', f'https://export.arxiv.org/pdf/{clean_id}.pdf']`。

**关键局部变量**
- `clean_id`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_arxiv_pdf_urls(arxiv_id: str) -> list[str]:
    clean_id = arxiv_id.strip()
    return [f"https://arxiv.org/pdf/{clean_id}.pdf", f"https://export.arxiv.org/pdf/{clean_id}.pdf"]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_html_to_text_fallback`

**定义位置** `app/tools/fetch_tool.py:94`

**函数签名**
```python
def _html_to_text_fallback(raw_html: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `raw_html` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not raw_html`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`text = _COMMENT_PATTERN.sub(' ', raw_html)`。
- 3. 赋值：`text = _SCRIPT_STYLE_PATTERN.sub(' ', text)`。
- 4. 赋值：`text = _TAG_PATTERN.sub(' ', text)`。
- 5. 赋值：`text = html.unescape(text)`。
- 6. 返回结果：`return _normalize_text(text)`。

**关键局部变量**
- `text`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_normalize_text`, `sub`, `unescape`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _html_to_text_fallback(raw_html: str) -> str:
    if not raw_html:
        return ""
    text = _COMMENT_PATTERN.sub(" ", raw_html)
    text = _SCRIPT_STYLE_PATTERN.sub(" ", text)
    text = _TAG_PATTERN.sub(" ", text)
    text = html.unescape(text)
    return _normalize_text(text)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_is_placeholder_or_local`

**定义位置** `app/tools/fetch_tool.py:104`

**函数签名**
```python
def _is_placeholder_or_local(url: str) -> bool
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
- 1. 赋值：`parsed = urlparse(url)`。
- 2. 赋值：`host = (parsed.hostname or '').lower()`。
- 3. 条件分支：`if parsed.scheme in {'kb'}`，真分支 1 条语句，假分支 0 条语句。
- 4. 返回结果：`return host in _PLACEHOLDER_HOSTS`。

**关键局部变量**
- `host`、`parsed`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`lower`, `urlparse`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _is_placeholder_or_local(url: str) -> bool:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme in {"kb"}:
        return True
    return host in _PLACEHOLDER_HOSTS
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_looks_like_section_heading`

**定义位置** `app/tools/fetch_tool.py:112`

**函数签名**
```python
def _looks_like_section_heading(line: str) -> bool
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `line` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 赋值：`stripped = line.strip()`。
- 2. 条件分支：`if len(stripped) < 2 or len(stripped) > 120`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`lower = stripped.lower().strip(':： ')`。
- 4. 条件分支：`if lower in _EN_SECTION_HEADINGS`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if stripped.strip(':： ') in _ZH_SECTION_HEADINGS`，真分支 1 条语句，假分支 0 条语句。
- 6. 条件分支：`if re.match('^\\d+(\\.\\d+){0,3}[\\)\\.]?\\s+.{2,}$', stripped)`，真分支 1 条语句，假分支 0 条语句。
- 7. 条件分支：`if re.match('^[一二三四五六七八九十]+[、.]\\s?.{2,}$', stripped)`，真分支 1 条语句，假分支 0 条语句。
- 8. 返回结果：`return bool(stripped.isupper() and len(stripped.split()) <= 8 and (len(stripped) >= 4))`。

**关键局部变量**
- `lower`、`stripped`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=0`、`while=0`、`try=0`、`return=6`。
- 主要调用：`bool`, `isupper`, `len`, `lower`, `match`, `split`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _looks_like_section_heading(line: str) -> bool:
    stripped = line.strip()
    if len(stripped) < 2 or len(stripped) > 120:
        return False
    lower = stripped.lower().strip(":： ")
    if lower in _EN_SECTION_HEADINGS:
        return True
    if stripped.strip(":： ") in _ZH_SECTION_HEADINGS:
        return True
    if re.match(r"^\d+(\.\d+){0,3}[\)\.]?\s+.{2,}$", stripped):
        return True
    if re.match(r"^[一二三四五六七八九十]+[、.]\s?.{2,}$", stripped):
        return True
    return bool(stripped.isupper() and len(stripped.split()) <= 8 and len(stripped) >= 4)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_build_structured_sections`

**定义位置** `app/tools/fetch_tool.py:128`

**函数签名**
```python
def _build_structured_sections(raw_text: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `raw_text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`lines = [line.strip() for line in raw_text.splitlines() if line.strip()]`。
- 2. 条件分支：`if not lines`，真分支 1 条语句，假分支 0 条语句。
- 3. 注解赋值：`sections: list[tuple[str, list[str]]] = []`。
- 4. 赋值：`current_title = 'Body'`。
- 5. 注解赋值：`current_body: list[str] = []`。
- 6. 定义内部函数：`flush`（延迟到调用时执行）。
- 7. 循环：遍历 `lines`，当前变量为 `line`。
- 8. 执行表达式：`flush()`。
- 9. 条件分支：`if not sections`，真分支 1 条语句，假分支 0 条语句。
- 10. 注解赋值：`rendered: list[str] = []`。
- 11. 循环：遍历 `sections`，当前变量为 `(title, body_parts)`。
- 12. 返回结果：`return '\n\n'.join(rendered)`。

**关键局部变量**
- `body_parts`、`body_text`、`current_body`、`current_title`、`line`、`lines`、`rendered`、`sections`、`title`

**代码结构要点（基于源码统计）**
- 控制结构：`if=6`、`for=2`、`while=0`、`try=0`、`return=5`。
- 主要调用：`_looks_like_section_heading`, `_normalize_text`, `append`, `flush`, `join`, `len`, `splitlines`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _build_structured_sections(raw_text: str) -> str:
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    if not lines:
        return ""

    sections: list[tuple[str, list[str]]] = []
    current_title = "Body"
    current_body: list[str] = []

    def flush() -> None:
        if not current_body:
            return
        body_text = _normalize_text(" ".join(current_body))
        if len(body_text) < 120:
            return
        sections.append((current_title, [body_text]))

    for line in lines:
        if _looks_like_section_heading(line):
            flush()
            current_title = line.strip(":： ")
            current_body = []
            continue
        current_body.append(line)
    flush()

    if not sections:
        return _normalize_text(" ".join(lines))

    rendered: list[str] = []
    for title, body_parts in sections:
        body_text = _normalize_text(" ".join(body_parts))
        if not body_text:
            continue
        rendered.append(f"[SECTION] {title}\n{body_text}")
    return "\n\n".join(rendered)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `FetchTool`

- 定义位置：`app/tools/fetch_tool.py:166`
- docstring：Fetch content from selected references (full-text-first, abstract fallback).
- 方法数量：`9`

#### 方法 `__init__`

**定义位置** `app/tools/fetch_tool.py:169`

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

#### 方法 `fetch`

**定义位置** `app/tools/fetch_tool.py:172`

**函数签名**
```python
def fetch(self, candidates: list[ReferenceCandidate]) -> list[FetchedDocument]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `candidates` | `list[ReferenceCandidate]` | `-` | 候选文献集合，通常来自检索结果。 |

**返回值说明**
- 函数声明返回类型：`list[FetchedDocument]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`documents: list[FetchedDocument] = []`。
- 2. 循环：遍历 `candidates`，当前变量为 `candidate`。
- 3. 返回结果：`return documents`。

**关键局部变量**
- `candidate`、`content`、`content_source`、`documents`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`FetchedDocument`, `_build_paper_id`, `_resolve_content`, `append`, `len`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def fetch(self, candidates: list[ReferenceCandidate]) -> list[FetchedDocument]:
        documents: list[FetchedDocument] = []
        for candidate in candidates:
            content, content_source = self._resolve_content(candidate)
            documents.append(
                FetchedDocument(
                    paperId=_build_paper_id(candidate.url, candidate.title),
                    title=candidate.title,
                    url=candidate.url,
                    doi=candidate.doi,
                    year=candidate.year,
                    source=candidate.source,
                    content=content,
                    contentSource=content_source,
                    contentLength=len(content),
                )
            )
        return documents
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_resolve_content`

**定义位置** `app/tools/fetch_tool.py:191`

**函数签名**
```python
def _resolve_content(self, candidate: ReferenceCandidate) -> tuple[str, str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `candidate` | `ReferenceCandidate` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`tuple[str, str]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if self.settings.fetch_fulltext_enabled and candidate.url.strip() and (not _is_placeholder_or_local(candidate.url))`，真分支 2 条语句，假分支 0 条语句。
- 2. 赋值：`abstract = _normalize_text(candidate.abstract or '')`。
- 3. 条件分支：`if abstract`，真分支 1 条语句，假分支 0 条语句。
- 4. 赋值：`fallback = f'{candidate.title}. Content unavailable in source metadata.'`。
- 5. 返回结果：`return (_truncate_text(_normalize_text(fallback), self.settings.fetch_max_chars), 'fallback')`。

**关键局部变量**
- `abstract`、`fallback`、`full_text`、`full_text_source`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_fetch_full_text`, `_is_placeholder_or_local`, `_normalize_text`, `_truncate_text`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _resolve_content(self, candidate: ReferenceCandidate) -> tuple[str, str]:
        if (
            self.settings.fetch_fulltext_enabled
            and candidate.url.strip()
            and not _is_placeholder_or_local(candidate.url)
        ):
            full_text, full_text_source = self._fetch_full_text(candidate.url)
            if full_text:
                return full_text, full_text_source

        abstract = _normalize_text(candidate.abstract or "")
        if abstract:
            return _truncate_text(abstract, self.settings.fetch_max_chars), "abstract"
        fallback = f"{candidate.title}. Content unavailable in source metadata."
        return _truncate_text(_normalize_text(fallback), self.settings.fetch_max_chars), "fallback"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_fetch_full_text`

**定义位置** `app/tools/fetch_tool.py:207`

**函数签名**
```python
def _fetch_full_text(self, url: str) -> tuple[str, str]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`tuple[str, str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`arxiv_id = _extract_arxiv_id(url)`。
- 2. 条件分支：`if arxiv_id`，真分支 2 条语句，假分支 0 条语句。
- 3. 赋值：`fetched_html = self._fetch_html_url(url)`。
- 4. 条件分支：`if self._looks_like_full_text(fetched_html)`，真分支 1 条语句，假分支 0 条语句。
- 5. 赋值：`fetched_pdf = self._fetch_pdf_url(url)`。
- 6. 条件分支：`if self._looks_like_full_text(fetched_pdf)`，真分支 1 条语句，假分支 0 条语句。
- 7. 返回结果：`return ('', '')`。

**关键局部变量**
- `arxiv_id`、`fetched`、`fetched_html`、`fetched_pdf`、`full_url`、`pdf_url`

**代码结构要点（基于源码统计）**
- 控制结构：`if=5`、`for=2`、`while=0`、`try=0`、`return=5`。
- 主要调用：`_build_arxiv_fulltext_urls`, `_build_arxiv_pdf_urls`, `_extract_arxiv_id`, `_fetch_html_url`, `_fetch_pdf_url`, `_looks_like_full_text`, `_truncate_text`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _fetch_full_text(self, url: str) -> tuple[str, str]:
        arxiv_id = _extract_arxiv_id(url)
        if arxiv_id:
            for full_url in _build_arxiv_fulltext_urls(arxiv_id):
                fetched = self._fetch_html_url(full_url)
                if self._looks_like_full_text(fetched):
                    return _truncate_text(fetched, self.settings.fetch_max_chars), "arxiv_html"
            for pdf_url in _build_arxiv_pdf_urls(arxiv_id):
                fetched_pdf = self._fetch_pdf_url(pdf_url)
                if self._looks_like_full_text(fetched_pdf):
                    return _truncate_text(fetched_pdf, self.settings.fetch_max_chars), "arxiv_pdf"

        fetched_html = self._fetch_html_url(url)
        if self._looks_like_full_text(fetched_html):
            return _truncate_text(fetched_html, self.settings.fetch_max_chars), "html"

        fetched_pdf = self._fetch_pdf_url(url)
        if self._looks_like_full_text(fetched_pdf):
            return _truncate_text(fetched_pdf, self.settings.fetch_max_chars), "pdf"
        return "", ""
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_fetch_html_url`

**定义位置** `app/tools/fetch_tool.py:228`

**函数签名**
```python
def _fetch_html_url(self, url: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`headers = {'User-Agent': self.settings.fetch_user_agent}`。
- 2. 异常处理：try 语句（except=1，finally=no）。
- 3. 赋值：`content_type = response.headers.get('content-type', '').lower()`。
- 4. 条件分支：`if 'text/html' not in content_type and 'application/xhtml+xml' not in content_type`，真分支 1 条语句，假分支 0 条语句。
- 5. 返回结果：`return self._extract_html_text(response.text)`。

**关键局部变量**
- `content_type`、`headers`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=1`、`return=3`。
- 主要调用：`_extract_html_text`, `get`, `lower`, `raise_for_status`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _fetch_html_url(self, url: str) -> str:
        headers = {"User-Agent": self.settings.fetch_user_agent}
        try:
            response = httpx.get(
                url,
                timeout=self.settings.fetch_timeout_seconds,
                headers=headers,
                follow_redirects=True,
            )
            response.raise_for_status()
        except Exception:
            return ""

        content_type = response.headers.get("content-type", "").lower()
        if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
            return ""
        return self._extract_html_text(response.text)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_extract_html_text`

**定义位置** `app/tools/fetch_tool.py:246`

**函数签名**
```python
def _extract_html_text(self, raw_html: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `raw_html` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if self.settings.fetch_html_use_trafilatura`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return _html_to_text_fallback(raw_html)`。

**关键局部变量**
- `extracted`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=1`、`return=2`。
- 主要调用：`_html_to_text_fallback`, `_normalize_text`, `extract`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _extract_html_text(self, raw_html: str) -> str:
        if self.settings.fetch_html_use_trafilatura:
            try:
                import trafilatura  # type: ignore

                extracted = trafilatura.extract(
                    raw_html,
                    include_comments=False,
                    include_tables=False,
                    include_formatting=False,
                    no_fallback=False,
                )
                if extracted:
                    return _normalize_text(extracted)
            except Exception:
                pass
        return _html_to_text_fallback(raw_html)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_fetch_pdf_url`

**定义位置** `app/tools/fetch_tool.py:264`

**函数签名**
```python
def _fetch_pdf_url(self, url: str) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `url` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not self.settings.fetch_pdf_enabled`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`headers = {'User-Agent': self.settings.fetch_user_agent}`。
- 3. 异常处理：try 语句（except=1，finally=no）。
- 4. 赋值：`content_type = response.headers.get('content-type', '').lower()`。
- 5. 赋值：`is_pdf = 'application/pdf' in content_type or url.lower().endswith('.pdf')`。
- 6. 条件分支：`if not is_pdf`，真分支 1 条语句，假分支 0 条语句。
- 7. 赋值：`pdf_bytes = bytes(response.content or b'')`。
- 8. 条件分支：`if not pdf_bytes`，真分支 1 条语句，假分支 0 条语句。
- 9. 条件分支：`if len(pdf_bytes) > self.settings.fetch_pdf_max_bytes`，真分支 1 条语句，假分支 0 条语句。
- 10. 返回结果：`return self._extract_pdf_text(pdf_bytes)`。

**关键局部变量**
- `content_type`、`headers`、`is_pdf`、`pdf_bytes`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=0`、`while=0`、`try=1`、`return=5`。
- 主要调用：`_extract_pdf_text`, `bytes`, `endswith`, `get`, `len`, `lower`, `raise_for_status`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _fetch_pdf_url(self, url: str) -> str:
        if not self.settings.fetch_pdf_enabled:
            return ""
        headers = {"User-Agent": self.settings.fetch_user_agent}
        try:
            response = httpx.get(
                url,
                timeout=self.settings.fetch_timeout_seconds,
                headers=headers,
                follow_redirects=True,
            )
            response.raise_for_status()
        except Exception:
            return ""

        content_type = response.headers.get("content-type", "").lower()
        is_pdf = "application/pdf" in content_type or url.lower().endswith(".pdf")
        if not is_pdf:
            return ""

        pdf_bytes = bytes(response.content or b"")
        if not pdf_bytes:
            return ""
        if len(pdf_bytes) > self.settings.fetch_pdf_max_bytes:
            pdf_bytes = pdf_bytes[: self.settings.fetch_pdf_max_bytes]
        return self._extract_pdf_text(pdf_bytes)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_extract_pdf_text`

**定义位置** `app/tools/fetch_tool.py:291`

**函数签名**
```python
def _extract_pdf_text(self, pdf_bytes: bytes) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `pdf_bytes` | `bytes` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=1，finally=no）。
- 2. 异常处理：try 语句（except=1，finally=no）。
- 3. 赋值：`max_pages = max(1, self.settings.fetch_pdf_max_pages)`。
- 4. 注解赋值：`page_texts: list[str] = []`。
- 5. 循环：遍历 `enumerate(reader.pages)`，当前变量为 `(page_index, page)`。
- 6. 条件分支：`if not page_texts`，真分支 1 条语句，假分支 0 条语句。
- 7. 赋值：`structured = _build_structured_sections('\n'.join(page_texts))`。
- 8. 返回结果：`return _normalize_text(structured)`。

**关键局部变量**
- `max_pages`、`page`、`page_index`、`page_texts`、`reader`、`structured`、`text`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=3`、`return=4`。
- 主要调用：`BytesIO`, `PdfReader`, `_build_structured_sections`, `_normalize_text`, `append`, `enumerate`, `extract_text`, `join`, `max`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _extract_pdf_text(self, pdf_bytes: bytes) -> str:
        try:
            from pypdf import PdfReader  # type: ignore
        except Exception:
            return ""

        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
        except Exception:
            return ""

        max_pages = max(1, self.settings.fetch_pdf_max_pages)
        page_texts: list[str] = []
        for page_index, page in enumerate(reader.pages):
            if page_index >= max_pages:
                break
            try:
                text = page.extract_text() or ""
            except Exception:
                continue
            if text.strip():
                page_texts.append(text)

        if not page_texts:
            return ""
        structured = _build_structured_sections("\n".join(page_texts))
        return _normalize_text(structured)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_looks_like_full_text`

**定义位置** `app/tools/fetch_tool.py:319`

**函数签名**
```python
def _looks_like_full_text(self, text: str) -> bool
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized = _normalize_text(text)`。
- 2. 条件分支：`if not normalized`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if len(normalized) >= self.settings.fetch_min_fulltext_chars`，真分支 1 条语句，假分支 0 条语句。
- 4. 赋值：`lower = normalized.lower()`。
- 5. 赋值：`marker_hits = sum((marker in lower for marker in ('introduction', 'method', 'results', 'conclusion', 'references')))`。
- 6. 返回结果：`return len(normalized) >= max(800, self.settings.fetch_min_fulltext_chars // 2) and marker_hits >= 2`。

**关键局部变量**
- `lower`、`marker_hits`、`normalized`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_normalize_text`, `len`, `lower`, `max`, `sum`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _looks_like_full_text(self, text: str) -> bool:
        normalized = _normalize_text(text)
        if not normalized:
            return False

        if len(normalized) >= self.settings.fetch_min_fulltext_chars:
            return True

        lower = normalized.lower()
        marker_hits = sum(
            marker in lower
            for marker in ("introduction", "method", "results", "conclusion", "references")
        )
        return len(normalized) >= max(800, self.settings.fetch_min_fulltext_chars // 2) and marker_hits >= 2
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`_ARXIV_ID_PATTERN = re.compile('(?:https?://)?(?:www\\.)?arxiv\\.org/(?:abs|pdf)/(?P<id>\\d{4}\\.\\d{4,5}(?:v\\d+)?)', flags=re.IGNORECASE)`。
- 2. 赋值：`_TAG_PATTERN = re.compile('(?is)<[^>]+>')`。
- 3. 赋值：`_COMMENT_PATTERN = re.compile('(?is)<!--.*?-->')`。
- 4. 赋值：`_SCRIPT_STYLE_PATTERN = re.compile('(?is)<(script|style|noscript).*?>.*?</\\1>')`。
- 5. 赋值：`_PLACEHOLDER_HOSTS = {'example.org', 'www.example.org', 'example.com', 'www.example.com', 'localhost', '127.0.0.1'}`。
- 6. 赋值：`_EN_SECTION_HEADINGS = {'abstract', 'introduction', 'background', 'related work', 'method', 'methods', 'experiments', 'results', 'discussion', 'conclusion', 'li...`。
- 7. 赋值：`_ZH_SECTION_HEADINGS = {'摘要', '引言', '背景', '相关工作', '方法', '实验', '结果', '讨论', '结论', '局限性', '参考文献'}`。

**模块级源码片段**
```python
import hashlib
import html
import io
import re
from urllib.parse import urlparse

import httpx

from app.core.config import get_settings
from app.schemas.generate import FetchedDocument, ReferenceCandidate

_ARXIV_ID_PATTERN = re.compile(
    r"(?:https?://)?(?:www\.)?arxiv\.org/(?:abs|pdf)/(?P<id>\d{4}\.\d{4,5}(?:v\d+)?)",
    flags=re.IGNORECASE,
)
_TAG_PATTERN = re.compile(r"(?is)<[^>]+>")
_COMMENT_PATTERN = re.compile(r"(?is)<!--.*?-->")
_SCRIPT_STYLE_PATTERN = re.compile(r"(?is)<(script|style|noscript).*?>.*?</\1>")
_PLACEHOLDER_HOSTS = {
    "example.org",
    "www.example.org",
    "example.com",
    "www.example.com",
    "localhost",
    "127.0.0.1",
}
_EN_SECTION_HEADINGS = {
    "abstract",
    "introduction",
    "background",
    "related work",
    "method",
    "methods",
    "experiments",
    "results",
    "discussion",
    "conclusion",
    "limitations",
    "references",
}
_ZH_SECTION_HEADINGS = {
    "摘要",
    "引言",
    "背景",
    "相关工作",
... # 省略 267 行 ...

        if not page_texts:
            return ""
        structured = _build_structured_sections("\n".join(page_texts))
        return _normalize_text(structured)

    def _looks_like_full_text(self, text: str) -> bool:
        normalized = _normalize_text(text)
        if not normalized:
            return False

        if len(normalized) >= self.settings.fetch_min_fulltext_chars:
            return True

        lower = normalized.lower()
        marker_hits = sum(
            marker in lower
            for marker in ("introduction", "method", "results", "conclusion", "references")
        )
        return len(normalized) >= max(800, self.settings.fetch_min_fulltext_chars // 2) and marker_hits >= 2
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/tools/providers/__init__.py`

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
- 1. 执行表达式：`'Search providers for literature retrieval.'`。

**模块级源码片段**
```python
"""Search providers for literature retrieval."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/tools/providers/arxiv_provider.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `html`
- `datetime -> datetime`
- `xml.etree -> ElementTree`
- `httpx`
- `app.core.config -> get_settings`
- `app.schemas.generate -> ReferenceCandidate`
- `app.tools.search_utils -> score_document`

**结构概览**
- 顶层函数数量：`2`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_safe_text`

**定义位置** `app/tools/providers/arxiv_provider.py:14`

**函数签名**
```python
def _safe_text(element: ET.Element | None) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `element` | `ET.Element | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if element is None or element.text is None`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return html.unescape(element.text.strip())`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`strip`, `unescape`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _safe_text(element: ET.Element | None) -> str:
    if element is None or element.text is None:
        return ""
    return html.unescape(element.text.strip())
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `_extract_year`

**定义位置** `app/tools/providers/arxiv_provider.py:20`

**函数签名**
```python
def _extract_year(published_text: str) -> int | None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `published_text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`int | None`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not published_text`，真分支 1 条语句，假分支 0 条语句。
- 2. 异常处理：try 语句（except=1，finally=no）。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=1`、`return=3`。
- 主要调用：`fromisoformat`, `replace`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _extract_year(published_text: str) -> int | None:
    if not published_text:
        return None
    try:
        return datetime.fromisoformat(published_text.replace("Z", "+00:00")).year
    except ValueError:
        return None
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `ArxivSearchProvider`

- 定义位置：`app/tools/providers/arxiv_provider.py:29`
- 方法数量：`3`

#### 方法 `__init__`

**定义位置** `app/tools/providers/arxiv_provider.py:32`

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

#### 方法 `search`

**定义位置** `app/tools/providers/arxiv_provider.py:35`

**函数签名**
```python
def search(self, query: str, depth: int) -> list[ReferenceCandidate]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `depth` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 赋值：`limit = min(max(1, depth), self.settings.arxiv_max_results_per_query)`。
- 2. 赋值：`params = {'search_query': f'all:{query}', 'start': 0, 'max_results': limit, 'sortBy': 'relevance', 'sortOrder': 'descending'}`。
- 3. 异常处理：try 语句（except=1，finally=no）。
- 4. 返回结果：`return self._parse_feed(query=query, xml_text=response.text)`。

**关键局部变量**
- `limit`、`params`、`response`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=1`、`return=2`。
- 主要调用：`_parse_feed`, `get`, `max`, `min`, `raise_for_status`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def search(self, query: str, depth: int) -> list[ReferenceCandidate]:
        limit = min(max(1, depth), self.settings.arxiv_max_results_per_query)
        params = {
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": limit,
            "sortBy": "relevance",
            "sortOrder": "descending",
        }
        try:
            response = httpx.get(
                self.settings.arxiv_base_url,
                params=params,
                timeout=self.settings.request_timeout_seconds,
            )
            response.raise_for_status()
        except Exception:
            return []

        return self._parse_feed(query=query, xml_text=response.text)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_parse_feed`

**定义位置** `app/tools/providers/arxiv_provider.py:56`

**函数签名**
```python
def _parse_feed(self, query: str, xml_text: str) -> list[ReferenceCandidate]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `xml_text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 异常处理：try 语句（except=1，finally=no）。
- 2. 注解赋值：`candidates: list[ReferenceCandidate] = []`。
- 3. 循环：遍历 `root.findall('atom:entry', ATOM_NS)`，当前变量为 `entry`。
- 4. 执行表达式：`candidates.sort(key=lambda item: (item.score, item.year or 0), reverse=True)`。
- 5. 返回结果：`return candidates`。

**关键局部变量**
- `abstract`、`candidates`、`doi`、`entry`、`published`、`root`、`title`、`url`、`year`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=1`、`return=2`。
- 主要调用：`ReferenceCandidate`, `_extract_year`, `_safe_text`, `append`, `find`, `findall`, `fromstring`, `score_document`, `sort`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _parse_feed(self, query: str, xml_text: str) -> list[ReferenceCandidate]:
        try:
            root = ET.fromstring(xml_text)
        except ET.ParseError:
            return []

        candidates: list[ReferenceCandidate] = []
        for entry in root.findall("atom:entry", ATOM_NS):
            title = _safe_text(entry.find("atom:title", ATOM_NS))
            abstract = _safe_text(entry.find("atom:summary", ATOM_NS))
            url = _safe_text(entry.find("atom:id", ATOM_NS))
            published = _safe_text(entry.find("atom:published", ATOM_NS))
            doi = _safe_text(entry.find("arxiv:doi", ATOM_NS)) or None
            year = _extract_year(published)

            if not title or not url:
                continue

            candidates.append(
                ReferenceCandidate(
                    title=title,
                    url=url,
                    doi=doi,
                    year=year,
                    source=self.name,
                    abstract=abstract,
                    score=score_document(query, title, abstract),
                    matchedQuery=query,
                )
            )
        candidates.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
        return candidates
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`ATOM_NS = {'atom': 'http://www.w3.org/2005/Atom', 'arxiv': 'http://arxiv.org/schemas/atom'}`。

**模块级源码片段**
```python
import html
from datetime import datetime
from xml.etree import ElementTree as ET

import httpx

from app.core.config import get_settings
from app.schemas.generate import ReferenceCandidate
from app.tools.search_utils import score_document

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def _safe_text(element: ET.Element | None) -> str:
    if element is None or element.text is None:
        return ""
    return html.unescape(element.text.strip())


def _extract_year(published_text: str) -> int | None:
    if not published_text:
        return None
    try:
        return datetime.fromisoformat(published_text.replace("Z", "+00:00")).year
    except ValueError:
        return None


class ArxivSearchProvider:
    name = "arxiv"

    def __init__(self) -> None:
        self.settings = get_settings()

    def search(self, query: str, depth: int) -> list[ReferenceCandidate]:
        limit = min(max(1, depth), self.settings.arxiv_max_results_per_query)
        params = {
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": limit,
            "sortBy": "relevance",
            "sortOrder": "descending",
        }
        try:
            response = httpx.get(
... # 省略 23 行 ...
            year = _extract_year(published)

            if not title or not url:
                continue

            candidates.append(
                ReferenceCandidate(
                    title=title,
                    url=url,
                    doi=doi,
                    year=year,
                    source=self.name,
                    abstract=abstract,
                    score=score_document(query, title, abstract),
                    matchedQuery=query,
                )
            )
        candidates.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
        return candidates

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/tools/providers/base.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `typing -> Protocol`
- `app.schemas.generate -> ReferenceCandidate`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`1`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `SearchProvider`

- 定义位置：`app/tools/providers/base.py:6`
- 方法数量：`1`

#### 方法 `search`

**定义位置** `app/tools/providers/base.py:9`

**函数签名**
```python
def search(self, query: str, depth: int) -> list[ReferenceCandidate]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。
- 源码 docstring：Return candidate papers for one query.

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `depth` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`'Return candidate papers for one query.'`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def search(self, query: str, depth: int) -> list[ReferenceCandidate]:
        """Return candidate papers for one query."""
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

### 文件 `app/tools/providers/mock_provider.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `app.data.mock_corpus -> MOCK_PAPERS`
- `app.schemas.generate -> ReferenceCandidate`
- `app.tools.search_utils -> score_document`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`1`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `MockSearchProvider`

- 定义位置：`app/tools/providers/mock_provider.py:6`
- 方法数量：`1`

#### 方法 `search`

**定义位置** `app/tools/providers/mock_provider.py:9`

**函数签名**
```python
def search(self, query: str, depth: int) -> list[ReferenceCandidate]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `query` | `str` | `-` | 单条检索查询语句。 |
| `depth` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`scored: list[ReferenceCandidate] = []`。
- 2. 循环：遍历 `MOCK_PAPERS`，当前变量为 `row`。
- 3. 执行表达式：`scored.sort(key=lambda item: (item.score, item.year or 0), reverse=True)`。
- 4. 返回结果：`return scored[:max(1, depth)]`。

**关键局部变量**
- `row`、`score`、`scored`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ReferenceCandidate`, `append`, `get`, `max`, `score_document`, `sort`, `str`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def search(self, query: str, depth: int) -> list[ReferenceCandidate]:
        scored: list[ReferenceCandidate] = []
        for row in MOCK_PAPERS:
            score = score_document(query, str(row["title"]), str(row["abstract"]))
            if score <= 0:
                continue
            scored.append(
                ReferenceCandidate(
                    title=str(row["title"]),
                    url=str(row["url"]),
                    doi=row.get("doi"),
                    year=row.get("year"),
                    source=str(row.get("source", self.name)),
                    abstract=str(row.get("abstract", "")),
                    score=score,
                    matchedQuery=query,
                )
            )

        scored.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
        return scored[: max(1, depth)]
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

### 文件 `app/tools/registry.py`

**文件用途**
工具注册执行框架，承担 trace 和 metrics。

**关键依赖导入（节选）**
- `collections.abc -> Callable`
- `dataclasses -> dataclass`
- `time -> perf_counter`
- `typing -> Any`
- `app.tools.contract -> ToolContract, ToolPlanStep`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`4`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `ToolExecutionRecord`

- 定义位置：`app/tools/registry.py:10`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `ToolExecutionError`

- 定义位置：`app/tools/registry.py:21`
- 方法数量：`1`

#### 方法 `__init__`

**定义位置** `app/tools/registry.py:22`

**函数签名**
```python
def __init__(self, message: str, record: ToolExecutionRecord) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `message` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `record` | `ToolExecutionRecord` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`super().__init__(message)`。
- 2. 赋值：`self.record = record`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`__init__`, `super`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self, message: str, record: ToolExecutionRecord) -> None:
        super().__init__(message)
        self.record = record
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 类 `ToolMetric`

- 定义位置：`app/tools/registry.py:28`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `ToolRegistry`

- 定义位置：`app/tools/registry.py:35`
- docstring：Registry v2 with contract validation, declarative scheduling, and metrics.
- 方法数量：`12`

#### 方法 `__init__`

**定义位置** `app/tools/registry.py:38`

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
- 1. 注解赋值：`self._tools: dict[str, Callable[..., Any]] = {}`。
- 2. 注解赋值：`self._contracts: dict[str, ToolContract] = {}`。
- 3. 注解赋值：`self._metrics: dict[str, ToolMetric] = {}`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self) -> None:
        self._tools: dict[str, Callable[..., Any]] = {}
        self._contracts: dict[str, ToolContract] = {}
        self._metrics: dict[str, ToolMetric] = {}
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `register`

**定义位置** `app/tools/registry.py:43`

**函数签名**
```python
def register(self, name: str, handler: Callable[..., Any], contract: ToolContract | None = None) -> None
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `handler` | `Callable[..., Any]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `contract` | `ToolContract | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`self._tools[name] = handler`。
- 2. 赋值：`self._contracts[name] = contract or ToolContract(name=name)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ToolContract`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def register(
        self,
        name: str,
        handler: Callable[..., Any],
        contract: ToolContract | None = None,
    ) -> None:
        self._tools[name] = handler
        self._contracts[name] = contract or ToolContract(name=name)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `register_contract`

**定义位置** `app/tools/registry.py:52`

**函数签名**
```python
def register_contract(self, contract: ToolContract, handler: Callable[..., Any]) -> None
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `contract` | `ToolContract` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `handler` | `Callable[..., Any]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 执行表达式：`self.register(name=contract.name, handler=handler, contract=contract)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`register`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def register_contract(self, contract: ToolContract, handler: Callable[..., Any]) -> None:
        self.register(name=contract.name, handler=handler, contract=contract)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `list_contracts`

**定义位置** `app/tools/registry.py:55`

**函数签名**
```python
def list_contracts(self) -> list[ToolContract]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`list[ToolContract]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return [self._contracts[name] for name in sorted(self._contracts.keys())]`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`keys`, `sorted`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def list_contracts(self) -> list[ToolContract]:
        return [self._contracts[name] for name in sorted(self._contracts.keys())]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `execute`

**定义位置** `app/tools/registry.py:58`

**函数签名**
```python
def execute(self, name: str, *, step: str, input_summary: str | None, state: dict[str, int | float | str | bool] | None, kwargs: dict[str, Any], output_summarizer: Callable[[Any], str] | None = None) -> tuple[Any, ToolExecutionRecord]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `step` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `input_summary` | `str | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `state` | `dict[str, int | float | str | bool] | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `kwargs` | `dict[str, Any]` | `-` | 可变关键字参数集合。 |
| `output_summarizer` | `Callable[[Any], str] | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`tuple[Any, ToolExecutionRecord]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if name not in self._tools`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`contract = self._contracts.get(name, ToolContract(name=name))`。
- 3. 执行表达式：`self._validate_contract_inputs(contract, kwargs)`。
- 4. 赋值：`start = perf_counter()`。
- 5. 异常处理：try 语句（except=1，finally=no）。

**关键局部变量**
- `contract`、`duration_ms`、`output_summary`、`record`、`result`、`start`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=1`、`return=1`。
- 主要调用：`ToolContract`, `ToolExecutionError`, `ToolExecutionRecord`, `ValueError`, `_record_metric`, `_render_output_summary`, `_validate_contract_inputs`, `get`, `int`, `perf_counter`, `str`。
- 可能抛出异常（源码中显式 `raise`）：`ToolExecutionError`, `ValueError`。

**源码片段（真实代码）**
```python
    def execute(
        self,
        name: str,
        *,
        step: str,
        input_summary: str | None,
        state: dict[str, int | float | str | bool] | None,
        kwargs: dict[str, Any],
        output_summarizer: Callable[[Any], str] | None = None,
    ) -> tuple[Any, ToolExecutionRecord]:
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' is not registered.")
        contract = self._contracts.get(name, ToolContract(name=name))
        self._validate_contract_inputs(contract, kwargs)

        start = perf_counter()
        try:
            result = self._tools[name](**kwargs)
            output_summary = self._render_output_summary(result, output_summarizer)
            duration_ms = int((perf_counter() - start) * 1000)
            record = ToolExecutionRecord(
                step=step,
                tool=name,
                status="success",
                duration_ms=duration_ms,
                input_summary=input_summary,
                output_summary=output_summary,
                state=state,
            )
            self._record_metric(name=name, success=True, duration_ms=duration_ms)
            return result, record
        except Exception as exc:
            duration_ms = int((perf_counter() - start) * 1000)
            record = ToolExecutionRecord(
                step=step,
                tool=name,
                status="failed",
                duration_ms=duration_ms,
                input_summary=input_summary,
                error=str(exc),
                state=state,
            )
            self._record_metric(name=name, success=False, duration_ms=duration_ms)
            raise ToolExecutionError(f"Tool '{name}' execution failed.", record) from exc
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `run_plan`

**定义位置** `app/tools/registry.py:103`

**函数签名**
```python
def run_plan(self, plan: list[ToolPlanStep], *, context: dict[str, Any] | None = None) -> tuple[dict[str, Any], list[ToolExecutionRecord]]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `plan` | `list[ToolPlanStep]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `context` | `dict[str, Any] | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`tuple[dict[str, Any], list[ToolExecutionRecord]]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`runtime: dict[str, Any] = dict(context or {})`。
- 2. 注解赋值：`records: list[ToolExecutionRecord] = []`。
- 3. 循环：遍历 `plan`，当前变量为 `step`。
- 4. 返回结果：`return (runtime, records)`。

**关键局部变量**
- `input_summary`、`kwargs`、`output_key`、`record`、`records`、`result`、`runtime`、`state`、`step`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=1`、`return=1`。
- 主要调用：`append`, `callable`, `dict`, `execute`, `input_summary`, `kwargs`, `state`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def run_plan(
        self,
        plan: list[ToolPlanStep],
        *,
        context: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any], list[ToolExecutionRecord]]:
        runtime: dict[str, Any] = dict(context or {})
        records: list[ToolExecutionRecord] = []

        for step in plan:
            kwargs = step.kwargs(runtime) if callable(step.kwargs) else dict(step.kwargs)
            input_summary = (
                step.input_summary(runtime)
                if callable(step.input_summary)
                else step.input_summary
            )
            state = step.state(runtime) if callable(step.state) else step.state

            try:
                result, record = self.execute(
                    step.tool,
                    step=step.step,
                    input_summary=input_summary,
                    state=state,
                    kwargs=kwargs,
                    output_summarizer=step.output_summarizer,
                )
                output_key = step.output_key or step.id
                runtime[output_key] = result
                records.append(record)
            except ToolExecutionError as exc:
                records.append(exc.record)
                if not step.continue_on_error:
                    raise
                output_key = step.output_key or step.id
                runtime[output_key] = None
                runtime[f"{step.id}.error"] = exc.record.error

        return runtime, records
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `snapshot_metrics`

**定义位置** `app/tools/registry.py:143`

**函数签名**
```python
def snapshot_metrics(self) -> dict[str, dict[str, int | float]]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`dict[str, dict[str, int | float]]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`metrics: dict[str, dict[str, int | float]] = {}`。
- 2. 循环：遍历 `sorted(self._metrics.keys())`，当前变量为 `name`。
- 3. 返回结果：`return metrics`。

**关键局部变量**
- `avg_latency`、`error_ratio`、`hit_ratio`、`item`、`metrics`、`name`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`keys`, `round`, `sorted`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def snapshot_metrics(self) -> dict[str, dict[str, int | float]]:
        metrics: dict[str, dict[str, int | float]] = {}
        for name in sorted(self._metrics.keys()):
            item = self._metrics[name]
            avg_latency = round(item.total_duration_ms / item.calls, 2) if item.calls else 0.0
            hit_ratio = round(item.success / item.calls, 4) if item.calls else 0.0
            error_ratio = round(item.failure / item.calls, 4) if item.calls else 0.0
            metrics[name] = {
                "calls": item.calls,
                "success": item.success,
                "failure": item.failure,
                "avgLatencyMs": avg_latency,
                "hitRatio": hit_ratio,
                "errorRatio": error_ratio,
            }
        return metrics
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `reset_metrics`

**定义位置** `app/tools/registry.py:160`

**函数签名**
```python
def reset_metrics(self) -> None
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
- 1. 执行表达式：`self._metrics.clear()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`clear`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def reset_metrics(self) -> None:
        self._metrics.clear()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_render_output_summary`

**定义位置** `app/tools/registry.py:164`

**函数签名**
```python
def _render_output_summary(result: Any, output_summarizer: Callable[[Any], str] | None) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `result` | `Any` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `output_summarizer` | `Callable[[Any], str] | None` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if output_summarizer is not None`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return ToolRegistry._default_output_summary(result)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=1`、`return=2`。
- 主要调用：`_default_output_summary`, `output_summarizer`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _render_output_summary(
        result: Any, output_summarizer: Callable[[Any], str] | None
    ) -> str:
        if output_summarizer is not None:
            try:
                return output_summarizer(result)
            except Exception:
                pass
        return ToolRegistry._default_output_summary(result)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_default_output_summary`

**定义位置** `app/tools/registry.py:175`

**函数签名**
```python
def _default_output_summary(result: Any) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `result` | `Any` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if result is None`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if isinstance(result, str)`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if isinstance(result, list)`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if isinstance(result, dict)`，真分支 1 条语句，假分支 0 条语句。
- 5. 返回结果：`return f'Output type: {type(result).__name__}.'`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=0`、`while=0`、`try=0`、`return=5`。
- 主要调用：`isinstance`, `len`, `type`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _default_output_summary(result: Any) -> str:
        if result is None:
            return "No output."
        if isinstance(result, str):
            return f"Text output ({len(result)} chars)."
        if isinstance(result, list):
            return f"List output ({len(result)} items)."
        if isinstance(result, dict):
            return f"Dict output ({len(result)} keys)."
        return f"Output type: {type(result).__name__}."
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_validate_contract_inputs`

**定义位置** `app/tools/registry.py:187`

**函数签名**
```python
def _validate_contract_inputs(contract: ToolContract, kwargs: dict[str, Any]) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `contract` | `ToolContract` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `kwargs` | `dict[str, Any]` | `-` | 可变关键字参数集合。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not contract.input_keys`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`missing = [key for key in contract.input_keys if key not in kwargs]`。
- 3. 条件分支：`if missing`，真分支 1 条语句，假分支 0 条语句。

**关键局部变量**
- `missing`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ValueError`, `join`。
- 可能抛出异常（源码中显式 `raise`）：`ValueError`。

**源码片段（真实代码）**
```python
    def _validate_contract_inputs(contract: ToolContract, kwargs: dict[str, Any]) -> None:
        if not contract.input_keys:
            return
        missing = [key for key in contract.input_keys if key not in kwargs]
        if missing:
            raise ValueError(
                f"Tool '{contract.name}' missing required inputs: {', '.join(missing)}"
            )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_record_metric`

**定义位置** `app/tools/registry.py:196`

**函数签名**
```python
def _record_metric(self, *, name: str, success: bool, duration_ms: int) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `name` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `success` | `bool` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `duration_ms` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`metric = self._metrics.get(name)`。
- 2. 条件分支：`if metric is None`，真分支 2 条语句，假分支 0 条语句。
- 3. 累加/更新：`metric.calls (Add)= 1`。
- 4. 累加/更新：`metric.total_duration_ms (Add)= max(0, duration_ms)`。
- 5. 条件分支：`if success`，真分支 1 条语句，假分支 1 条语句。

**关键局部变量**
- `metric`、`metric.calls`、`metric.failure`、`metric.success`、`metric.total_duration_ms`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`ToolMetric`, `get`, `max`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _record_metric(self, *, name: str, success: bool, duration_ms: int) -> None:
        metric = self._metrics.get(name)
        if metric is None:
            metric = ToolMetric()
            self._metrics[name] = metric
        metric.calls += 1
        metric.total_duration_ms += max(0, duration_ms)
        if success:
            metric.success += 1
        else:
            metric.failure += 1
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

### 文件 `app/tools/search_tool.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `app.core.config -> get_settings`
- `app.schemas.generate -> ReferenceCandidate`
- `app.tools.providers.arxiv_provider -> ArxivSearchProvider`
- `app.tools.providers.base -> SearchProvider`
- `app.tools.providers.mock_provider -> MockSearchProvider`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`1`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `SearchTool`

- 定义位置：`app/tools/search_tool.py:8`
- docstring：Provider-based search tool with fallback support.
- 方法数量：`8`

#### 方法 `__init__`

**定义位置** `app/tools/search_tool.py:11`

**函数签名**
```python
def __init__(self, providers: list[SearchProvider] | None = None) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `providers` | `list[SearchProvider] | None` | `None` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`self.settings = get_settings()`。
- 2. 赋值：`self.providers = providers or self._build_default_providers()`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`_build_default_providers`, `get_settings`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def __init__(self, providers: list[SearchProvider] | None = None) -> None:
        self.settings = get_settings()
        self.providers = providers or self._build_default_providers()
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_build_default_providers`

**定义位置** `app/tools/search_tool.py:15`

**函数签名**
```python
def _build_default_providers(self) -> list[SearchProvider]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`list[SearchProvider]`。

**执行流程（按源码顺序）**
- 1. 赋值：`mode = self.settings.search_mode.strip().lower()`。
- 2. 注解赋值：`providers: list[SearchProvider] = []`。
- 3. 条件分支：`if mode in {'arxiv', 'hybrid'}`，真分支 1 条语句，假分支 0 条语句。
- 4. 条件分支：`if mode in {'mock', 'hybrid'}`，真分支 1 条语句，假分支 0 条语句。
- 5. 条件分支：`if not providers`，真分支 1 条语句，假分支 0 条语句。
- 6. 返回结果：`return providers`。

**关键局部变量**
- `mode`、`providers`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ArxivSearchProvider`, `MockSearchProvider`, `append`, `lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _build_default_providers(self) -> list[SearchProvider]:
        mode = self.settings.search_mode.strip().lower()
        providers: list[SearchProvider] = []

        if mode in {"arxiv", "hybrid"}:
            providers.append(ArxivSearchProvider())
        if mode in {"mock", "hybrid"}:
            providers.append(MockSearchProvider())

        if not providers:
            providers.append(MockSearchProvider())
        return providers
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_normalize_url`

**定义位置** `app/tools/search_tool.py:29`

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
- 3. 返回结果：`return normalized.rstrip('/')`。

**关键局部变量**
- `normalized`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`lower`, `rstrip`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _normalize_url(url: str) -> str:
        normalized = url.strip().lower()
        if not normalized:
            return ""
        return normalized.rstrip("/")
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_candidate_key`

**定义位置** `app/tools/search_tool.py:35`

**函数签名**
```python
def _candidate_key(self, item: ReferenceCandidate) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `item` | `ReferenceCandidate` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if item.doi`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`normalized_url = self._normalize_url(item.url)`。
- 3. 条件分支：`if normalized_url`，真分支 1 条语句，假分支 0 条语句。
- 4. 赋值：`normalized_title = ''.join((ch for ch in item.title.lower().strip() if ch.isalnum()))`。
- 5. 返回结果：`return f'title:{normalized_title}'`。

**关键局部变量**
- `normalized_title`、`normalized_url`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_normalize_url`, `isalnum`, `join`, `lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _candidate_key(self, item: ReferenceCandidate) -> str:
        if item.doi:
            return f"doi:{item.doi.strip().lower()}"
        normalized_url = self._normalize_url(item.url)
        if normalized_url:
            return f"url:{normalized_url}"
        normalized_title = "".join(ch for ch in item.title.lower().strip() if ch.isalnum())
        return f"title:{normalized_title}"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_prefer_candidate`

**定义位置** `app/tools/search_tool.py:45`

**函数签名**
```python
def _prefer_candidate(current: ReferenceCandidate, incoming: ReferenceCandidate) -> bool
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `current` | `ReferenceCandidate` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `incoming` | `ReferenceCandidate` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if current.source == 'mock' and incoming.source != 'mock'`，真分支 1 条语句，假分支 0 条语句。
- 2. 条件分支：`if current.source != 'mock' and incoming.source == 'mock'`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if incoming.score != current.score`，真分支 1 条语句，假分支 0 条语句。
- 4. 返回结果：`return (incoming.year or 0) > (current.year or 0)`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=0`、`while=0`、`try=0`、`return=4`。
- 主要调用：当前函数内部没有明显的外部函数调用。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _prefer_candidate(current: ReferenceCandidate, incoming: ReferenceCandidate) -> bool:
        # In hybrid mode, prefer real sources over mock when they collide on the same paper key.
        if current.source == "mock" and incoming.source != "mock":
            return True
        if current.source != "mock" and incoming.source == "mock":
            return False
        if incoming.score != current.score:
            return incoming.score > current.score
        return (incoming.year or 0) > (current.year or 0)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_dedup_candidates`

**定义位置** `app/tools/search_tool.py:55`

**函数签名**
```python
def _dedup_candidates(self, items: list[ReferenceCandidate]) -> list[ReferenceCandidate]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `items` | `list[ReferenceCandidate]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`merged: dict[str, ReferenceCandidate] = {}`。
- 2. 循环：遍历 `items`，当前变量为 `item`。
- 3. 返回结果：`return list(merged.values())`。

**关键局部变量**
- `existed`、`item`、`key`、`merged`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`_candidate_key`, `_prefer_candidate`, `get`, `list`, `values`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _dedup_candidates(self, items: list[ReferenceCandidate]) -> list[ReferenceCandidate]:
        merged: dict[str, ReferenceCandidate] = {}
        for item in items:
            key = self._candidate_key(item)
            existed = merged.get(key)
            if existed is None or self._prefer_candidate(existed, item):
                merged[key] = item
        return list(merged.values())
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_split_providers`

**定义位置** `app/tools/search_tool.py:64`

**函数签名**
```python
def _split_providers(self) -> tuple[list[SearchProvider], list[SearchProvider]]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |

**返回值说明**
- 函数声明返回类型：`tuple[list[SearchProvider], list[SearchProvider]]`。

**执行流程（按源码顺序）**
- 1. 赋值：`mode = self.settings.search_mode.strip().lower()`。
- 2. 条件分支：`if mode == 'hybrid'`，真分支 4 条语句，假分支 0 条语句。
- 3. 赋值：`primary = list(self.providers)`。
- 4. 注解赋值：`fallback: list[SearchProvider] = []`。
- 5. 条件分支：`if mode == 'arxiv'`，真分支 1 条语句，假分支 0 条语句。
- 6. 返回结果：`return (primary, fallback)`。

**关键局部变量**
- `fallback`、`mode`、`primary`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`MockSearchProvider`, `list`, `lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _split_providers(self) -> tuple[list[SearchProvider], list[SearchProvider]]:
        mode = self.settings.search_mode.strip().lower()
        if mode == "hybrid":
            primary = [provider for provider in self.providers if provider.name != "mock"]
            fallback = [provider for provider in self.providers if provider.name == "mock"]
            if not primary:
                primary = list(self.providers)
                fallback = []
            return primary, fallback

        primary = list(self.providers)
        fallback: list[SearchProvider] = []
        if mode == "arxiv":
            fallback = [MockSearchProvider()]
        return primary, fallback
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `search`

**定义位置** `app/tools/search_tool.py:80`

**函数签名**
```python
def search(self, queries: list[str], depth: int) -> list[ReferenceCandidate]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `queries` | `list[str]` | `-` | 多条检索查询集合。 |
| `depth` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceCandidate]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`collected: list[ReferenceCandidate] = []`。
- 2. 赋值：`per_query_limit = max(1, depth)`。
- 3. 赋值：`(primary_providers, fallback_providers) = self._split_providers()`。
- 4. 循环：遍历 `queries`，当前变量为 `query`。
- 5. 返回结果：`return collected`。

**关键局部变量**
- `collected`、`fallback_providers`、`fallback_results`、`missing`、`per_provider_depth`、`per_query_limit`、`primary_providers`、`provider`、`provider_results`、`query`、`query_results`、`strong_results`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=3`、`while=0`、`try=2`、`return=1`。
- 主要调用：`_dedup_candidates`, `_split_providers`, `extend`, `len`, `max`, `search`, `sort`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def search(self, queries: list[str], depth: int) -> list[ReferenceCandidate]:
        collected: list[ReferenceCandidate] = []
        per_query_limit = max(1, depth)
        primary_providers, fallback_providers = self._split_providers()

        for query in queries:
            query_results: list[ReferenceCandidate] = []
            if primary_providers:
                per_provider_depth = max(1, per_query_limit // max(1, len(primary_providers)))
            else:
                per_provider_depth = per_query_limit

            for provider in primary_providers:
                try:
                    provider_results = provider.search(query=query, depth=per_provider_depth)
                except Exception:
                    provider_results = []
                query_results.extend(provider_results)

            query_results = self._dedup_candidates(query_results)

            if (
                len(query_results) < per_query_limit
                and self.settings.search_fallback_to_mock
                and fallback_providers
            ):
                missing = per_query_limit - len(query_results)
                for provider in fallback_providers:
                    if missing <= 0:
                        break
                    try:
                        fallback_results = provider.search(query=query, depth=missing)
                    except Exception:
                        fallback_results = []
                    query_results = self._dedup_candidates(query_results + fallback_results)
                    missing = per_query_limit - len(query_results)

            strong_results = [
                item for item in query_results if item.score >= self.settings.search_min_score
            ]
            if strong_results:
                query_results = strong_results

            query_results.sort(key=lambda item: (item.score, item.year or 0), reverse=True)
            collected.extend(query_results[:per_query_limit])

        return collected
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

### 文件 `app/tools/search_utils.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `re`

**结构概览**
- 顶层函数数量：`7`，顶层类数量：`0`。

**顶层函数逐个讲解**
#### 函数 `extract_tokens`

**定义位置** `app/tools/search_utils.py:104`

**函数签名**
```python
def extract_tokens(text: str) -> list[str]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`tokens = re.findall('[a-zA-Z][a-zA-Z0-9\\-]{2,}|[\\u4e00-\\u9fff]{2,}', text.lower())`。
- 2. 返回结果：`return list(dict.fromkeys(tokens))`。

**关键局部变量**
- `tokens`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`findall`, `fromkeys`, `list`, `lower`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def extract_tokens(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9\-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())
    return list(dict.fromkeys(tokens))
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `expand_query`

**定义位置** `app/tools/search_utils.py:109`

**函数签名**
```python
def expand_query(query: str) -> str
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `query` | `str` | `-` | 单条检索查询语句。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in query]`。
- 2. 条件分支：`if not hints`，真分支 1 条语句，假分支 0 条语句。
- 3. 返回结果：`return f"{query} {' '.join(hints)}"`。

**关键局部变量**
- `hints`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`items`, `join`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def expand_query(query: str) -> str:
    hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in query]
    if not hints:
        return query
    return f"{query} {' '.join(hints)}"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `score_document`

**定义位置** `app/tools/search_utils.py:116`

**函数签名**
```python
def score_document(query: str, title: str, abstract: str) -> float
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `query` | `str` | `-` | 单条检索查询语句。 |
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `abstract` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`float`。

**执行流程（按源码顺序）**
- 1. 赋值：`expanded = expand_query(query)`。
- 2. 赋值：`tokens = extract_tokens(expanded)`。
- 3. 赋值：`blob = f'{title} {abstract}'.lower()`。
- 4. 赋值：`score = 0.0`。
- 5. 赋值：`matched = 0`。
- 6. 循环：遍历 `tokens`，当前变量为 `token`。
- 7. 条件分支：`if tokens`，真分支 1 条语句，假分支 0 条语句。
- 8. 条件分支：`if title.lower() in expanded.lower() or expanded.lower() in title.lower()`，真分支 1 条语句，假分支 0 条语句。
- 9. 返回结果：`return round(score, 4)`。

**关键局部变量**
- `blob`、`expanded`、`matched`、`score`、`token`、`tokens`

**代码结构要点（基于源码统计）**
- 控制结构：`if=3`、`for=1`、`while=0`、`try=0`、`return=1`。
- 主要调用：`expand_query`, `extract_tokens`, `len`, `lower`, `round`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def score_document(query: str, title: str, abstract: str) -> float:
    expanded = expand_query(query)
    tokens = extract_tokens(expanded)
    blob = f"{title} {abstract}".lower()

    score = 0.0
    matched = 0
    for token in tokens:
        if token in blob:
            matched += 1
            score += 0.25 if token in LOW_WEIGHT_TOKENS else 1.0

    if tokens:
        score += (matched / len(tokens)) * 1.5

    if title.lower() in expanded.lower() or expanded.lower() in title.lower():
        score += 2.0
    return round(score, 4)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `build_topic_anchors`

**定义位置** `app/tools/search_utils.py:136`

**函数签名**
```python
def build_topic_anchors(topic: str) -> list[str]
```

**作用说明**
构建器函数：把输入组装成中间对象。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |

**返回值说明**
- 函数声明返回类型：`list[str]`。

**执行流程（按源码顺序）**
- 1. 赋值：`normalized = topic.lower().strip()`。
- 2. 条件分支：`if not normalized`，真分支 1 条语句，假分支 0 条语句。
- 3. 注解赋值：`anchors: list[str] = []`。
- 4. 循环：遍历 `ZH_TO_EN_HINTS.items()`，当前变量为 `(zh, en)`。
- 5. 执行表达式：`anchors.extend(extract_tokens(normalized))`。
- 6. 赋值：`anchors = [anchor for anchor in anchors if anchor not in LOW_WEIGHT_TOKENS and len(anchor) >= 3]`。
- 7. 返回结果：`return list(dict.fromkeys(anchors))`。

**关键局部变量**
- `anchors`、`en`、`normalized`、`zh`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=2`。
- 主要调用：`append`, `extend`, `extract_tokens`, `fromkeys`, `items`, `len`, `list`, `lower`, `split`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def build_topic_anchors(topic: str) -> list[str]:
    normalized = topic.lower().strip()
    if not normalized:
        return []

    anchors: list[str] = []
    for zh, en in ZH_TO_EN_HINTS.items():
        if zh in topic:
            anchors.append(zh.lower())
            anchors.append(en.lower())
            anchors.extend(en.lower().split())

    # Also keep English tokens from topic itself.
    anchors.extend(extract_tokens(normalized))
    # Remove noisy generic tokens.
    anchors = [anchor for anchor in anchors if anchor not in LOW_WEIGHT_TOKENS and len(anchor) >= 3]
    return list(dict.fromkeys(anchors))
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `matches_topic_anchors`

**定义位置** `app/tools/search_utils.py:155`

**函数签名**
```python
def matches_topic_anchors(topic: str, title: str, abstract: str) -> bool
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `abstract` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 赋值：`anchors = build_topic_anchors(topic)`。
- 2. 条件分支：`if not anchors`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`blob = f'{title} {abstract}'.lower()`。
- 4. 返回结果：`return any((anchor in blob for anchor in anchors))`。

**关键局部变量**
- `anchors`、`blob`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`any`, `build_topic_anchors`, `lower`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def matches_topic_anchors(topic: str, title: str, abstract: str) -> bool:
    anchors = build_topic_anchors(topic)
    if not anchors:
        return True
    blob = f"{title} {abstract}".lower()
    return any(anchor in blob for anchor in anchors)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `infer_topic_domain`

**定义位置** `app/tools/search_utils.py:163`

**函数签名**
```python
def infer_topic_domain(topic: str) -> str
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 赋值：`lowered = topic.lower()`。
- 2. 条件分支：`if any((token in topic for token in MEDICAL_TOPIC_HINTS_ZH))`，真分支 1 条语句，假分支 0 条语句。
- 3. 条件分支：`if any((token in lowered for token in MEDICAL_TOPIC_HINTS_EN))`，真分支 1 条语句，假分支 0 条语句。
- 4. 返回结果：`return 'general'`。

**关键局部变量**
- `lowered`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`any`, `lower`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def infer_topic_domain(topic: str) -> str:
    lowered = topic.lower()
    if any(token in topic for token in MEDICAL_TOPIC_HINTS_ZH):
        return "medical"
    if any(token in lowered for token in MEDICAL_TOPIC_HINTS_EN):
        return "medical"
    return "general"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 函数 `matches_domain_constraint`

**定义位置** `app/tools/search_utils.py:172`

**函数签名**
```python
def matches_domain_constraint(topic: str, title: str, abstract: str) -> bool
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `title` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `abstract` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 赋值：`domain = infer_topic_domain(topic)`。
- 2. 条件分支：`if domain != 'medical'`，真分支 1 条语句，假分支 0 条语句。
- 3. 赋值：`blob = f'{title} {abstract}'.lower()`。
- 4. 返回结果：`return any((anchor in blob for anchor in MEDICAL_CONTENT_ANCHORS))`。

**关键局部变量**
- `blob`、`domain`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`any`, `infer_topic_domain`, `lower`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def matches_domain_constraint(topic: str, title: str, abstract: str) -> bool:
    domain = infer_topic_domain(topic)
    if domain != "medical":
        return True
    blob = f"{title} {abstract}".lower()
    return any(anchor in blob for anchor in MEDICAL_CONTENT_ANCHORS)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 赋值：`ZH_TO_EN_HINTS = {'大语言模型': 'large language model', '医疗': 'medical', '诊断': 'diagnosis', '决策系统': 'decision system', '临床': 'clinical', '综述': 'review', '幻觉': ...`。
- 2. 赋值：`LOW_WEIGHT_TOKENS = {'review', 'survey', 'benchmark', 'challenges', 'challenge', 'trend', 'analysis', 'overview', '综述', '方法', '对比', '挑战', '展望'}`。
- 3. 赋值：`MEDICAL_TOPIC_HINTS_ZH = {'医疗', '医学', '临床', '诊断', '患者', '医院', '疾病', '病理', '影像', '放射'}`。
- 4. 赋值：`MEDICAL_TOPIC_HINTS_EN = {'medical', 'medicine', 'clinical', 'diagnosis', 'diagnostic', 'healthcare', 'hospital', 'patient', 'disease', 'radiology', 'pathology', ...`。
- 5. 赋值：`MEDICAL_CONTENT_ANCHORS = {'medical', 'medicine', 'clinical', 'diagnosis', 'diagnostic', 'healthcare', 'hospital', 'patient', 'patients', 'disease', 'radiology', '...`。

**模块级源码片段**
```python
import re

ZH_TO_EN_HINTS = {
    "大语言模型": "large language model",
    "医疗": "medical",
    "诊断": "diagnosis",
    "决策系统": "decision system",
    "临床": "clinical",
    "综述": "review",
    "幻觉": "hallucination",
    "风险": "risk",
    "缓解": "mitigation",
    "放射科": "radiology",
    "报告生成": "report generation",
    "提示工程": "prompt engineering",
    "证据约束": "evidence grounded",
    "问答": "qa",
    "可靠性": "reliability",
    "检索增强": "retrieval augmented generation",
    "碳中和": "carbon neutral",
    "新能源": "new energy",
    "政策": "policy",
    "架构": "architecture",
    "实践边界": "practical limits",
    "多模态": "multimodal",
    "机器人": "robotics",
    "量子计算": "quantum computing",
    "密码学": "cryptography",
}

LOW_WEIGHT_TOKENS = {
    "review",
    "survey",
    "benchmark",
    "challenges",
    "challenge",
    "trend",
    "analysis",
    "overview",
    "综述",
    "方法",
    "对比",
    "挑战",
    "展望",
}
... # 省略 112 行 ...
        return True
    blob = f"{title} {abstract}".lower()
    return any(anchor in blob for anchor in anchors)


def infer_topic_domain(topic: str) -> str:
    lowered = topic.lower()
    if any(token in topic for token in MEDICAL_TOPIC_HINTS_ZH):
        return "medical"
    if any(token in lowered for token in MEDICAL_TOPIC_HINTS_EN):
        return "medical"
    return "general"


def matches_domain_constraint(topic: str, title: str, abstract: str) -> bool:
    domain = infer_topic_domain(topic)
    if domain != "medical":
        return True
    blob = f"{title} {abstract}".lower()
    return any(anchor in blob for anchor in MEDICAL_CONTENT_ANCHORS)
```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/tools/summarize_tool.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `app.schemas.generate -> ReferenceCandidate, ReferenceSummary`

**结构概览**
- 顶层函数数量：`1`，顶层类数量：`1`。

**顶层函数逐个讲解**
#### 函数 `_first_sentence`

**定义位置** `app/tools/summarize_tool.py:4`

**函数签名**
```python
def _first_sentence(text: str) -> str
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
- 1. 赋值：`cleaned = text.strip().replace('\n', ' ')`。
- 2. 条件分支：`if not cleaned`，真分支 1 条语句，假分支 0 条语句。
- 3. 循环：遍历 `['. ', '。', '; ', '；']`，当前变量为 `marker`。
- 4. 返回结果：`return cleaned`。

**关键局部变量**
- `cleaned`、`marker`、`parts`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=1`、`while=0`、`try=0`、`return=3`。
- 主要调用：`replace`, `split`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
def _first_sentence(text: str) -> str:
    cleaned = text.strip().replace("\n", " ")
    if not cleaned:
        return ""
    for marker in [". ", "。", "; ", "；"]:
        parts = cleaned.split(marker)
        if parts and parts[0]:
            return parts[0].strip()
    return cleaned
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

**类与方法逐个讲解**
#### 类 `SummarizeTool`

- 定义位置：`app/tools/summarize_tool.py:15`
- docstring：Rule-based summarizer for MVP baseline.
- 方法数量：`2`

#### 方法 `summarize`

**定义位置** `app/tools/summarize_tool.py:18`

**函数签名**
```python
def summarize(self, candidate: ReferenceCandidate) -> ReferenceSummary
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `candidate` | `ReferenceCandidate` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`ReferenceSummary`。

**执行流程（按源码顺序）**
- 1. 赋值：`sentence = _first_sentence(candidate.abstract)`。
- 2. 赋值：`method = sentence or 'Method details are not explicitly available in the current source.'`。
- 3. 赋值：`contribution = f"This work contributes evidence related to '{candidate.matchedQuery or 'the target topic'}'."`。
- 4. 赋值：`conclusion = 'The paper supports the current review direction and should be compared with peer methods.'`。
- 5. 赋值：`limitation = 'Findings are summarized from metadata/abstract only in Week 1 MVP.'`。
- 6. 赋值：`citation = f"{candidate.title} ({(candidate.year if candidate.year else 'n.d.')})"`。
- 7. 返回结果：`return ReferenceSummary(title=candidate.title, method=method, contribution=contribution, conclusion=conclusion, limitation=limitation, citation=...`。

**关键局部变量**
- `citation`、`conclusion`、`contribution`、`limitation`、`method`、`sentence`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ReferenceSummary`, `_first_sentence`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def summarize(self, candidate: ReferenceCandidate) -> ReferenceSummary:
        sentence = _first_sentence(candidate.abstract)
        method = sentence or "Method details are not explicitly available in the current source."
        contribution = (
            f"This work contributes evidence related to '{candidate.matchedQuery or 'the target topic'}'."
        )
        conclusion = "The paper supports the current review direction and should be compared with peer methods."
        limitation = "Findings are summarized from metadata/abstract only in Week 1 MVP."

        citation = f"{candidate.title} ({candidate.year if candidate.year else 'n.d.'})"
        return ReferenceSummary(
            title=candidate.title,
            method=method,
            contribution=contribution,
            conclusion=conclusion,
            limitation=limitation,
            citation=citation,
            url=candidate.url,
            doi=candidate.doi,
            year=candidate.year,
            source=candidate.source,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `batch_summarize`

**定义位置** `app/tools/summarize_tool.py:41`

**函数签名**
```python
def batch_summarize(self, candidates: list[ReferenceCandidate]) -> list[ReferenceSummary]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `candidates` | `list[ReferenceCandidate]` | `-` | 候选文献集合，通常来自检索结果。 |

**返回值说明**
- 函数声明返回类型：`list[ReferenceSummary]`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return [self.summarize(candidate) for candidate in candidates]`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`summarize`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def batch_summarize(self, candidates: list[ReferenceCandidate]) -> list[ReferenceSummary]:
        return [self.summarize(candidate) for candidate in candidates]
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

### 文件 `app/tools/write_tool.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- `re`
- `dataclasses -> dataclass`
- `urllib.parse -> urlparse`
- `app.core.config -> get_settings`
- `app.schemas.generate -> ClaimEvidenceLink, EvidenceItem, ReferenceSummary`

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`2`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
#### 类 `PendingClaim`

- 定义位置：`app/tools/write_tool.py:10`
- 方法数量：`0`

- 该类无显式方法。

#### 类 `WriteTool`

- 定义位置：`app/tools/write_tool.py:17`
- docstring：Compose a structured Markdown review from summaries.
- 方法数量：`15`

#### 方法 `__init__`

**定义位置** `app/tools/write_tool.py:20`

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

#### 方法 `write`

**定义位置** `app/tools/write_tool.py:23`

**函数签名**
```python
def write(self, topic: str, language: str, summaries: list[ReferenceSummary], evidence: list[EvidenceItem] | None = None) -> dict[str, object]
```

**作用说明**
业务处理函数：实现该模块中的一个具体步骤。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `language` | `str` | `-` | 语言参数（通常是 `zh` 或 `en`）。 |
| `summaries` | `list[ReferenceSummary]` | `-` | 结构化摘要集合。 |
| `evidence` | `list[EvidenceItem] | None` | `None` | 证据块集合（RAG 召回结果）。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if language == 'en'`，真分支 1 条语句，假分支 0 条语句。
- 2. 返回结果：`return self._write_zh(topic, summaries, evidence or [])`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_write_en`, `_write_zh`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def write(
        self,
        topic: str,
        language: str,
        summaries: list[ReferenceSummary],
        evidence: list[EvidenceItem] | None = None,
    ) -> dict[str, object]:
        if language == "en":
            return self._write_en(topic, summaries, evidence or [])
        return self._write_zh(topic, summaries, evidence or [])
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_normalize`

**定义位置** `app/tools/write_tool.py:35`

**函数签名**
```python
def _normalize(text: str) -> str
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
    def _normalize(text: str) -> str:
        return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", text.lower().strip())
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_tokens`

**定义位置** `app/tools/write_tool.py:39`

**函数签名**
```python
def _tokens(text: str) -> list[str]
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
- 1. 返回结果：`return re.findall('[a-zA-Z][a-zA-Z0-9\\-]{2,}|[\\u4e00-\\u9fff]{2,}', text.lower())`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`findall`, `lower`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _tokens(text: str) -> list[str]:
        return re.findall(r"[a-zA-Z][a-zA-Z0-9\-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_normalize_url`

**定义位置** `app/tools/write_tool.py:43`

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

#### 方法 `_summary_paper_key`

**定义位置** `app/tools/write_tool.py:55`

**函数签名**
```python
def _summary_paper_key(self, summary: ReferenceSummary) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `summary` | `ReferenceSummary` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if summary.doi`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`normalized_url = self._normalize_url(summary.url)`。
- 3. 条件分支：`if normalized_url`，真分支 1 条语句，假分支 0 条语句。
- 4. 返回结果：`return f'title:{self._normalize(summary.title)}'`。

**关键局部变量**
- `normalized_url`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_normalize`, `_normalize_url`, `lower`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _summary_paper_key(self, summary: ReferenceSummary) -> str:
        if summary.doi:
            return f"doi:{summary.doi.strip().lower()}"
        normalized_url = self._normalize_url(summary.url)
        if normalized_url:
            return f"url:{normalized_url}"
        return f"title:{self._normalize(summary.title)}"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_evidence_paper_key`

**定义位置** `app/tools/write_tool.py:63`

**函数签名**
```python
def _evidence_paper_key(self, item: EvidenceItem) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `item` | `EvidenceItem` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if item.doi`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`normalized_url = self._normalize_url(item.url)`。
- 3. 条件分支：`if normalized_url`，真分支 1 条语句，假分支 0 条语句。
- 4. 返回结果：`return f'title:{self._normalize(item.title)}'`。

**关键局部变量**
- `normalized_url`

**代码结构要点（基于源码统计）**
- 控制结构：`if=2`、`for=0`、`while=0`、`try=0`、`return=3`。
- 主要调用：`_normalize`, `_normalize_url`, `lower`, `str`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _evidence_paper_key(self, item: EvidenceItem) -> str:
        if item.doi:
            return f"doi:{str(item.doi).strip().lower()}"
        normalized_url = self._normalize_url(item.url)
        if normalized_url:
            return f"url:{normalized_url}"
        return f"title:{self._normalize(item.title)}"
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_is_same_paper`

**定义位置** `app/tools/write_tool.py:71`

**函数签名**
```python
def _is_same_paper(self, summary: ReferenceSummary, item: EvidenceItem) -> bool
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `summary` | `ReferenceSummary` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `item` | `EvidenceItem` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`bool`。

**执行流程（按源码顺序）**
- 1. 赋值：`summary_key = self._summary_paper_key(summary)`。
- 2. 赋值：`evidence_key = self._evidence_paper_key(item)`。
- 3. 条件分支：`if summary_key and evidence_key and (summary_key == evidence_key)`，真分支 1 条语句，假分支 0 条语句。
- 4. 返回结果：`return self._normalize(summary.title) == self._normalize(item.title)`。

**关键局部变量**
- `evidence_key`、`summary_key`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=0`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_evidence_paper_key`, `_normalize`, `_summary_paper_key`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _is_same_paper(self, summary: ReferenceSummary, item: EvidenceItem) -> bool:
        summary_key = self._summary_paper_key(summary)
        evidence_key = self._evidence_paper_key(item)
        if summary_key and evidence_key and summary_key == evidence_key:
            return True
        return self._normalize(summary.title) == self._normalize(item.title)
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_match_evidence_indices`

**定义位置** `app/tools/write_tool.py:78`

**函数签名**
```python
def _match_evidence_indices(self, summary: ReferenceSummary, evidence: list[EvidenceItem], max_per_claim: int = 2) -> list[int]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `summary` | `ReferenceSummary` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |
| `max_per_claim` | `int` | `2` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`list[int]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not evidence`，真分支 1 条语句，假分支 0 条语句。
- 2. 赋值：`title_norm = self._normalize(summary.title)`。
- 3. 赋值：`title_tokens = set(self._tokens(summary.title))`。
- 4. 注解赋值：`strong_matches: list[tuple[int, float]] = []`。
- 5. 循环：遍历 `enumerate(evidence)`，当前变量为 `(idx, item)`。
- 6. 条件分支：`if strong_matches`，真分支 2 条语句，假分支 0 条语句。
- 7. 条件分支：`if self.settings.claim_match_strict_paper`，真分支 1 条语句，假分支 0 条语句。
- 8. 注解赋值：`scored: list[tuple[int, float]] = []`。
- 9. 循环：遍历 `enumerate(evidence)`，当前变量为 `(idx, item)`。
- 10. 执行表达式：`scored.sort(key=lambda pair: pair[1], reverse=True)`。
- 11. 返回结果：`return [idx for idx, _ in scored[:max_per_claim]]`。

**关键局部变量**
- `idx`、`item`、`item_title_norm`、`item_tokens`、`overlap`、`overlap_ratio`、`score`、`scored`、`strong_matches`、`title_norm`、`title_tokens`

**代码结构要点（基于源码统计）**
- 控制结构：`if=9`、`for=2`、`while=0`、`try=0`、`return=4`。
- 主要调用：`_is_same_paper`, `_normalize`, `_tokens`, `append`, `enumerate`, `len`, `max`, `set`, `sort`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _match_evidence_indices(
        self,
        summary: ReferenceSummary,
        evidence: list[EvidenceItem],
        max_per_claim: int = 2,
    ) -> list[int]:
        if not evidence:
            return []

        title_norm = self._normalize(summary.title)
        title_tokens = set(self._tokens(summary.title))
        strong_matches: list[tuple[int, float]] = []
        for idx, item in enumerate(evidence):
            if self._is_same_paper(summary, item):
                # Exact paper match should not be blocked by retrieval score threshold.
                strong_matches.append((idx, item.score))
        if strong_matches:
            strong_matches.sort(key=lambda pair: pair[1], reverse=True)
            return [idx for idx, _ in strong_matches[:max_per_claim]]

        if self.settings.claim_match_strict_paper:
            return []

        scored: list[tuple[int, float]] = []
        for idx, item in enumerate(evidence):
            if item.score < self.settings.claim_match_min_score:
                continue
            item_title_norm = self._normalize(item.title)
            score = 0.0
            if title_norm and (title_norm == item_title_norm):
                score += 6.0
            elif title_norm and (title_norm in item_title_norm or item_title_norm in title_norm):
                score += 4.0
            item_tokens = set(self._tokens(item.title))
            overlap = len(title_tokens & item_tokens)
            overlap_ratio = (
                overlap / max(1, len(title_tokens))
                if title_tokens
                else 0.0
            )
            if overlap_ratio < self.settings.claim_match_min_token_overlap_ratio:
                continue
            score += overlap * 1.2
            score += item.score * 0.3
            if score >= self.settings.claim_match_fuzzy_min_score:
                scored.append((idx, score))
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return [idx for idx, _ in scored[:max_per_claim]]
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_build_evidence_tags`

**定义位置** `app/tools/write_tool.py:128`

**函数签名**
```python
def _build_evidence_tags(evidence_indices: list[int]) -> str
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `evidence_indices` | `list[int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`str`。

**执行流程（按源码顺序）**
- 1. 返回结果：`return ' '.join([f'[E{idx + 1}]' for idx in evidence_indices])`。

**关键局部变量**
- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`join`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _build_evidence_tags(evidence_indices: list[int]) -> str:
        return " ".join([f"[E{idx + 1}]" for idx in evidence_indices])
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_append_grounded_claim`

**定义位置** `app/tools/write_tool.py:131`

**函数签名**
```python
def _append_grounded_claim(self, *, lines: list[str], pending_claims: list[PendingClaim], section: str, claim_text: str, evidence_indices: list[int], display_index: int) -> None
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `lines` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `pending_claims` | `list[PendingClaim]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `section` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `claim_text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence_indices` | `list[int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `display_index` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`None`。

**执行流程（按源码顺序）**
- 1. 赋值：`tags = self._build_evidence_tags(evidence_indices)`。
- 2. 赋值：`claim_line = f'- [{display_index}] {claim_text} {tags}'.strip()`。
- 3. 执行表达式：`lines.append(claim_line)`。
- 4. 执行表达式：`pending_claims.append(PendingClaim(section=section, claim_text=claim_text, evidence_indices=evidence_indices, line_index=len(lines) - 1))`。

**关键局部变量**
- `claim_line`、`tags`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=0`。
- 主要调用：`PendingClaim`, `_build_evidence_tags`, `append`, `len`, `strip`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _append_grounded_claim(
        self,
        *,
        lines: list[str],
        pending_claims: list[PendingClaim],
        section: str,
        claim_text: str,
        evidence_indices: list[int],
        display_index: int,
    ) -> None:
        tags = self._build_evidence_tags(evidence_indices)
        claim_line = f"- [{display_index}] {claim_text} {tags}".strip()
        lines.append(claim_line)
        pending_claims.append(
            PendingClaim(
                section=section,
                claim_text=claim_text,
                evidence_indices=evidence_indices,
                line_index=len(lines) - 1,
            )
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_build_claim_link`

**定义位置** `app/tools/write_tool.py:153`

**函数签名**
```python
def _build_claim_link(self, *, claim_serial: int, section: str, claim_text: str, evidence_indices: list[int], evidence: list[EvidenceItem], line_number: int, span_start: int, span_end: int) -> ClaimEvidenceLink
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `claim_serial` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `section` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `claim_text` | `str` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence_indices` | `list[int]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |
| `line_number` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `span_start` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `span_end` | `int` | `-` | 普通参数，具体语义请结合调用上下文理解。 |

**返回值说明**
- 函数声明返回类型：`ClaimEvidenceLink`。

**执行流程（按源码顺序）**
- 1. 赋值：`evidence_ids = list(dict.fromkeys([evidence[idx].chunkId for idx in evidence_indices]))`。
- 2. 返回结果：`return ClaimEvidenceLink(claimId=f'C{claim_serial:03d}', section=section, claimText=claim_text, evidenceIds=evidence_ids, lineNumber=line_number...`。

**关键局部变量**
- `evidence_ids`

**代码结构要点（基于源码统计）**
- 控制结构：`if=0`、`for=0`、`while=0`、`try=0`、`return=1`。
- 主要调用：`ClaimEvidenceLink`, `fromkeys`, `list`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _build_claim_link(
        self,
        *,
        claim_serial: int,
        section: str,
        claim_text: str,
        evidence_indices: list[int],
        evidence: list[EvidenceItem],
        line_number: int,
        span_start: int,
        span_end: int,
    ) -> ClaimEvidenceLink:
        evidence_ids = list(dict.fromkeys([evidence[idx].chunkId for idx in evidence_indices]))
        return ClaimEvidenceLink(
            claimId=f"C{claim_serial:03d}",
            section=section,
            claimText=claim_text,
            evidenceIds=evidence_ids,
            lineNumber=line_number,
            spanStart=span_start,
            spanEnd=span_end,
        )
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_finalize_claim_links`

**定义位置** `app/tools/write_tool.py:176`

**函数签名**
```python
def _finalize_claim_links(self, *, lines: list[str], pending_claims: list[PendingClaim], evidence: list[EvidenceItem]) -> list[ClaimEvidenceLink]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `lines` | `list[str]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `pending_claims` | `list[PendingClaim]` | `-` | 普通参数，具体语义请结合调用上下文理解。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |

**返回值说明**
- 函数声明返回类型：`list[ClaimEvidenceLink]`。

**执行流程（按源码顺序）**
- 1. 注解赋值：`line_offsets: list[int] = []`。
- 2. 赋值：`offset = 0`。
- 3. 循环：遍历 `lines`，当前变量为 `line`。
- 4. 注解赋值：`claim_links: list[ClaimEvidenceLink] = []`。
- 5. 循环：遍历 `enumerate(pending_claims, start=1)`，当前变量为 `(claim_serial, pending)`。
- 6. 返回结果：`return claim_links`。

**关键局部变量**
- `claim_links`、`claim_serial`、`in_line_start`、`line`、`line_offsets`、`line_start`、`offset`、`pending`、`span_end`、`span_start`

**代码结构要点（基于源码统计）**
- 控制结构：`if=1`、`for=2`、`while=0`、`try=0`、`return=1`。
- 主要调用：`_build_claim_link`, `append`, `enumerate`, `find`, `len`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _finalize_claim_links(
        self,
        *,
        lines: list[str],
        pending_claims: list[PendingClaim],
        evidence: list[EvidenceItem],
    ) -> list[ClaimEvidenceLink]:
        line_offsets: list[int] = []
        offset = 0
        for line in lines:
            line_offsets.append(offset)
            offset += len(line) + 1  # +1 for '\n'

        claim_links: list[ClaimEvidenceLink] = []
        for claim_serial, pending in enumerate(pending_claims, start=1):
            line = lines[pending.line_index]
            line_start = line_offsets[pending.line_index]
            in_line_start = line.find(pending.claim_text)
            if in_line_start < 0:
                in_line_start = 0
            span_start = line_start + in_line_start
            span_end = span_start + len(pending.claim_text)
            claim_links.append(
                self._build_claim_link(
                    claim_serial=claim_serial,
                    section=pending.section,
                    claim_text=pending.claim_text,
                    evidence_indices=pending.evidence_indices,
                    evidence=evidence,
                    line_number=pending.line_index + 1,
                    span_start=span_start,
                    span_end=span_end,
                )
            )
        return claim_links
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_write_zh`

**定义位置** `app/tools/write_tool.py:212`

**函数签名**
```python
def _write_zh(self, topic: str, summaries: list[ReferenceSummary], evidence: list[EvidenceItem]) -> dict[str, object]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `summaries` | `list[ReferenceSummary]` | `-` | 结构化摘要集合。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not summaries`，真分支 2 条语句，假分支 0 条语句。
- 2. 注解赋值：`lines: list[str] = [f'# 文献综述：{topic}', '', '## 摘要', f'本综述基于 {len(summaries)} 篇候选文献进行整理，聚焦研究现状、方法对比与挑战分析。', '', '## 1. 背景与研究意义', f'{topic} 正在快速发展，研究关注点集中在方法有...`。
- 3. 注解赋值：`pending_claims: list[PendingClaim] = []`。
- 4. 赋值：`used_summaries = 0`。
- 5. 循环：遍历 `enumerate(summaries[:8], start=1)`，当前变量为 `(index, summary)`。
- 6. 条件分支：`if used_summaries == 0`，真分支 1 条语句，假分支 0 条语句。
- 7. 执行表达式：`lines.extend(['', '## 3. 主要方法与技术对比'])`。
- 8. 赋值：`used_method_claims = 0`。
- 9. 循环：遍历 `enumerate(summaries[:8], start=1)`，当前变量为 `(index, summary)`。
- 10. 条件分支：`if used_method_claims == 0`，真分支 1 条语句，假分支 0 条语句。
- 11. 执行表达式：`lines.extend(['', '## 4. 挑战与局限', '基于上述证据可见，当前工作仍面临数据偏差、评估标准不统一与跨场景泛化不足等问题。', '', '## 5. 未来展望', '后续应继续强化事实约束、跨模态融合与可追溯评估体系，以提升落地可靠性。', '',...`。
- 12. 条件分支：`if evidence`，真分支 1 条语句，假分支 1 条语句。
- 13. 执行表达式：`lines.extend(['', '## 参考文献'])`。
- 14. 循环：遍历 `enumerate(summaries, start=1)`，当前变量为 `(index, summary)`。
- 15. 赋值：`report = '\n'.join(lines)`。
- 16. 赋值：`claim_links = self._finalize_claim_links(lines=lines, pending_claims=pending_claims, evidence=evidence)`。
- 17. 赋值：`grounded_claims = len(claim_links)`。
- 18. 返回结果：`return {'report': report, 'claimEvidenceMap': [item.model_dump() for item in claim_links], 'claimsTotal': grounded_claims, 'groundedClaims': gro...`。

**关键局部变量**
- `claim_links`、`claim_text`、`doi_or_url`、`evidence_indices`、`grounded_claims`、`idx`、`index`、`item`、`lines`、`pending_claims`、`report`、`summary`、`used_method_claims`、`used_summaries`

**代码结构要点（基于源码统计）**
- 控制结构：`if=6`、`for=4`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_append_grounded_claim`, `_finalize_claim_links`, `_match_evidence_indices`, `append`, `enumerate`, `extend`, `join`, `len`, `model_dump`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _write_zh(
        self, topic: str, summaries: list[ReferenceSummary], evidence: list[EvidenceItem]
    ) -> dict[str, object]:
        if not summaries:
            report = (
                f"# 文献综述：{topic}\n\n"
                "## 摘要\n当前可用文献不足，建议缩小研究范围或补充更明确关键词。\n\n"
                "## 参考文献\n暂无。"
            )
            return {
                "report": report,
                "claimEvidenceMap": [],
                "claimsTotal": 0,
                "groundedClaims": 0,
            }

        lines: list[str] = [
            f"# 文献综述：{topic}",
            "",
            "## 摘要",
            f"本综述基于 {len(summaries)} 篇候选文献进行整理，聚焦研究现状、方法对比与挑战分析。",
            "",
            "## 1. 背景与研究意义",
            f"{topic} 正在快速发展，研究关注点集中在方法有效性、落地可靠性与可解释性。",
            "",
            "## 2. 研究现状",
        ]

        pending_claims: list[PendingClaim] = []
        used_summaries = 0

        for index, summary in enumerate(summaries[:8], start=1):
            evidence_indices = self._match_evidence_indices(summary, evidence)
            if not evidence_indices:
                continue
            claim_text = f"{summary.title}: {summary.contribution}"
            self._append_grounded_claim(
                lines=lines,
                pending_claims=pending_claims,
                section="研究现状",
                claim_text=claim_text,
                evidence_indices=evidence_indices,
                display_index=index,
            )
            used_summaries += 1
... # 省略 54 行 ...
            ]
        )

        for index, summary in enumerate(summaries, start=1):
            doi_or_url = summary.doi if summary.doi else summary.url
            lines.append(f"[{index}] {summary.citation}. {doi_or_url}")

        report = "\n".join(lines)
        claim_links = self._finalize_claim_links(
            lines=lines,
            pending_claims=pending_claims,
            evidence=evidence,
        )
        grounded_claims = len(claim_links)
        return {
            "report": report,
            "claimEvidenceMap": [item.model_dump() for item in claim_links],
            "claimsTotal": grounded_claims,
            "groundedClaims": grounded_claims,
        }
```

**初学者调试建议**
- 先在入口参数处打断点或打印入参。
- 再跟踪“主要调用”列表中的函数，逐步确认数据流。
- 若结果异常，优先检查分支条件和默认值是否符合预期。

#### 方法 `_write_en`

**定义位置** `app/tools/write_tool.py:332`

**函数签名**
```python
def _write_en(self, topic: str, summaries: list[ReferenceSummary], evidence: list[EvidenceItem]) -> dict[str, object]
```

**作用说明**
内部辅助函数：通常被同文件核心函数调用。

**参数详解**
| 参数名 | 类型注解 | 默认值 | 说明 |
|---|---|---|---|
| `self` | `-` | `-` | 类实例本身，Python 面向对象方法默认第一个参数。 |
| `topic` | `str` | `-` | 用户输入的研究主题，是检索与写作主线。 |
| `summaries` | `list[ReferenceSummary]` | `-` | 结构化摘要集合。 |
| `evidence` | `list[EvidenceItem]` | `-` | 证据块集合（RAG 召回结果）。 |

**返回值说明**
- 函数声明返回类型：`dict[str, object]`。

**执行流程（按源码顺序）**
- 1. 条件分支：`if not summaries`，真分支 2 条语句，假分支 0 条语句。
- 2. 注解赋值：`lines: list[str] = [f'# Literature Review: {topic}', '', '## Abstract', f'This review synthesizes {len(summaries)} candidate papers and highlights methods, ...`。
- 3. 注解赋值：`pending_claims: list[PendingClaim] = []`。
- 4. 循环：遍历 `enumerate(summaries[:8], start=1)`，当前变量为 `(index, summary)`。
- 5. 执行表达式：`lines.extend(['', '## 3. Methods and Technical Comparison'])`。
- 6. 循环：遍历 `enumerate(summaries[:8], start=1)`，当前变量为 `(index, summary)`。
- 7. 执行表达式：`lines.extend(['', '## 4. Challenges and Limitations', 'Based on the evidence above, key risks include data bias, benchmark inconsistency,...`。
- 8. 条件分支：`if evidence`，真分支 1 条语句，假分支 1 条语句。
- 9. 执行表达式：`lines.extend(['', '## References'])`。
- 10. 循环：遍历 `enumerate(summaries, start=1)`，当前变量为 `(index, summary)`。
- 11. 赋值：`report = '\n'.join(lines)`。
- 12. 赋值：`claim_links = self._finalize_claim_links(lines=lines, pending_claims=pending_claims, evidence=evidence)`。
- 13. 赋值：`grounded_claims = len(claim_links)`。
- 14. 返回结果：`return {'report': report, 'claimEvidenceMap': [item.model_dump() for item in claim_links], 'claimsTotal': grounded_claims, 'groundedClaims': gro...`。

**关键局部变量**
- `claim_links`、`claim_text`、`doi_or_url`、`evidence_indices`、`grounded_claims`、`idx`、`index`、`item`、`lines`、`pending_claims`、`report`、`summary`

**代码结构要点（基于源码统计）**
- 控制结构：`if=4`、`for=4`、`while=0`、`try=0`、`return=2`。
- 主要调用：`_append_grounded_claim`, `_finalize_claim_links`, `_match_evidence_indices`, `append`, `enumerate`, `extend`, `join`, `len`, `model_dump`。
- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。

**源码片段（真实代码）**
```python
    def _write_en(
        self, topic: str, summaries: list[ReferenceSummary], evidence: list[EvidenceItem]
    ) -> dict[str, object]:
        if not summaries:
            report = (
                f"# Literature Review: {topic}\n\n"
                "## Abstract\nInsufficient relevant papers were retrieved. Please refine the topic.\n\n"
                "## References\nNone."
            )
            return {
                "report": report,
                "claimEvidenceMap": [],
                "claimsTotal": 0,
                "groundedClaims": 0,
            }

        lines: list[str] = [
            f"# Literature Review: {topic}",
            "",
            "## Abstract",
            f"This review synthesizes {len(summaries)} candidate papers and highlights methods, findings, and open issues.",
            "",
            "## 1. Background and Motivation",
            "The topic is rapidly evolving, with emphasis on effectiveness, reliability, and practical deployment.",
            "",
            "## 2. Current Research Landscape",
        ]

        pending_claims: list[PendingClaim] = []

        for index, summary in enumerate(summaries[:8], start=1):
            evidence_indices = self._match_evidence_indices(summary, evidence)
            if not evidence_indices:
                continue
            claim_text = f"{summary.title}: {summary.contribution}"
            self._append_grounded_claim(
                lines=lines,
                pending_claims=pending_claims,
                section="Current Research Landscape",
                claim_text=claim_text,
                evidence_indices=evidence_indices,
                display_index=index,
            )

        lines.extend(
... # 省略 42 行 ...
                "## References",
            ]
        )
        for index, summary in enumerate(summaries, start=1):
            doi_or_url = summary.doi if summary.doi else summary.url
            lines.append(f"[{index}] {summary.citation}. {doi_or_url}")

        report = "\n".join(lines)
        claim_links = self._finalize_claim_links(
            lines=lines,
            pending_claims=pending_claims,
            evidence=evidence,
        )
        grounded_claims = len(claim_links)
        return {
            "report": report,
            "claimEvidenceMap": [item.model_dump() for item in claim_links],
            "claimsTotal": grounded_claims,
            "groundedClaims": grounded_claims,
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
