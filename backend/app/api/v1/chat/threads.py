from typing import Annotated

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field

from app.models import User
from app.dependencies import get_current_user, get_chat_thread_service
from app.services import ChatThreadService
from app.enums import ChatPersona
from app.schemas.types import UUID_Query_Param

router = APIRouter(prefix="/threads", tags=["chat"])

ThreadServiceDep = Annotated[ChatThreadService, Depends(get_chat_thread_service)]


class ThreadPatch(BaseModel):
    title: str = Field(max_length=50)
    persona: ChatPersona


class Message(BaseModel):
    content: str = Field(examples=["What are you?"])
    role: str = Field(examples=["user", "ai"])


@router.get("", summary="Get course threads")
async def get_course_threads(
    current_user: Annotated[User, Depends(get_current_user)],
    course_id: UUID_Query_Param,
    service: ThreadServiceDep,
):
    threads = await service.get_threads(
        user_id=current_user.id,
        course_id=course_id,
    )
    return threads


@router.put("/{id}", summary="Update a thread")
async def update_threads(
    id: str,
    data: ThreadPatch,
    current_user: Annotated[User, Depends(get_current_user)],
    service: ThreadServiceDep,
):
    threads = await service.update_thread(
        user_id=current_user.id, thread_id=id, data=data.model_dump(exclude_none=True)
    )
    return threads


@router.delete("/{id}", summary="Delete a thread", status_code=status.HTTP_204_NO_CONTENT)
async def deletethread(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    service: ThreadServiceDep,
):
    await service.delete_thread(user_id=current_user.id, thread_id=id)


@router.get("/{id}/messages", summary="Get thread messages")
async def get_thread_messages(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    service: ThreadServiceDep,
) -> list[Message]:
    messages = await service.get_messages(user_id=current_user.id, thread_id=id)
    return [Message(content=m.content, role=m.type if m.type == "ai" else "user") for m in messages]
