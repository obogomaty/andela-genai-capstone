from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import AppSettings


def register_middlewares(app: FastAPI, settings: AppSettings):
    _add_cors(app, settings)


def _add_cors(app: FastAPI, settings: AppSettings):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_WHITELIST,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
