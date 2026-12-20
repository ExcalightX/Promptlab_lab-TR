import os
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from alembic import command
from app.core.config import Settings
from app.core.security import utc_now
from app.db.session import create_session_factory
from app.main import create_app

# Yalnızca test için üretilmiş sahte değer; gerçek bir sır değildir.
TEST_SECRET = "t" * 48
BACKEND_ROOT = Path(__file__).resolve().parents[1]


def make_settings(**overrides) -> Settings:  # noqa: ANN003
    values = {"secret_key": TEST_SECRET, "app_env": "test"} | overrides
    return Settings(_env_file=None, **values)


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(make_settings()))


def _database_name(url: str) -> str:
    return urlparse(url).path.lstrip("/").split("?", 1)[0]


def alembic_config(url: str) -> Config:
    cfg = Config(str(BACKEND_ROOT / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    return cfg


def require_test_database_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.fail("TEST_DATABASE_URL tanımlı değil.")
    name = _database_name(url)
    if not name.endswith("_test"):
        pytest.fail(f"TEST_DATABASE_URL veritabanı adı _test ile bitmelidir: {name}")
    return url


class FrozenClock:
    def __init__(self, moment: datetime | None = None) -> None:
        self.moment = moment if moment is not None else utc_now()

    def __call__(self) -> datetime:
        return self.moment

    def advance(self, **delta: float) -> None:
        self.moment = self.moment + timedelta(**delta)


class CaptureMailSender:
    def __init__(self) -> None:
        self.reset_urls: list[str] = []

    def send_password_reset(self, *, reset_url: str) -> None:
        self.reset_urls.append(reset_url)


@pytest.fixture(scope="module")
def db_engine() -> Iterator[Engine]:
    url = require_test_database_url()
    engine = create_engine(url, pool_pre_ping=True, poolclass=NullPool)
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    command.upgrade(alembic_config(url), "head")
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(db_engine: Engine) -> Iterator[Session]:
    factory = create_session_factory(db_engine)
    session = factory()
    try:
        yield session
    finally:
        session.close()
