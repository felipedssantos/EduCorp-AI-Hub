from fastapi.testclient import TestClient

from educorp.main import create_app


def test_health_returns_ok() -> None:
    client = TestClient(create_app())
    response = client.get("/health")
    body: dict[str, str] = response.json()

    assert response.status_code == 200
    assert body["status"] == "ok"
    assert "env" in body
