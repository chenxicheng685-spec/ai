"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_memory_stats_endpoint
  - test_memory_recall_endpoint
"""


from fastapi.testclient import TestClient

from app.main import app


def test_memory_stats_endpoint() -> None:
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
      3. 变量赋值：response <- client.get('/memory/stats')
      4. Assert 语句
      5. 变量赋值：body <- response.json()
      6. Assert 语句
    """


    client = TestClient(app)
    response = client.get("/memory/stats")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert "enabled" in body
    assert "stats" in body
    assert "totalMemories" in body["stats"]


def test_memory_recall_endpoint() -> None:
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
      3. 变量赋值：response <- client.get('/memory/recall', params={'topic': 'medical llm diagnosis', 'language': 'en', 'namespace': 'global', 'limit': 5})
      4. Assert 语句
      5. 变量赋值：body <- response.json()
      6. Assert 语句
    """


    client = TestClient(app)
    response = client.get(
        "/memory/recall",
        params={
            "topic": "medical llm diagnosis",
            "language": "en",
            "namespace": "global",
            "limit": 5,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["topic"] == "medical llm diagnosis"
    assert "items" in body
    assert "queryHints" in body
