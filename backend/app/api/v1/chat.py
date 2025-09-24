from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.models import User
from app.dependencies import get_current_user, get_chat_service
from app.services.ai.chat.service import ChatService


router = APIRouter(prefix="/courses", tags=["chat"])


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    response: str


@router.post("/{id}/chat", response_model=ChatResponse)
async def chat_with_course(
    id: str,
    data: ChatRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    """Chat with course documents using AI"""
    try:
        response = await chat_service.chat_v2(
            user_id=current_user.id, course_id=id, message=data.message
        )
        return ChatResponse(response=response)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            # detail="Failed to process chat request"
            detail=str(e),
        )
