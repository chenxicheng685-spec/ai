"""
模块说明：
- 职责：工具层模块，提供检索、摘要、写作等可调用能力。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - extract_tokens
  - expand_query
  - score_document
  - build_topic_anchors
  - matches_topic_anchors
  - infer_topic_domain
  - matches_domain_constraint
"""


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

MEDICAL_TOPIC_HINTS_ZH = {
    "医疗",
    "医学",
    "临床",
    "诊断",
    "患者",
    "医院",
    "疾病",
    "病理",
    "影像",
    "放射",
}

MEDICAL_TOPIC_HINTS_EN = {
    "medical",
    "medicine",
    "clinical",
    "diagnosis",
    "diagnostic",
    "healthcare",
    "hospital",
    "patient",
    "disease",
    "radiology",
    "pathology",
    "biomedical",
    "pediatric",
}

MEDICAL_CONTENT_ANCHORS = {
    "medical",
    "medicine",
    "clinical",
    "diagnosis",
    "diagnostic",
    "healthcare",
    "hospital",
    "patient",
    "patients",
    "disease",
    "radiology",
    "pathology",
    "biomedical",
    "pediatric",
    "医疗",
    "医学",
    "临床",
    "诊断",
    "患者",
    "医院",
    "疾病",
    "病理",
    "影像",
    "放射",
}


def extract_tokens(text: str) -> list[str]:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Business function "extract_tokens".'
      2. 变量赋值：tokens <- re.findall('[a-zA-Z][a-zA-Z0-9\\-]{2,}|[\\u4e00-\\u9fff]{2,}', text.lower())
      3. 结果返回：return list(dict.fromkeys(tokens))
    """


    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9\-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())
    return list(dict.fromkeys(tokens))


def expand_query(query: str) -> str:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - query: str，默认=无默认值，说明：单条查询语句。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Business function "expand_query".'
      2. 变量赋值：hints <- [en for zh, en in ZH_TO_EN_HINTS.items() if zh in query]
      3. 条件判断：if not hints
      4. 结果返回：return f"{query} {' '.join(hints)}"
    """


    hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in query]
    if not hints:
        return query
    return f"{query} {' '.join(hints)}"


def score_document(query: str, title: str, abstract: str) -> float:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - query: str，默认=无默认值，说明：单条查询语句。
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
      - abstract: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：float
    - 执行步骤：
      1. 表达式执行：'Business function "score_document".'
      2. 变量赋值：expanded <- expand_query(query)
      3. 变量赋值：tokens <- extract_tokens(expanded)
      4. 变量赋值：blob <- f'{title} {abstract}'.lower()
      5. 变量赋值：score <- 0.0
      6. 变量赋值：matched <- 0
    """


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


def build_topic_anchors(topic: str) -> list[str]:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Business function "build_topic_anchors".'
      2. 变量赋值：normalized <- topic.lower().strip()
      3. 条件判断：if not normalized
      4. AnnAssign 语句
      5. 循环处理：for (zh, en) in ZH_TO_EN_HINTS.items()
      6. 表达式执行：anchors.extend(extract_tokens(normalized))
    """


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


def matches_topic_anchors(topic: str, title: str, abstract: str) -> bool:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
      - abstract: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：bool
    - 执行步骤：
      1. 表达式执行：'Business function "matches_topic_anchors".'
      2. 变量赋值：anchors <- build_topic_anchors(topic)
      3. 条件判断：if not anchors
      4. 变量赋值：blob <- f'{title} {abstract}'.lower()
      5. 结果返回：return any((anchor in blob for anchor in anchors))
    """


    anchors = build_topic_anchors(topic)
    if not anchors:
        return True
    blob = f"{title} {abstract}".lower()
    return any(anchor in blob for anchor in anchors)


def infer_topic_domain(topic: str) -> str:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Business function "infer_topic_domain".'
      2. 变量赋值：lowered <- topic.lower()
      3. 条件判断：if any((token in topic for token in MEDICAL_TOPIC_HINTS_ZH))
      4. 条件判断：if any((token in lowered for token in MEDICAL_TOPIC_HINTS_EN))
      5. 结果返回：return 'general'
    """


    lowered = topic.lower()
    if any(token in topic for token in MEDICAL_TOPIC_HINTS_ZH):
        return "medical"
    if any(token in lowered for token in MEDICAL_TOPIC_HINTS_EN):
        return "medical"
    return "general"


def matches_domain_constraint(topic: str, title: str, abstract: str) -> bool:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - topic: str，默认=无默认值，说明：用户主题输入，用于检索和写作主线。
      - title: str，默认=无默认值，说明：由调用方提供的业务参数。
      - abstract: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：bool
    - 执行步骤：
      1. 表达式执行：'Business function "matches_domain_constraint".'
      2. 变量赋值：domain <- infer_topic_domain(topic)
      3. 条件判断：if domain != 'medical'
      4. 变量赋值：blob <- f'{title} {abstract}'.lower()
      5. 结果返回：return any((anchor in blob for anchor in MEDICAL_CONTENT_ANCHORS))
    """


    domain = infer_topic_domain(topic)
    if domain != "medical":
        return True
    blob = f"{title} {abstract}".lower()
    return any(anchor in blob for anchor in MEDICAL_CONTENT_ANCHORS)
