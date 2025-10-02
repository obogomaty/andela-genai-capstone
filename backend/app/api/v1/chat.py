from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query, status
from pydantic import BaseModel, Field

from app.models import User
from app.dependencies import get_current_user, get_chat_service
from app.services.ai.chat.service import ChatService
from app.services.ai.exceptions import PromptInjectionException

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    response: str


@router.post("", response_model=ChatResponse)
async def chat(
    data: ChatRequest,
    course_id: Annotated[str, Query(..., min_length=1, max_length=36)],
    background_tasks: BackgroundTasks,
    current_user: Annotated[User, Depends(get_current_user)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    """Chat with course documents using AI"""
    try:
        response = await chat_service.chat_v2(
            user_id=current_user.id,
            course_id=course_id,
            message=data.message,
            background_tasks=background_tasks,
        )
        return ChatResponse(response=response)
    except PromptInjectionException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
