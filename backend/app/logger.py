import sys


from loguru import logger

from app.config import AppSettings, get_settings


def configure_logger(settings: AppSettings | None = None):
    """Configure loguru logger based on settings"""
    if settings is None:
        settings = get_settings()

    # Remove default handler
    logger.remove()

    # Add console handler
    logger.add(
        sys.stdout,
        level=settings.LOG_LEVEL,
        colorize=settings.LOG_FORMAT != "json",
        serialize=settings.LOG_FORMAT == "json",
    )

    logger.configure(
        extra={
            "env": settings.APP_ENV,
            "app_name": settings.APP_NAME,
            "app_version": settings.APP_VERSION,
        }
    )
