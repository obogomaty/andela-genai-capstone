from fastapi import FastAPI

from app.config.settings import AppSettings

from .v1 import auth, users


def register_routes(app: FastAPI, settings: AppSettings):
    app.include_router(auth.router, prefix=f"{settings.API_PREFIX}/v1")
    app.include_router(users.router, prefix=f"{settings.API_PREFIX}/v1")
