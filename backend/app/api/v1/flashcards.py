from typing import Annotated, TypeAlias

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, Field

from loguru import logger

from app.models import User
from app.dependencies import (
    get_current_user,
    get_learning_activity_service,
    get_flashcard_generator,
)
from app.services import LearningActivityService
from app.services.ai.flashcard.service import FlashcardGenerator
from app.schemas.learning import Flashcard, GenerationInput
from app.schemas.types import OptionalDocumentIDs, NumGeneratedItems
from app.schemas.types import UUID_Path_Param


router = APIRouter(tags=["flashcards"])


class FlashcardCreate(BaseModel):
    question: str = Field(..., max_length=500, examples=["What is the capital of Ghana?"])
    answer: str = Field(..., max_length=1000, examples=["Accra"])


LearningActivityServiceDep: TypeAlias = Annotated[
    LearningActivityService, Depends(get_learning_activity_service)
]
FlashcardGeneratorDep: TypeAlias = Annotated[FlashcardGenerator, Depends(get_flashcard_generator)]


@router.post("/courses/{id}/flashcards", response_model=Flashcard)
async def create_flashcard(
    id: UUID_Path_Param,
    data: FlashcardCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    service: LearningActivityServiceDep,
):
    flashcard = await service.create_flashcard(
        user_id=current_user.id,
        course_id=id,
        question=data.question,
        answer=data.answer,
    )
    if not flashcard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )
    return flashcard


@router.get("/courses/{id}/flashcards", response_model=list[Flashcard])
async def get_course_flashcards(
    id: UUID_Path_Param,
    current_user: Annotated[User, Depends(get_current_user)],
    service: LearningActivityServiceDep,
):
    data = await service.get_course_flashcards(current_user.id, id)
    for item in data:
        logger.debug(type(item.content))
        print(item.content)

    return [item.to_flashcard() for item in data]


@router.get("/flashcards/{id}", response_model=Flashcard)
async def get_flashcard(
    id: UUID_Path_Param,
    current_user: Annotated[User, Depends(get_current_user)],
    service: LearningActivityServiceDep,
):
    activity = await service.get_activity(current_user.id, id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard not found",
        )

    return activity.to_flashcard()


@router.delete("/flashcards/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_flashcard(
    id: UUID_Path_Param,
    current_user: Annotated[User, Depends(get_current_user)],
    service: LearningActivityServiceDep,
):
    success = await service.delete_activity(current_user.id, id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard not found",
        )


@router.post("/courses/{id}/generate_flashcards", summary="Generate flashcards for a course")
async def generate_flashcard(
    id: UUID_Path_Param,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    generator: FlashcardGeneratorDep,
    num_items: NumGeneratedItems = 10,
    document_ids: OptionalDocumentIDs = None,
):
    try:
        input = GenerationInput(
            user_id=current_user.id,
            course_id=id,
            document_ids=document_ids or [],
            num_items=num_items,
        )

        response = await generator.generate(
            input=input,
            background_tasks=background_tasks,
        )
        return response
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
