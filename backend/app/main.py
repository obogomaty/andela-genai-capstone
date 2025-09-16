from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.logger import logger, configure_logger
from app.config import get_settings
from app.middlewares import register_middlewares
from app.api import register_routes
from app.database import init_db, close_db
from app.exceptions import register_exception_handlers
from app.schemas import ErrorResponse
from app.services import ai

settings = get_settings()
configure_logger(settings)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Setting up database")
    await init_db()
    ai.init_services(settings)

    yield

    logger.info("Application is shutting down")
    await close_db()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    responses={422: {"model": ErrorResponse}},
)

register_exception_handlers(app)
register_middlewares(app, settings)
register_routes(app, settings)
