from typing import Any, override

from loguru import logger
from pydantic import BaseModel

from app.services.cache.base import CacheService


class NullCache(CacheService):
    def __init__(self):
        logger.info("NullCache initialized. This means that no caching is performed.")

    @override
    async def get_model(self, key: str, model_type: type[BaseModel]) -> BaseModel | None:
        pass

    @override
    async def set_model(self, key: str, value: BaseModel, ttl: int = 300) -> None:
        pass

    @override
    async def get(self, key: str) -> Any | None:
        pass

    @override
    async def set(self, key: str, value: Any, ttl: int = 300) -> None:
        pass

    @override
    async def delete(self, key: str) -> None:
        pass

    @override
    async def exists(self, key: str) -> bool:
        return False
