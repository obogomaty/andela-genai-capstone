from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request, status
from pydantic import BaseModel

from app.models import User, LearningActivity
from app.dependencies import get_current_user, get_chat_service
from app.services.ai.chat.service import ChatService
from app.services.ai.exceptions import PromptInjectionException
from app.schemas import ChatRequest
from app.schemas.types import UUID_Query_Param
from app.utils.rate_limiting import conditional_limiter
from app.enums import LearningActivityType
from app.schemas.learning import Flashcard
from app.exceptions import TokensQuotaExceeded

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatResponse2(BaseModel):
    thread_id: str
    type: Literal["llm", "flashcards"]
    response: str | list[LearningActivity] | list[Flashcard]


@router.post("", response_model=ChatResponse2)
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
        data.user = current_user
        thread_id, response = await chat_service.chat(
            user_id=current_user.id,
            course_id=course_id,
            request=data,
            background_tasks=background_tasks,
        )

        type = "llm"
        if isinstance(response, list):
            type = "flashcards"
            first_item = response[0] if response else None
            if (
                isinstance(first_item, LearningActivity)
                and first_item.type == LearningActivityType.FLASHCARD
            ):
                type = "flashcards"
                response = [activity.to_flashcard() for activity in response]
        return ChatResponse2(thread_id=thread_id, type=type, response=response)
    except PromptInjectionException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TokensQuotaExceeded as e:
        raise HTTPException(status_code=429, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
