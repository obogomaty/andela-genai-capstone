from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models import LearningActivityState as State
from ..base import GenericRepository


class StateRepository(GenericRepository[State]):
    def __init__(self, session: AsyncSession):
        super().__init__(State, session)

    async def get_by_activity_id(self, activity_id: str) -> State | None:
        statement = select(State).where(State.activity_id == activity_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
