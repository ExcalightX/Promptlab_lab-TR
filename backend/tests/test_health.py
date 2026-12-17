from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_does_not_leak_internal_info(client: TestClient) -> None:
    body = client.get("/api/v1/health").json()
    assert set(body) == {"status"}


def test_unknown_route_returns_404(client: TestClient) -> None:
    assert client.get("/api/v1/yok").status_code == 404
