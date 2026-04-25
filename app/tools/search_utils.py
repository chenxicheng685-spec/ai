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
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9\-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())
    return list(dict.fromkeys(tokens))


def expand_query(query: str) -> str:
    hints = [en for zh, en in ZH_TO_EN_HINTS.items() if zh in query]
    if not hints:
        return query
    return f"{query} {' '.join(hints)}"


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


def matches_topic_anchors(topic: str, title: str, abstract: str) -> bool:
    anchors = build_topic_anchors(topic)
    if not anchors:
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
