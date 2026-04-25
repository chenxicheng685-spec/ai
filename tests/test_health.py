from fastapi.testclient import TestClient

from app.main import app


def test_health_check() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert "application/json" in response.headers.get("content-type", "")
    assert "charset=utf-8" in response.headers.get("content-type", "").lower()
    body = response.json()
    assert body["status"] == "ok"
