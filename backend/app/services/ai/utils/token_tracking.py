from loguru import logger

from app.database import async_session

from app.models import AITokenTracker
from app.repositories import AITokenTrackerRepository
from app.services.ai.utils import TokenUsage


class TokenUsageTrackerMixin:
    async def track_token_usage(
        self,
        user_id: str,
        course_id: str,
        session_id: str,
        model_name: str,
        token_usage: TokenUsage,
    ):
        async with async_session() as session:
            repo = AITokenTrackerRepository(session)
            tracker = AITokenTracker(
                user_id=user_id,
                course_id=course_id,
                session_id=session_id,
                model=model_name,
                **token_usage.model_dump(),
            )
            await repo.create(tracker)
            logger.debug(await repo.get_total_tokens_this_month(user_id))
