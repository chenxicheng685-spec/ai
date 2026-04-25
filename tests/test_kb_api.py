from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.routes_kb import router
from app.core.config import get_settings


def test_kb_ingest_and_stats(monkeypatch, tmp_path) -> None:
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

