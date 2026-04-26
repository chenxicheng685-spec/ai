"""
模块说明：
- 职责：数据样本或离线语料模块，提供开发与测试使用的数据。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - 无显式顶层入口。
"""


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
        "year": 2024,
        "source": "mock",
        "abstract": "It proposes a retrieval-augmented architecture to reduce fabricated evidence in healthcare QA.",
    },
    {
        "title": "Prompt Engineering Patterns for Evidence-grounded AI Writing",
        "url": "https://example.org/paper/prompt-evidence-grounded-writing",
        "doi": None,
        "year": 2023,
        "source": "mock",
        "abstract": "The study presents prompt templates for citation-aware synthesis and constrained generation.",
    },
    {
        "title": "A Survey on LLM-based Diagnostic Decision Systems",
        "url": "https://example.org/paper/llm-diagnostic-decision-survey",
        "doi": None,
        "year": 2025,
        "source": "mock",
        "abstract": "A broad survey of diagnosis-focused systems built with large language models and tool use.",
    },
    {
        "title": "Carbon Neutral Policy Impact on New Energy Industry: A Review",
        "url": "https://example.org/paper/carbon-neutral-new-energy-review",
        "doi": None,
        "year": 2024,
        "source": "mock",
        "abstract": "The review analyzes policy effects on investment, adoption, and technology pathways in new energy.",
    },
    {
        "title": "Multimodal LLM for Robotics: Task Planning and Control",
        "url": "https://example.org/paper/multimodal-llm-robotics",
        "doi": None,
        "year": 2025,
        "source": "mock",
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

