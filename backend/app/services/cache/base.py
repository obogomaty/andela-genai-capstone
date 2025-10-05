from abc import ABC, abstractmethod

from typing import Any
from pydantic import BaseModel


class CacheService(ABC):
    @abstractmethod
    async def get_model(self, key: str, model_type: type[BaseModel]) -> BaseModel | None: ...

    @abstractmethod
    async def set_model(self, key: str, value: BaseModel, ttl: int = 300) -> None: ...

    @abstractmethod
    async def get(self, key: str) -> Any | None:
        """Retrieve any JSON-serializable object from cache."""
        ...

    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int = 300) -> None:
        """Store any JSON-serializable object in cache."""
        ...

    @abstractmethod
    async def delete(self, key: str) -> None:
        """Delete a key from cache."""
        ...

    @abstractmethod
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        ...
