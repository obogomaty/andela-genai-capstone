from typing import Any, final

from loguru import logger

from app.config import AppSettings
from app.models import User
from app.repositories import UserRepository
from app.services.cache import CacheService

cache_ttl = 60


@final
class UserService:
    def __init__(self, settings: AppSettings, user_repo: UserRepository, cache: CacheService):
        self.settings = settings
        self.repo = user_repo
        self.cache = cache

    def _get_cache_key(self, user_id: str) -> str:
        return f"user:{user_id}"

    async def get_user(self, id: str) -> User | None:
        key = self._get_cache_key(id)
        user = await self.cache.get_model(key, User)

        if user is None:
            user = await self.repo.get(id)
            if user is not None:
                await self.cache.set_model(key, user, cache_ttl)

        return user

    async def agree_to_terms(self, user_id: str) -> None:
        logger.info("Agreeing to terms", user_id=user_id)
        user = await self.repo.get(user_id)

        if user is None:
            raise ValueError("User not found")
        user.agree_to_terms()

        await self.repo.update(user.id, user.model_dump())

    async def update_user(self, user_id: str, updates: dict[str, Any]) -> User | None:
        user = await self.repo.get(user_id)

        if user is None:
            raise ValueError("User not found")

        user = await self.repo.update(user_id, updates)
        await self.cache.set_model(self._get_cache_key(user_id), user, cache_ttl)

        return user
