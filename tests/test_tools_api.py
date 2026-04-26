"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_tools_metrics_after_generate_and_reset
"""


from fastapi.testclient import TestClient

from app.main import app


def test_tools_metrics_after_generate_and_reset() -> None:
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
      2. 变量赋值：client <- TestClient(app)
      3. 变量赋值：reset_response <- client.post('/tools/metrics/reset')
      4. Assert 语句
      5. Assert 语句
      6. 变量赋值：payload <- {'taskId': 'task-tools-metrics-001', 'topic': '大语言模型在医疗诊断中的应用', 'language': 'zh', 'maxReferences': 10, 'searchDepth': 8}
    """


    client = TestClient(app)

    reset_response = client.post("/tools/metrics/reset")
    assert reset_response.status_code == 200
    assert reset_response.json()["status"] == "success"

    payload = {
        "taskId": "task-tools-metrics-001",
        "topic": "大语言模型在医疗诊断中的应用",
        "language": "zh",
        "maxReferences": 10,
        "searchDepth": 8,
    }
    response = client.post("/generate", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    metrics_response = client.get("/tools/metrics")
    assert metrics_response.status_code == 200
    body = metrics_response.json()
    assert body["status"] == "success"
    assert "metrics" in body
    assert body["metrics"]["plan_queries"]["calls"] >= 1
    assert body["metrics"]["search_literature"]["calls"] >= 1

