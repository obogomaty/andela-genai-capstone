from fastapi import FastAPI, APIRouter
from prometheus_client import make_asgi_app

from app.config import AppSettings

from .v1 import (
    auth,
    users,
    educational_levels,
    documents,
    courses,
    flashcards,
    vectorstore,
    learning_activities,
    subscription_plans,
)
from .v1.chat import chat, threads
from . import health, config, metrics


def register_routes(app: FastAPI, settings: AppSettings):
    prefix = settings.API_PREFIX
    v1 = APIRouter(prefix=f"{prefix}/v1")
    unversioned = APIRouter(prefix=f"{prefix}")

    v1.include_router(auth.router)
    v1.include_router(users.router)
    v1.include_router(educational_levels.router)
    v1.include_router(documents.router)
    v1.include_router(courses.router)
    v1.include_router(flashcards.router)
    v1.include_router(vectorstore.router)
    v1.include_router(chat.router)
    v1.include_router(threads.router)
    v1.include_router(learning_activities.router)
    v1.include_router(subscription_plans.router)

    unversioned.include_router(config.router)
    unversioned.include_router(health.router)
    unversioned.include_router(metrics.router)

    app.include_router(v1)
    app.include_router(unversioned)

    app.mount(f"{prefix}/metrics/", make_asgi_app())
