from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import AppSettings


def register_middlewares(app: FastAPI, settings: AppSettings):
    _add_cors(app, settings)


def _add_cors(app: FastAPI, settings: AppSettings):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors.ALLOW_ORIGINS,
        allow_credentials=settings.cors.ALLOW_CREDENTIALS,
        allow_methods=settings.cors.ALLOW_METHODS,
        allow_headers=settings.cors.ALLOW_HEADERS,
    )
