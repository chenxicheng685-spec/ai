# 第13章：Data 模块（函数级源码说明书）

## 本章目标
理解离线 mock 数据如何为开发和测试提供支撑。

## 本章覆盖文件
- `app/data/__init__.py`
- `app/data/mock_corpus.py`

## 逐文件源码讲解

### 文件 `app/data/__init__.py`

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
- 1. 执行表达式：`'Local mock corpus used for offline MVP development.'`。

**模块级源码片段**
```python
"""Local mock corpus used for offline MVP development."""

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

### 文件 `app/data/mock_corpus.py`

**文件用途**
业务模块文件，建议结合同目录文件一起阅读。

**关键依赖导入（节选）**
- 无显式导入。

**结构概览**
- 顶层函数数量：`0`，顶层类数量：`0`。

**顶层函数逐个讲解**
- 无顶层函数。

**类与方法逐个讲解**
- 无顶层类定义。

**模块级执行逻辑（非函数代码）**
- 1. 注解赋值：`MOCK_PAPERS: list[dict[str, object]] = [{'title': 'Large Language Models for Clinical Decision Support: A Review', 'url': 'https://example.org/paper/clinical-llm-review', 'doi'...`。

**模块级源码片段**
```python
MOCK_PAPERS: list[dict[str, object]] = [
    {
        "title": "Large Language Models for Clinical Decision Support: A Review",
        "url": "https://example.org/paper/clinical-llm-review",
        "doi": None,
        "year": 2024,
        "source": "mock",
        "abstract": "This survey reviews large language model applications in clinical decision support and diagnostic workflows.",
    },
    {
        "title": "Evaluating Hallucination Risks of Medical LLM Assistants",
        "url": "https://example.org/paper/medical-hallucination-risk",
        "doi": None,
        "year": 2025,
        "source": "mock",
        "abstract": "The paper studies factual consistency and hallucination mitigation strategies in medical diagnosis assistants.",
    },
    {
        "title": "Clinical NLP with Foundation Models: Benchmarks and Trends",
        "url": "https://example.org/paper/clinical-nlp-foundation-models",
        "doi": None,
        "year": 2024,
        "source": "mock",
        "abstract": "A benchmark-oriented analysis of clinical NLP tasks solved with transformer and LLM methods.",
    },
    {
        "title": "Transformer-based Models for Radiology Report Generation",
        "url": "https://example.org/paper/radiology-report-generation",
        "doi": None,
        "year": 2023,
        "source": "mock",
        "abstract": "This work compares transformer and instruction-tuned models for radiology report drafting.",
    },
    {
        "title": "Systematic Review of Multimodal LLMs in Medical Imaging",
        "url": "https://example.org/paper/multimodal-medical-imaging-llm",
        "doi": None,
        "year": 2025,
        "source": "mock",
        "abstract": "The systematic review summarizes multimodal LLM use in image-based diagnosis and triage.",
    },
    {
        "title": "Reliable Retrieval-Augmented Generation for Healthcare QA",
        "url": "https://example.org/paper/rag-healthcare-qa",
        "doi": None,
... # 省略 34 行 ...
        "abstract": "This paper studies multimodal LLM approaches for robot task decomposition and control loops.",
    },
    {
        "title": "Quantum Computing Applications in Modern Cryptography",
        "url": "https://example.org/paper/quantum-crypto-applications",
        "doi": None,
        "year": 2023,
        "source": "mock",
        "abstract": "The article reviews post-quantum transition concerns and algorithmic implications for cryptography.",
    },
    {
        "title": "A Review of Transformer Architectures and Scaling Laws",
        "url": "https://example.org/paper/transformer-scaling-laws-review",
        "doi": None,
        "year": 2024,
        "source": "mock",
        "abstract": "A high-level review of transformer design choices, scaling behavior, and practical limits.",
    },
]

```

**学习检查点**
1. 这个文件最核心的入口函数/方法是哪一个？
2. 该入口依赖了哪些关键下游调用？
3. 当输出异常时，应优先排查哪个分支或参数？

## 本章实操建议
建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。
