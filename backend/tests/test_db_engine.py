import pytest

from app.db.session import create_engine_from_settings
from tests.conftest import make_settings


def test_engine_requires_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    settings = make_settings()
    assert settings.database_url is None
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        create_engine_from_settings(settings)
