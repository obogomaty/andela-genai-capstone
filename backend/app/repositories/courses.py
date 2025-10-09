from collections.abc import Sequence
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from .base import GenericRepository


class CourseRepository(GenericRepository[Course]):
    def __init__(self, session: AsyncSession):
        super().__init__(Course, session)

    async def get_by_user(self, user_id: str, skip: int = 0, limit: int = 100) -> Sequence[Course]:
        statement = (
            select(Course)
            .where(Course.user_id == user_id)
            .order_by(Course.last_accessed.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def get_by_id_and_user(self, course_id: str, user_id: str) -> Course | None:
        statement = select(Course).where(Course.id == course_id, Course.user_id == user_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
