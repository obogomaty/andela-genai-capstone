from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from slowapi.middleware import SlowAPIMiddleware

from app.config import AppSettings, get_settings
from app.services import AuthService
from .course_access_middleware import course_access


async def add_user_to_request(request: Request, call_next) -> Response:
    user_id = None
    auth_header = request.headers.get("Authorization")

    if auth_header and auth_header.startswith("Bearer "):
        try:
            token = auth_header.split(" ")[1]
            user_id = await AuthService.verify_jwt(get_settings(), token)
        except Exception:
            pass

    request.state.user_id = user_id
    response = await call_next(request)
    return response


def register_middlewares(app: FastAPI, settings: AppSettings):
    _add_cors(app, settings)
    app.middleware("http")(course_access)
    app.middleware("http")(add_user_to_request)
    app.add_middleware(SlowAPIMiddleware)


def _add_cors(app: FastAPI, settings: AppSettings):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors.ALLOW_ORIGINS,
        allow_credentials=settings.cors.ALLOW_CREDENTIALS,
        allow_methods=settings.cors.ALLOW_METHODS,
        allow_headers=settings.cors.ALLOW_HEADERS,
    )
