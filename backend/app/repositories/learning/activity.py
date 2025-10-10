from collections.abc import Sequence

from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import LearningActivity
from ..base import GenericRepository
from app.enums import LearningActivityType


class ActivityRepository(GenericRepository[LearningActivity]):
    def __init__(self, session: AsyncSession):
        super().__init__(LearningActivity, session)

    async def get_by_course(self, course_id: str, user_id: str) -> Sequence[LearningActivity]:
        statement = select(LearningActivity).where(
            LearningActivity.course_id == course_id,
            LearningActivity.user_id == user_id,
        )
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def get_by_course_and_type(
        self,
        course_id: str,
        user_id: str,
        type: LearningActivityType,
        skip: int = 0,
        limit: int = 100,
    ) -> Sequence[LearningActivity]:
        statement = (
            select(LearningActivity)
            .where(
                LearningActivity.course_id == course_id,
                LearningActivity.user_id == user_id,
                LearningActivity.type == type,
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(statement)
        return result.scalars().all()
