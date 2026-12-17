"""Engine ve oturum fabrikası.

Bağlantı dizesi yalnızca Settings.database_url (DATABASE_URL) üzerinden okunur.
"""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings


def create_engine_from_settings(settings: Settings | None = None) -> Engine:
    resolved = settings if settings is not None else Settings()
    if resolved.database_url is None:
        raise RuntimeError("DATABASE_URL tanımlı değil.")
    return create_engine(resolved.database_url.get_secret_value(), pool_pre_ping=True)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )


@contextmanager
def session_scope(settings: Settings | None = None) -> Iterator[Session]:
    engine = create_engine_from_settings(settings)
    session = create_session_factory(engine)()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
        engine.dispose()
