import asyncio
import time
from typing import Any, override

from pydantic import BaseModel
from loguru import logger

from app.services.cache.serializers import serialize_json, deserialize_json
from app.services.cache.base import CacheService


class MemoryCache(CacheService):
    def __init__(self):
        self._store: dict[str, tuple[bytes, float]] = {}
        self._lock = asyncio.Lock()
        logger.info("MemoryCache Initialized")

    def _cleanup(self) -> None:
        now = time.time()
        expired = [k for k, (_, expiry) in self._store.items() if now >= expiry]
        for k in expired:
            logger.debug(f"MemoryCache: Deleting expired key {k}. Now: {now}")
            del self._store[k]

    @override
    async def get_model(self, key: str, model_type: type[BaseModel]) -> BaseModel | None:
        async with self._lock:
            self._cleanup()
            if key not in self._store:
                return None
            data, _ = self._store[key]
            try:
                json_data = deserialize_json(data)
                return model_type.model_validate(json_data)
            except Exception as e:
                logger.error(f"Failed to deserialize data for key {key}: {e}")
                return None

    @override
    async def set_model(self, key: str, value: BaseModel, ttl: int = 300) -> None:
        async with self._lock:
            self._cleanup()
            json_data = value.model_dump()
            data = serialize_json(json_data)
            expires_at = time.time() + ttl
            logger.debug(
                f"MemoryCache: Setting key {key}. Now: {time.time()}, TTL: {ttl}, Expire: {expires_at}"
            )
            self._store[key] = (data, expires_at)

    @override
    async def get(self, key: str) -> Any | None:
        async with self._lock:
            self._cleanup()
            if key not in self._store:
                return None
            data, _ = self._store[key]
            try:
                return deserialize_json(data)
            except Exception:
                return None

    @override
    async def set(self, key: str, value: Any, ttl: int = 300) -> None:
        async with self._lock:
            self._cleanup()
            data = serialize_json(value)
            self._store[key] = (data, time.time() + ttl)

    @override
    async def delete(self, key: str) -> None:
        async with self._lock:
            self._store.pop(key, None)

    @override
    async def exists(self, key: str) -> bool:
        async with self._lock:
            self._cleanup()
            return key in self._store
