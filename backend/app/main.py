from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.logger import logger, configure_logger
from app.config import get_settings
from app.middlewares import register_middlewares
from app.api import register_routes
from app.database import init_db, close_db

settings = get_settings()
configure_logger(settings)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Setting up database")
    await init_db()

    yield

    logger.info("Application is shutting down")
    await close_db()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

register_middlewares(app, settings)
register_routes(app, settings)


@app.get("/")
def home():
    logger.info("Home endpoint called")
    return {"message": "Study Notes Q&A API"}
