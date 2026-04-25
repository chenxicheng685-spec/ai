from app.tools.search_utils import matches_domain_constraint, matches_topic_anchors, score_document


def test_matches_topic_anchors_filters_unrelated_topic() -> None:
    topic = "大语言模型在医疗诊断中的应用"
    related = matches_topic_anchors(
        topic=topic,
        title="Large Language Models for Clinical Decision Support: A Review",
        abstract="This survey reviews large language model applications in clinical decision support and diagnostic workflows.",
    )
    unrelated = matches_topic_anchors(
        topic=topic,
        title="Carbon Neutral Policy Impact on New Energy Industry: A Review",
        abstract="The review analyzes policy effects on investment, adoption, and technology pathways in new energy.",
    )
    assert related is True
    assert unrelated is False


def test_score_document_penalizes_generic_review_terms() -> None:
    query = "大语言模型在医疗诊断中的应用 综述"
    related_score = score_document(
        query=query,
        title="Large Language Models for Clinical Decision Support: A Review",
        abstract="This survey reviews large language model applications in clinical decision support and diagnostic workflows.",
    )
    unrelated_score = score_document(
        query=query,
        title="Carbon Neutral Policy Impact on New Energy Industry: A Review",
        abstract="The review analyzes policy effects on investment and adoption in new energy.",
    )
    assert related_score > unrelated_score


def test_domain_constraint_filters_non_medical_paper_for_medical_topic() -> None:
    topic = "大语言模型在医疗诊断中的应用"
    keep = matches_domain_constraint(
        topic=topic,
        title="Large Language Models for Clinical Decision Support: A Review",
        abstract="This survey reviews large language model applications in clinical decision support and diagnostic workflows.",
    )
    drop = matches_domain_constraint(
        topic=topic,
        title="A Survey of AIOps in the Era of Large Language Models",
        abstract="Application of LLMs in IT operations automation and observability.",
    )
    assert keep is True
    assert drop is False
