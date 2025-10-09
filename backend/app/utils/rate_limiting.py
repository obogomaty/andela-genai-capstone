from functools import wraps
from typing import Callable

from fastapi import Request
from slowapi import Limiter

from app.config import get_settings

limiter = Limiter(key_func=lambda request: _get_user_key(request))


def _get_user_key(request: Request) -> str:
    if hasattr(request.state, "user_id") and request.state.user_id:
        return f"user:{request.state.user_id}"
    return f"ip:{request.client.host}"


def conditional_limiter(limit: str):
    """
    Apply rate limiting only if ENABLE_RATE_LIMITING is True.
    Usage: @conditional_limiter("10/minute")
    """

    def decorator(func: Callable) -> Callable:
        settings = get_settings()
        if not settings.ENABLE_RATE_LIMITING:
            return func

        @wraps(func)
        async def wrapper(*args, **kwargs):
            request = None
            if args and isinstance(args[0], Request):
                request = args[0]
            elif "request" in kwargs:
                request = kwargs["request"]

            if request is None:
                raise ValueError("Request object not found in function arguments")

            return await limiter.limit(limit)(func)(*args, **kwargs)

        return wrapper

    return decorator
