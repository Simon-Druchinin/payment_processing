from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

import fastapi
import structlog
from dishka.integrations.fastapi import setup_dishka

from src.common.di import get_container, warm_up_dependencies
from src.config import AppSettings, get_settings

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator

    from dishka import AsyncContainer

logger: structlog.BoundLogger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: fastapi.FastAPI) -> AsyncGenerator[None]:
    """Lifespan context manager for the FastAPI application."""
    await warm_up_dependencies(container=app.state.dishka_container)
    await app.router._startup()  # noqa: SLF001

    yield

    await app.router._shutdown()  # noqa: SLF001
    await app.state.dishka_container.close()


def create_app(
    container: AsyncContainer | None = None,
    settings: AppSettings | None = None,
) -> fastapi.FastAPI:
    if settings is None:
        settings = get_settings()
    if container is None:
        container = get_container()

    app = fastapi.FastAPI(
        lifespan=lifespan,
    )

    setup_dishka(container=container, app=app)
    logger.info('Application initialized successfully', settings=settings.web.model_dump())
    return app
