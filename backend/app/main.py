from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.logger import logger, configure_logger
from app.config import get_settings


settings = get_settings()
configure_logger(settings)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Setting up database")

    yield
    logger.info("Application is shutting down")


app = FastAPI(
    title="Study Notes Q&A",
    lifespan=lifespan,
)


@app.get("/")
def home():
    logger.info("Home endpoint called")
    return {"message": "Study Notes Q&A API"}
