import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import admin_test, auth, dashboard, evaluation, health, learning, library, me
from app.core.config import Settings
from app.core.security import utc_now
from app.core.security_headers import SecurityHeadersMiddleware
from app.db.session import create_engine_from_settings, create_session_factory
from app.services.account_rights import run_deletion_worker
from app.services.ai_provider import providers_for
from app.services.mail import mail_sender_for_env

logger = logging.getLogger("promptlab")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        factory = app.state.session_factory
        worker = (
            asyncio.create_task(run_deletion_worker(factory))
            if factory is not None and settings.app_env != "test"
            else None
        )
        try:
            yield
        finally:
            if worker is not None:
                worker.cancel()
                with suppress(asyncio.CancelledError):
                    await worker
            engine = app.state.engine
            if engine is not None:
                engine.dispose()

    app = FastAPI(
        title="promptlab_TR API",
        version="0.1.0",
        lifespan=lifespan,
        # Üretimde API belgesi ve şema uçları kapalıdır.
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None,
        openapi_url=None if settings.is_production else "/openapi.json",
    )
    app.state.settings = settings
    app.state.clock = utc_now
    app.state.ai_providers = providers_for(settings)
    app.state.mail_sender = mail_sender_for_env(settings.app_env)
    app.state.engine = None
    app.state.session_factory = None
    if settings.database_url is not None:
        engine = create_engine_from_settings(settings)
        app.state.engine = engine
        app.state.session_factory = create_session_factory(engine)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
    app.add_middleware(SecurityHeadersMiddleware, hsts=settings.is_production)

    app.include_router(health.router, prefix="/api/v1")
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(me.router, prefix="/api/v1")
    app.include_router(dashboard.router, prefix="/api/v1")
    app.include_router(evaluation.router, prefix="/api/v1")
    app.include_router(library.router, prefix="/api/v1")
    app.include_router(learning.router, prefix="/api/v1")
    app.include_router(learning.management, prefix="/api/v1")

    if settings.app_env == "test":
        app.include_router(admin_test.router, prefix="/api/v1")

    return app


def get_app() -> FastAPI:
    return create_app()
