from pydantic import BaseModel, Field, PrivateAttr

from app.enums import ChatPersona
from app.models import User


class ChatRequest(BaseModel):
    thread_id: str | None = Field(
        None,
        description="The ID of the chat thread. If not provided, a new thread will be created.",
        examples=[""],
    )
    message: str = Field(..., min_length=1, max_length=1000, examples=["What are you?"])
    persona: ChatPersona = Field(
        default=ChatPersona.Encouraging, description="The teaching persona to use."
    )
    _user: User = PrivateAttr()

    @property
    def user(self) -> User:
        return self._user

    @user.setter
    def user(self, user: User):
        self._user = user


class ChatResponse(BaseModel):
    thread_id: str
    response: str
