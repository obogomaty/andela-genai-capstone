from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Flashcard
from .base import GenericRepository


class FlashcardRepository(GenericRepository[Flashcard]):
    def __init__(self, session: AsyncSession):
        super().__init__(Flashcard, session)

    async def get_by_course(self, course_id: str, user_id: str) -> list[Flashcard]:
        statement = select(Flashcard).where(
            Flashcard.course_id == course_id,
            Flashcard.user_id == user_id,
        )
        result = await self.session.execute(statement)
        return result.scalars().all()
