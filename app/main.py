"""FastAPI application factory and entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from app.config import Settings, get_settings
from app.database import TaskRepository
from app.routers import health, tasks


def configure_logging(log_level: str) -> None:
    """Configure structured root logging."""
    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    app_settings = settings or get_settings()
    configure_logging(app_settings.log_level)
    repo = TaskRepository(app_settings.database_path)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        application.state.repo.init_db()
        yield

    application = FastAPI(
        title=app_settings.app_name,
        version=app_settings.app_version,
        description="Production-style Task Manager REST API built with FastAPI and Docker.",
        lifespan=lifespan,
    )

    application.state.settings = app_settings
    application.state.repo = repo

    application.include_router(health.router)
    application.include_router(tasks.router)

    @application.get("/", tags=["Root"], summary="API metadata")
    def root() -> dict[str, str]:
        return {
            "app": app_settings.app_name,
            "version": app_settings.app_version,
            "docs": "/docs",
            "health": "/health",
        }

    return application


app = create_app()
