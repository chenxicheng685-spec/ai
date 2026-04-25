from app.core.config import get_settings
from app.orchestrator.decision import ReactDecisionEngine


def _reset_settings_cache() -> None:
    get_settings.cache_clear()


def test_decision_engine_rule_refine(monkeypatch) -> None:
    monkeypatch.setenv("REACT_DECIDER_MODE", "rule")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        current_queries=["大语言模型在医疗诊断中的应用 综述"],
        iteration=1,
        max_iterations=2,
        target_references=8,
        current_references=3,
        deficit=5,
        top_titles=["Large Language Models for Clinical Decision Support"],
    )
    assert result.decision == "refine"
    assert result.source == "rule"
    assert len(result.refined_queries) >= 1
    _reset_settings_cache()


def test_decision_engine_auto_without_key_falls_back_to_rule(monkeypatch) -> None:
    monkeypatch.setenv("REACT_DECIDER_MODE", "auto")
    monkeypatch.setenv("QWEN_API_KEY", "")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="Multimodal LLM for robotics",
        language="en",
        current_queries=["Multimodal LLM for robotics survey"],
        iteration=1,
        max_iterations=2,
        target_references=8,
        current_references=4,
        deficit=4,
        top_titles=["Multimodal LLM for Robotics: Task Planning and Control"],
    )
    assert result.source == "rule"
    assert result.decision in {"refine", "stop"}
    _reset_settings_cache()


def test_decision_engine_qwen_mode_without_key_marks_fallback(monkeypatch) -> None:
    monkeypatch.setenv("REACT_DECIDER_MODE", "qwen")
    monkeypatch.setenv("QWEN_API_KEY", "")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        current_queries=["大语言模型在医疗诊断中的应用 综述"],
        iteration=1,
        max_iterations=2,
        target_references=10,
        current_references=10,
        deficit=0,
        top_titles=["PediatricsGPT"],
    )
    assert result.source == "rule_fallback"
    assert "missing_api_key" in result.reason
    _reset_settings_cache()
