from collections.abc import AsyncGenerator

from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncSession
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

import app.models  # noqa: F401 - Ensures all models are registered with SQLModel
from app.config import get_settings

settings = get_settings()
engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async_session = async_sessionmaker(engine, expire_on_commit=False)
SQLAlchemyInstrumentor().instrument(engine=engine.sync_engine)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session


async def close_db():
    await engine.dispose()
