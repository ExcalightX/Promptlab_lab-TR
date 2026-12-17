import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import Settings
from app.main import create_app
from tests.conftest import make_settings


def test_security_headers_present(client: TestClient) -> None:
    headers = client.get("/api/v1/health").headers
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "DENY"
    assert headers["referrer-policy"] == "no-referrer"
    assert "default-src 'none'" in headers["content-security-policy"]
    assert "strict-transport-security" not in headers  # yalnızca üretimde


def test_hsts_enabled_in_production() -> None:
    app = create_app(make_settings(app_env="production"))
    headers = TestClient(app).get("/api/v1/health").headers
    assert "strict-transport-security" in headers


def test_api_docs_disabled_in_production() -> None:
    client = TestClient(create_app(make_settings(app_env="production")))
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404


def test_cors_blocks_unknown_origin(client: TestClient) -> None:
    response = client.get("/api/v1/health", headers={"Origin": "https://kotu.example"})
    assert "access-control-allow-origin" not in response.headers


def test_cors_allows_configured_origin(client: TestClient) -> None:
    response = client.get("/api/v1/health", headers={"Origin": "http://localhost:5173"})
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_app_refuses_to_start_without_secret_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_short_secret_key_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, secret_key="kisa")


def test_placeholder_secret_key_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, secret_key="change-me-" + "x" * 40)


def test_wildcard_cors_rejected() -> None:
    with pytest.raises(ValidationError):
        make_settings(cors_origins=["*"])
