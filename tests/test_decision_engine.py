"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _reset_settings_cache
  - test_decision_engine_rule_refine_queries
  - test_decision_engine_rule_expand_depth
  - test_decision_engine_rule_rebalance_sources
  - test_decision_engine_auto_without_key_falls_back_to_rule
  - test_decision_engine_qwen_mode_without_key_marks_fallback
  - test_decision_engine_rule_evidence_strategy_degrades_when_low_quality
"""


from app.core.config import get_settings
from app.orchestrator.decision import ReactDecisionEngine


def _reset_settings_cache() -> None:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_decision_engine.py".'
      2. 表达式执行：get_settings.cache_clear()
    """


    get_settings.cache_clear()


def test_decision_engine_rule_refine_queries(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('REACT_DECIDER_MODE', 'rule')
      3. 表达式执行：_reset_settings_cache()
      4. 变量赋值：engine <- ReactDecisionEngine()
      5. 变量赋值：result <- engine.decide_next_step(topic='大语言模型在医疗诊断中的应用', language='zh', current_queries=['大语言模型在医疗诊断中的应用 综述'], iteration=1, max_iterations=2, target_references=8, current_references=5, deficit=3, top_titles=['Large Language Models for Clinical Decision Support'], current_search_depth=8, source_distribution={'arxiv': 3, 'mock': 2}, relevance_ratio=0.7, grounding_signal=0.6)
      6. Assert 语句
    """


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
        current_references=5,
        deficit=3,
        top_titles=["Large Language Models for Clinical Decision Support"],
        current_search_depth=8,
        source_distribution={"arxiv": 3, "mock": 2},
        relevance_ratio=0.7,
        grounding_signal=0.6,
    )
    assert result.decision == "refine"
    assert result.action == "refine_queries"
    assert result.source == "rule"
    assert len(result.refined_queries) >= 1
    _reset_settings_cache()


def test_decision_engine_rule_expand_depth(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('REACT_DECIDER_MODE', 'rule')
      3. 表达式执行：monkeypatch.setenv('REACT_MAX_SEARCH_DEPTH', '16')
      4. 表达式执行：monkeypatch.setenv('REACT_DEPTH_STEP', '4')
      5. 表达式执行：_reset_settings_cache()
      6. 变量赋值：engine <- ReactDecisionEngine()
    """


    monkeypatch.setenv("REACT_DECIDER_MODE", "rule")
    monkeypatch.setenv("REACT_MAX_SEARCH_DEPTH", "16")
    monkeypatch.setenv("REACT_DEPTH_STEP", "4")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="multimodal llm in medicine",
        language="en",
        current_queries=["multimodal llm in medicine review"],
        iteration=1,
        max_iterations=3,
        target_references=10,
        current_references=3,
        deficit=7,
        top_titles=["Multimodal LLMs in Medical Imaging"],
        current_search_depth=8,
        source_distribution={"arxiv": 2, "mock": 1},
        relevance_ratio=0.5,
        grounding_signal=0.4,
    )
    assert result.action == "expand_depth"
    assert result.next_search_depth == 12
    _reset_settings_cache()


def test_decision_engine_rule_rebalance_sources(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('REACT_DECIDER_MODE', 'rule')
      3. 表达式执行：monkeypatch.setenv('REACT_MOCK_SOURCE_THRESHOLD', '0.6')
      4. 表达式执行：_reset_settings_cache()
      5. 变量赋值：engine <- ReactDecisionEngine()
      6. 变量赋值：result <- engine.decide_next_step(topic='大语言模型在医疗诊断中的应用', language='zh', current_queries=['大语言模型在医疗诊断中的应用 综述'], iteration=1, max_iterations=3, target_references=8, current_references=6, deficit=2, top_titles=['Some mock title'], current_search_depth=8, source_distribution={'mock': 7, 'arxiv': 1}, relevance_ratio=0.65, grounding_signal=0.6)
    """


    monkeypatch.setenv("REACT_DECIDER_MODE", "rule")
    monkeypatch.setenv("REACT_MOCK_SOURCE_THRESHOLD", "0.6")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_next_step(
        topic="大语言模型在医疗诊断中的应用",
        language="zh",
        current_queries=["大语言模型在医疗诊断中的应用 综述"],
        iteration=1,
        max_iterations=3,
        target_references=8,
        current_references=6,
        deficit=2,
        top_titles=["Some mock title"],
        current_search_depth=8,
        source_distribution={"mock": 7, "arxiv": 1},
        relevance_ratio=0.65,
        grounding_signal=0.6,
    )
    assert result.action == "rebalance_sources"
    assert any("arxiv" in query.lower() for query in result.refined_queries)
    _reset_settings_cache()


def test_decision_engine_auto_without_key_falls_back_to_rule(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('REACT_DECIDER_MODE', 'auto')
      3. 表达式执行：monkeypatch.setenv('QWEN_API_KEY', '')
      4. 表达式执行：_reset_settings_cache()
      5. 变量赋值：engine <- ReactDecisionEngine()
      6. 变量赋值：result <- engine.decide_next_step(topic='Multimodal LLM for robotics', language='en', current_queries=['Multimodal LLM for robotics survey'], iteration=1, max_iterations=2, target_references=8, current_references=4, deficit=4, top_titles=['Multimodal LLM for Robotics: Task Planning and Control'], current_search_depth=8, source_distribution={'arxiv': 3, 'mock': 1}, relevance_ratio=0.5, grounding_signal=0.4)
    """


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
        current_search_depth=8,
        source_distribution={"arxiv": 3, "mock": 1},
        relevance_ratio=0.5,
        grounding_signal=0.4,
    )
    assert result.source == "rule"
    assert result.decision in {"refine", "stop"}
    _reset_settings_cache()


def test_decision_engine_qwen_mode_without_key_marks_fallback(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('REACT_DECIDER_MODE', 'qwen')
      3. 表达式执行：monkeypatch.setenv('QWEN_API_KEY', '')
      4. 表达式执行：_reset_settings_cache()
      5. 变量赋值：engine <- ReactDecisionEngine()
      6. 变量赋值：result <- engine.decide_next_step(topic='大语言模型在医疗诊断中的应用', language='zh', current_queries=['大语言模型在医疗诊断中的应用 综述'], iteration=1, max_iterations=2, target_references=10, current_references=10, deficit=0, top_titles=['PediatricsGPT'], current_search_depth=8, source_distribution={'arxiv': 5, 'mock': 5}, relevance_ratio=0.9, grounding_signal=0.9)
    """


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
        current_search_depth=8,
        source_distribution={"arxiv": 5, "mock": 5},
        relevance_ratio=0.9,
        grounding_signal=0.9,
    )
    assert result.source == "rule_fallback"
    assert "missing_api_key" in result.reason
    _reset_settings_cache()


def test_decision_engine_rule_evidence_strategy_degrades_when_low_quality(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 表达式执行：monkeypatch.setenv('REACT_DECIDER_MODE', 'rule')
      3. 表达式执行：monkeypatch.setenv('REACT_EVIDENCE_LOW_SCORE_THRESHOLD', '0.3')
      4. 表达式执行：_reset_settings_cache()
      5. 变量赋值：engine <- ReactDecisionEngine()
      6. 变量赋值：result <- engine.decide_evidence_strategy(topic='medical llm diagnosis', query='medical llm diagnosis', iteration=1, retrieval_mode='hybrid', lexical_count=6, vector_count=6, merged_count=6, avg_score=0.15, source_distribution={'mock': 4, 'arxiv': 2}, relevance_ratio=0.3)
    """


    monkeypatch.setenv("REACT_DECIDER_MODE", "rule")
    monkeypatch.setenv("REACT_EVIDENCE_LOW_SCORE_THRESHOLD", "0.3")
    _reset_settings_cache()

    engine = ReactDecisionEngine()
    result = engine.decide_evidence_strategy(
        topic="medical llm diagnosis",
        query="medical llm diagnosis",
        iteration=1,
        retrieval_mode="hybrid",
        lexical_count=6,
        vector_count=6,
        merged_count=6,
        avg_score=0.15,
        source_distribution={"mock": 4, "arxiv": 2},
        relevance_ratio=0.3,
    )
    assert result.action == "degrade_to_lexical"
    assert result.source == "rule"
    _reset_settings_cache()
