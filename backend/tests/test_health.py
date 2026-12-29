"""Health endpoint tests."""

from fastapi.testclient import TestClient


def test_root_health(client: TestClient) -> None:
    """Root /health returns ok."""
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"]


def test_versioned_health(client: TestClient) -> None:
    """Versioned /api/v1/health returns ok."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
