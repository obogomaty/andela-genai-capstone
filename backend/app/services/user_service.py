from typing import Any, final

from loguru import logger

from app.config import AppSettings
from app.models import User
from app.repositories import UserRepository


@final
class UserService:
    def __init__(self, settings: AppSettings, user_repo: UserRepository):
        self.settings = settings
        self.repo = user_repo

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

        return await self.repo.update(user_id, updates)
