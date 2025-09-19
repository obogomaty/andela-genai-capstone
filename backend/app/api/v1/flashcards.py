from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.models import User
from app.dependencies import get_current_user, get_flashcard_service
from app.services import FlashcardService


router = APIRouter(tags=["flashcards"])


class FlashcardCreate(BaseModel):
    question: str = Field(..., max_length=500, examples=["What is the capital of Ghana?"])
    answer: str = Field(..., max_length=1000, examples=["Accra"])


class FlashcardResponse(BaseModel):
    id: str
    question: str
    answer: str
    course_id: str


@router.post("/courses/{id}/flashcards", response_model=FlashcardResponse)
async def create_flashcard(
    id: str,
    data: FlashcardCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    flashcard_service: Annotated[FlashcardService, Depends(get_flashcard_service)],
):
    flashcard = await flashcard_service.create_flashcard(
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


@router.get("/courses/{id}/flashcards", response_model=list[FlashcardResponse])
async def get_course_flashcards(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    flashcard_service: Annotated[FlashcardService, Depends(get_flashcard_service)],
):
    return await flashcard_service.get_course_flashcards(current_user.id, id)


@router.get("/flashcards/{id}", response_model=FlashcardResponse)
async def get_flashcard(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    flashcard_service: Annotated[FlashcardService, Depends(get_flashcard_service)],
):
    flashcard = await flashcard_service.get_flashcard(current_user.id, id)
    if not flashcard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard not found",
        )
    return flashcard


@router.delete("/flashcards/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_flashcard(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    flashcard_service: Annotated[FlashcardService, Depends(get_flashcard_service)],
):
    success = await flashcard_service.delete_flashcard(current_user.id, id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard not found",
        )
