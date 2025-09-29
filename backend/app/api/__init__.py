from fastapi import FastAPI
from prometheus_client import make_asgi_app
from app.config import AppSettings

from .v1 import auth, users, educational_levels, documents, courses, flashcards, vectorstore, chat
from . import health, config, metrics


def register_routes(app: FastAPI, settings: AppSettings):
    app.include_router(auth.router, prefix=f"{settings.API_PREFIX}/v1")
    app.include_router(users.router, prefix=f"{settings.API_PREFIX}/v1")
    app.include_router(educational_levels.router, prefix=f"{settings.API_PREFIX}/v1")
    app.include_router(documents.router, prefix=f"{settings.API_PREFIX}/v1")
    app.include_router(courses.router, prefix=f"{settings.API_PREFIX}/v1")
    app.include_router(flashcards.router, prefix=f"{settings.API_PREFIX}/v1")
    app.include_router(vectorstore.router, prefix=f"{settings.API_PREFIX}/v1")
    app.include_router(config.router, prefix=f"{settings.API_PREFIX}")
    app.include_router(health.router, prefix=f"{settings.API_PREFIX}")
    app.include_router(chat.router, prefix=f"{settings.API_PREFIX}/v1")
    app.include_router(metrics.router)

    app.mount("/metrics/", make_asgi_app())
