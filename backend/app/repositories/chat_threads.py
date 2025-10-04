from collections.abc import Sequence

from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ChatThread
from .base import GenericRepository


class ChatThreadRepository(GenericRepository[ChatThread]):
    def __init__(self, session: AsyncSession):
        super().__init__(ChatThread, session)

    async def get_by_user_and_course(
        self, user_id: str, course_id: str, skip: int = 0, limit: int = 100
    ) -> Sequence[ChatThread]:
        statement = (
            select(ChatThread)
            .where(ChatThread.course_id == course_id)
            .where(ChatThread.user_id == user_id)
            .order_by(ChatThread.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(statement)
        return result.scalars().all()
