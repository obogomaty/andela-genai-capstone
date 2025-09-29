from datetime import datetime, timezone
from sqlmodel import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AITokenTracker
from .base import GenericRepository


class AITokenTrackerRepository(GenericRepository[AITokenTracker]):
    def __init__(self, session: AsyncSession):
        super().__init__(AITokenTracker, session)

    async def get_total_tokens_this_month(self, user_id: str) -> int:
        """Get the total number of tokens used by a user this month."""

        start_of_month = datetime.now(timezone.utc).replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )
        # async with self.session.begin():
        statement = select(
            func.sum(AITokenTracker.input_tokens + AITokenTracker.output_tokens)
        ).where(AITokenTracker.user_id == user_id, AITokenTracker.created_at >= start_of_month)
        result = await self.session.execute(statement)
        return result.scalar() or 0
