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
        format=_text_formatter,
        level=settings.LOG_LEVEL,
        colorize=settings.LOG_FORMAT != "json",
        serialize=settings.LOG_FORMAT == "json",
    )

    if settings.LOG_FORMAT == "json":
        logger.configure(
            extra={
                "env": settings.APP_ENV,
                "app_name": settings.APP_NAME,
                "app_version": settings.APP_VERSION,
            }
        )


def _text_formatter(record) -> str:
    """Formats the log message, including any extra fields dynamically."""
    base_format = (
        "<cyan>{time:YYYY-MM-DD HH:mm:ss.SSS}</cyan> | "
        "<level>{level: <8}</level> | "
        "<white>{name}</white>:<white>{function}</white>:<white>{line}</white> - <level>{message}</level>"
    )

    extra_parts = []
    if record["extra"]:
        for key, value in record["extra"].items():
            extra_parts.append(f"<white>{key}</white>=<yellow>{value}</yellow>")
        return base_format + " | " + " ".join(extra_parts) + "\n"
    else:
        return base_format + "\n"
