from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from slowapi.errors import RateLimitExceeded

from app.logger import logger
from app.schemas import ErrorResponse


class AppException(Exception):
    pass


class FileValidationException(AppException):
    pass


class DocumentNotFoundException(AppException):
    pass


class TokensQuotaExceeded(AppException):
    pass


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handler for FastAPI HTTP exceptions"""
    # logger.error(f"HTTP exception: {exc}. Traceback: {traceback.format_exc()}")
    logger.error(f"HTTP exception: {exc}.")

    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(message=exc.detail).model_dump(exclude_none=True),
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    details = []
    for err in exc.errors():
        details.append(
            {
                "field": ".".join(str(loc) for loc in err.get("loc", [])),
                "message": err.get("msg", "Invalid input"),
            }
        )
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(message="Validation failed", details=details).model_dump(
            exclude_none=True
        ),
    )


async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    logger.info(f"Rate limit exceeded for IP {request.client.host} Headers: {exc.headers}")
    return JSONResponse(
        status_code=429,
        content=ErrorResponse(
            message="Rate limit exceeded. Please try again later.", details=exc.detail
        ).model_dump(exclude_none=True),
        headers=exc.headers,
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handler for FastAPI HTTP exceptions"""

    return JSONResponse(
        status_code=500,
        content=ErrorResponse(message=str(exc)).model_dump(exclude_none=True),
    )


def register_exception_handlers(app: FastAPI):
    logger.debug("Registering exception handlers")
    app.add_exception_handler(Exception, general_exception_handler)

    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)
