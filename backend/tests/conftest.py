import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

# Yalnızca test için üretilmiş sahte değer; gerçek bir sır değildir.
TEST_SECRET = "t" * 48


def make_settings(**overrides) -> Settings:  # noqa: ANN003
    values = {"secret_key": TEST_SECRET, "app_env": "test"} | overrides
    return Settings(_env_file=None, **values)


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(make_settings()))
