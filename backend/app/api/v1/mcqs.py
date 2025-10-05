from typing import Annotated, TypeAlias

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status

from loguru import logger

from app.models import User
from app.dependencies import (
    get_current_user,
    get_learning_activity_service,
    get_mcq_generator,
)
from app.services import LearningActivityService
from app.services.ai.mcq.service import MCQGenerator
from app.schemas.learning import MCQ, GenerationInput
from app.schemas.types import UUID_Path_Param, NumGeneratedItems, OptionalDocumentIDs

router = APIRouter(tags=["mcqs"])


ActivityServiceDep: TypeAlias = Annotated[
    LearningActivityService, Depends(get_learning_activity_service)
]
GeneratorDep: TypeAlias = Annotated[MCQGenerator, Depends(get_mcq_generator)]


@router.get("/courses/{id}/mcqs", response_model=list[MCQ])
async def get_course_flashcards(
    id: UUID_Path_Param,
    current_user: Annotated[User, Depends(get_current_user)],
    service: ActivityServiceDep,
):
    data = await service.get_course_mcqs(current_user.id, id)
    for item in data:
        logger.debug(type(item.content))
        print(item.content)

    return [item.to_mcq() for item in data]


@router.get("/mcq/{id}", response_model=MCQ)
async def get_mcq(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    service: ActivityServiceDep,
):
    activity = await service.get_activity(current_user.id, id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard not found",
        )

    return activity.to_flashcard()


@router.delete("/mcqs/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_mcq(
    id: UUID_Path_Param,
    current_user: Annotated[User, Depends(get_current_user)],
    service: ActivityServiceDep,
):
    success = await service.delete_activity(current_user.id, id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="MCQ not found",
        )


@router.post(
    "/courses/{id}/generate_mcqs", summary="Generate multiple-choice questions (MCQs) for a course"
)
async def generate(
    id: UUID_Path_Param,
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    generator: GeneratorDep,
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

        response = await generator.generate(input=input, background_tasks=background_tasks)
        return response
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
