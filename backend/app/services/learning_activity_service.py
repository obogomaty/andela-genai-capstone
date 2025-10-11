from collections.abc import Sequence
from loguru import logger

from app.config import AppSettings
from app.repositories import (
    CourseRepository,
    LearningActivityRepository,
    LearningStateRepository,
    LearningReviewRepository,
    FilterCondition,
    FilterOperator,
)
from app.schemas import Flashcard
from app.schemas.pagination import PaginationParams
from app.models import LearningActivity, LearningActivityState, LearningActivityReview
from app.enums import LearningActivityType, ActivityCreator
from app.services.adaptive_schedulers import Scheduler


class LearningActivityService:
    def __init__(
        self,
        *,
        settings: AppSettings,
        course_repo: CourseRepository,
        activity_repo: LearningActivityRepository,
        state_repo: LearningStateRepository,
        review_repo: LearningReviewRepository,
        scheduler: Scheduler,
    ):
        self.settings = settings

        self.course_repo = course_repo
        self.activity_repo = activity_repo
        self.state_repo = state_repo
        self.review_repo = review_repo

        self.scheduler = scheduler

    async def create_flashcard(
        self, user_id: str, course_id: str, question: str, answer: str
    ) -> Flashcard | None:
        # Verify course exists and belongs to user
        course = await self.course_repo.get_by_id_and_user(course_id, user_id)
        if not course:
            return None

        activity = LearningActivity(
            user_id=user_id,
            course_id=course_id,
            type=LearningActivityType.FLASHCARD,
            creator=ActivityCreator.USER,
        )
        await self.activity_repo.create(activity)

        flashcard = Flashcard(
            user_id=user_id,
            course_id=course_id,
            question=question,
            answer=answer,
        )
        activity.content = flashcard.model_dump()
        await self.activity_repo.create(activity)
        flashcard.id = activity.id
        return flashcard

    async def get_course_activities_with_count(
        self,
        user_id: str,
        course_id: str,
        type: LearningActivityType,
        pagination: PaginationParams,
    ) -> tuple[Sequence[LearningActivity], int]:
        return await self.activity_repo.get_list_with_count(
            filters=[
                FilterCondition(field="course_id", operator=FilterOperator.EQ, value=course_id),
                FilterCondition(field="user_id", value=user_id),
                FilterCondition(field="type", value=type),
            ],
            offset=pagination.offset,
            limit=pagination.size,
            order_by=pagination.order_by,
        )

    async def get_course_activities_with_cursor(
        self,
        user_id: str,
        course_id: str,
        type: LearningActivityType,
        pagination: PaginationParams,
    ) -> tuple[Sequence[LearningActivity], str | None, int]:
        order_direction = pagination.cursor_direction or "asc"
        return await self.activity_repo.get_list_cursor(
            filters=[
                FilterCondition(field="course_id", operator=FilterOperator.EQ, value=course_id),
                FilterCondition(field="user_id", value=user_id),
                FilterCondition(field="type", value=type),
            ],
            limit=pagination.size,
            order_direction=order_direction,
        )

    async def get_course_activities(
        self, user_id: str, course_id: str, type: LearningActivityType
    ) -> Sequence[LearningActivity]:
        return await self.activity_repo.get_by_course_and_type(course_id, user_id, type)

    async def get_course_flashcards(
        self, user_id: str, course_id: str
    ) -> Sequence[LearningActivity]:
        return await self.get_course_activities(user_id, course_id, LearningActivityType.FLASHCARD)

    async def get_course_mcqs(self, user_id: str, course_id: str) -> Sequence[LearningActivity]:
        return await self.get_course_activities(
            user_id, course_id, LearningActivityType.MULTIPLE_CHOICE_QUESTION
        )

    async def get_activity(self, user_id: str, activity_id: str) -> LearningActivity | None:
        activity = await self.activity_repo.get(activity_id)
        if not activity or activity.user_id != user_id:
            return None
        return activity

    async def delete_activity(self, user_id: str, flashcard_id: str) -> bool:
        flashcard = await self.get_activity(user_id, flashcard_id)
        if not flashcard:
            return False
        return await self.activity_repo.delete(flashcard_id)

    async def review(
        self, user_id: str, activity_id: str, outcome: int
    ) -> LearningActivityState | None:
        # TODO: Look into how to make this an atomic transaction
        activity = await self.get_activity(user_id, activity_id)
        if not activity:
            return None

        state = await self.state_repo.get_by_activity_id(activity_id)
        if state is None:
            state = LearningActivityState(user_id=user_id, activity_id=activity_id)
            await self.state_repo.create(state)

        review = LearningActivityReview(activity_id=activity_id, outcome=outcome)
        new_state = self.scheduler.update_state(state, review)
        logger.info(new_state)
        await self.state_repo.update(state.id, new_state.model_dump())
        await self.review_repo.create(review)

        return new_state
