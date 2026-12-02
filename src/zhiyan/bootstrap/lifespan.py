import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI

logger = logging.getLogger(__name__)


@asynccontextmanager
async def application_lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.started_at = datetime.now(tz=UTC)
    logger.info("Application started")
    try:
        yield
    finally:
        logger.info("Application stopped")
