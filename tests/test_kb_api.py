"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_kb_ingest_and_stats
"""


from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.routes_kb import router
from app.core.config import get_settings


def test_kb_ingest_and_stats(monkeypatch, tmp_path) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
      - tmp_path: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：kb_path <- tmp_path / 'kb' / 'chunks.jsonl'
      3. 表达式执行：monkeypatch.setenv('KB_ENABLED', 'true')
      4. 表达式执行：monkeypatch.setenv('KB_STORAGE_PATH', str(kb_path))
      5. 表达式执行：get_settings.cache_clear()
      6. 变量赋值：app <- FastAPI()
    """


    kb_path = tmp_path / "kb" / "chunks.jsonl"
    monkeypatch.setenv("KB_ENABLED", "true")
    monkeypatch.setenv("KB_STORAGE_PATH", str(kb_path))
    get_settings.cache_clear()

    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    payload = {
        "documents": [
            {
                "title": "Clinical AI Safety Guidance",
                "content": (
                    "Clinical AI systems require robust validation. "
                    "Risk controls should include monitoring, rollback, and audit logs."
                ),
                "url": "https://example.org/clinical-ai-safety",
                "source": "external",
            }
        ]
    }
    ingest_response = client.post("/kb/ingest", json=payload)
    assert ingest_response.status_code == 200
    body = ingest_response.json()
    assert body["status"] == "success"
    assert body["ingestedDocuments"] == 1
    assert body["persistedChunks"] >= 1
    assert body["totalChunks"] >= 1

    stats_response = client.get("/kb/stats")
    assert stats_response.status_code == 200
    stats = stats_response.json()
    assert stats["status"] == "success"
    assert stats["totalChunks"] >= body["totalChunks"]
    assert stats["totalPapers"] >= 1

    get_settings.cache_clear()

