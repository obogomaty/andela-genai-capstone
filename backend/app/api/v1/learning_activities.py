from typing import Annotated, TypeAlias
from datetime import datetime

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field


from app.models import User
from app.dependencies import (
    get_current_user,
    get_learning_activity_service,
    get_flashcard_generator,
)
from app.services import LearningActivityService
from app.services.ai.generators import FlashcardGenerator
from app.schemas import ErrorResponse

router = APIRouter(tags=["learning activities"])


class ReviewInput(BaseModel):
    outcome: int = Field(..., ge=0, le=5, examples=[0, 1, 2, 3, 4, 5])


class ReviewOutput(BaseModel):
    next_review: datetime = Field(..., description="Next review date")


LearningActivityServiceDep: TypeAlias = Annotated[
    LearningActivityService, Depends(get_learning_activity_service)
]
FlashcardGeneratorDep: TypeAlias = Annotated[FlashcardGenerator, Depends(get_flashcard_generator)]


@router.post("/activities/{id}/review", response_model=ReviewOutput)
async def submit_review(
    id: str,
    data: ReviewInput,
    current_user: Annotated[User, Depends(get_current_user)],
    service: LearningActivityServiceDep,
):
    review = await service.review(
        user_id=current_user.id,
        activity_id=id,
        outcome=data.outcome,
    )

    return ReviewOutput(next_review=review.next_review)


@router.post(
    "/activities/schedules",
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Get activities scheduled for spaced repetitive learning",
)
async def get_schedules(
    current_user: Annotated[User, Depends(get_current_user)],
    service: LearningActivityServiceDep,
):
    return ErrorResponse(message="Not implemented")
