"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_load_retrieval_dataset
  - test_evaluate_retrieval_case_metrics
  - test_run_retrieval_eval_suite_writes_report
"""


import json
from pathlib import Path

from app.eval.retrieval_eval_suite import (
    RetrievalEvalCase,
    evaluate_retrieval_case,
    load_retrieval_dataset,
    run_retrieval_eval_suite,
)


def test_load_retrieval_dataset() -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：dataset <- load_retrieval_dataset('data/eval/retrieval_cases.json')
      3. Assert 语句
      4. Assert 语句
      5. Assert 语句
    """


    dataset = load_retrieval_dataset("data/eval/retrieval_cases.json")
    assert dataset.version
    assert len(dataset.documents) >= 5
    assert len(dataset.cases) >= 5


def test_evaluate_retrieval_case_metrics() -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：case <- RetrievalEvalCase(id='ret-unit-001', query='medical diagnosis llm', relevantPaperIds=['p1', 'p3'], kValues=[1, 3, 5], minRecallAtMaxK=0.5, minMrrAtMaxK=0.3, minNdcgAtMaxK=0.4)
      3. 变量赋值：result <- evaluate_retrieval_case(case=case, ranked_papers=['p2', 'p3', 'p1', 'p4'], evidence_count=4)
      4. Assert 语句
      5. Assert 语句
      6. 变量赋值：metrics_at_3 <- result.metrics.metrics_at_k['3']
    """


    case = RetrievalEvalCase(
        id="ret-unit-001",
        query="medical diagnosis llm",
        relevantPaperIds=["p1", "p3"],
        kValues=[1, 3, 5],
        minRecallAtMaxK=0.5,
        minMrrAtMaxK=0.3,
        minNdcgAtMaxK=0.4,
    )

    result = evaluate_retrieval_case(
        case=case,
        ranked_papers=["p2", "p3", "p1", "p4"],
        evidence_count=4,
    )

    assert result.passed is True
    assert result.metrics is not None
    metrics_at_3 = result.metrics.metrics_at_k["3"]
    assert metrics_at_3["hit"] is True
    assert metrics_at_3["recall"] == 1.0
    assert metrics_at_3["mrr"] == 0.5
    assert float(metrics_at_3["ndcg"]) > 0.6


def test_run_retrieval_eval_suite_writes_report(tmp_path: Path) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - tmp_path: Path，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：dataset_path <- tmp_path / 'retrieval_dataset.json'
      3. 表达式执行：dataset_path.write_text(json.dumps({'version': 'test', 'description': 'retrieval smoke', 'documents': [{'paperId': 'p_rel', 'title': 'Medical diagnosis with LLM', 'content': 'Medical diagnosis support with large language models and clinical workflow evidence.'}, {'paperId': 'p_noise', 'title': 'Noise topic', 'content': 'Unrelated text about astrophysics and telescope optics.'}], 'cases': [{'id': 'ret-smoke-001', 'query': 'clinical diagnosis support llm', 'relevantPaperIds': ['p_rel'], 'kValues': [1, 3], 'minRecallAtMaxK': 1.0, 'minMrrAtMaxK': 0.5, 'minNdcgAtMaxK': 0.5}]}, ensure_ascii=False), encoding='utf-8')
      4. 变量赋值：output_path <- tmp_path / 'retrieval_report.json'
      5. 变量赋值：report <- run_retrieval_eval_suite(dataset_path=dataset_path, output_path=output_path, deterministic=True, max_cases=1)
      6. Assert 语句
    """


    dataset_path = tmp_path / "retrieval_dataset.json"
    dataset_path.write_text(
        json.dumps(
            {
                "version": "test",
                "description": "retrieval smoke",
                "documents": [
                    {
                        "paperId": "p_rel",
                        "title": "Medical diagnosis with LLM",
                        "content": (
                            "Medical diagnosis support with large language models and "
                            "clinical workflow evidence."
                        ),
                    },
                    {
                        "paperId": "p_noise",
                        "title": "Noise topic",
                        "content": "Unrelated text about astrophysics and telescope optics.",
                    },
                ],
                "cases": [
                    {
                        "id": "ret-smoke-001",
                        "query": "clinical diagnosis support llm",
                        "relevantPaperIds": ["p_rel"],
                        "kValues": [1, 3],
                        "minRecallAtMaxK": 1.0,
                        "minMrrAtMaxK": 0.5,
                        "minNdcgAtMaxK": 0.5,
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    output_path = tmp_path / "retrieval_report.json"
    report = run_retrieval_eval_suite(
        dataset_path=dataset_path,
        output_path=output_path,
        deterministic=True,
        max_cases=1,
    )

    assert output_path.exists()
    assert report["summary"]["totalCases"] == 1
    assert report["summary"]["failedCases"] == 0
    assert report["chunksCount"] >= 1
