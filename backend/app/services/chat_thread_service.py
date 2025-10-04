from collections.abc import Sequence
from typing import Any

from langchain_core.messages import BaseMessage

from app.config import AppSettings
from app.models import ChatThread
from app.repositories import ChatThreadRepository
from app.services.ai.chat.history import get_chat_history


class ChatThreadService:
    def __init__(
        self,
        *,
        settings: AppSettings,
        chat_thread_repo: ChatThreadRepository,
    ):
        self.settings = settings
        self.repo = chat_thread_repo

    async def get_threads(
        self, user_id: str, course_id: str, skip: int = 0, limit: int = 10
    ) -> Sequence[ChatThread]:
        """Retrieve paginated courses for a user."""
        return await self.repo.get_by_user_and_course(user_id, course_id, skip=skip, limit=limit)

    def _is_authorized(self, user_id: str, thread: ChatThread) -> bool:
        return thread.user_id == user_id

    async def update_thread(
        self, user_id: str, thread_id: str, data: dict[str, Any]
    ) -> ChatThread | None:
        thread = await self.repo.get(thread_id)
        if not thread:
            return None
        if not self._is_authorized(user_id, thread):
            return None

        return await self.repo.update(thread_id, data)

    async def get_messages(self, user_id: str, thread_id: str) -> list[BaseMessage]:
        return await get_chat_history(thread_id).aget_messages()

    async def delete_thread(self, user_id: str, thread_id: str) -> bool:
        thread = await self.repo.get(thread_id)
        if not thread:
            return False
        if not self._is_authorized(user_id, thread):
            return False

        await self.repo.delete(thread_id)
        await get_chat_history(thread_id).aclear()

        return True
