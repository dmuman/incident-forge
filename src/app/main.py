from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from app.api.routes import health, incidents
from app.config import get_settings
from app.infrastructure.db.session import create_engine, create_session_factory
from app.logging import configure_logging

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    configure_logging(log_level=settings.log_level, app_env=settings.app_env)
    # store engine and session_factory on app.state
    engine = create_engine(database_url=settings.database_url)
    app.state.engine = engine
    app.state.session_factory = create_session_factory(engine=engine)
    logger.info("app_started")
    try:
        yield
    finally:
        await engine.dispose()
        logger.info("app_stopped")


def create_app() -> FastAPI:
    app = FastAPI(title="IncidentForge", lifespan=lifespan)
    app.include_router(health.router)
    app.include_router(incidents.router)
    return app


app = create_app()
