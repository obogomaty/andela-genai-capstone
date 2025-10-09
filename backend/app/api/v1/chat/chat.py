from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request, status

from app.models import User
from app.dependencies import get_current_user, get_chat_service
from app.services.ai.chat.service import ChatService
from app.services.ai.exceptions import PromptInjectionException
from app.schemas import ChatRequest, ChatResponse
from app.schemas.types import UUID_Query_Param
from app.utils.rate_limiting import conditional_limiter

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
@conditional_limiter("60/minute")
async def chat(
    request: Request,
    data: ChatRequest,
    course_id: UUID_Query_Param,
    background_tasks: BackgroundTasks,
    current_user: Annotated[User, Depends(get_current_user)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
):
    try:
        thread_id, response = await chat_service.chat(
            user_id=current_user.id,
            course_id=course_id,
            request=data,
            background_tasks=background_tasks,
        )
        return ChatResponse(thread_id=thread_id, response=response)
    except PromptInjectionException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
