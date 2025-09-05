import sys

from loguru import logger


def configure_logger():
    # Remove default handler
    logger.remove()

    logger.add(
        sys.stdout,
        level="INFO",
    )

    logger.configure(extra={})


configure_logger()
