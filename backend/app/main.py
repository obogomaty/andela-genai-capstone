from contextlib import asynccontextmanager

from fastapi import FastAPI

# from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
# from opentelemetry import metrics, trace

from app.logger import logger, configure_logger
from app.config import get_settings
from app.middlewares import register_middlewares
from app.api import register_routes
from app.database import init_db, close_db, engine as db_engine
from app.exceptions import register_exception_handlers
from app.schemas import ErrorResponse
from app.services import ai
from app.telemetry import setup as telemetry_setup, shutdown as telemetry_shutdown
from app.utils.rate_limiting import limiter

settings = get_settings()
configure_logger(settings)

logger.debug(f"App settings: {settings}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Setting up database")
    await init_db()
    ai.init_services(settings)
    telemetry_setup(settings, app, db_engine)
    logger.info("Setting up complete")

    yield

    logger.info("Application is shutting down")
    await close_db()
    telemetry_shutdown()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url=f"{settings.API_PREFIX}/docs",
    redoc_url=f"{settings.API_PREFIX}/redoc",
    openapi_url=f"{settings.API_PREFIX}/openapi.json",
    responses={422: {"model": ErrorResponse}},
    swagger_ui_parameters={"docExpansion": "none"},
)
app.state.limiter = limiter

register_middlewares(app, settings)
register_exception_handlers(app)
register_routes(app, settings)
