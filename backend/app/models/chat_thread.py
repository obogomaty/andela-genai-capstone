# from sqlmodel import Field
from sqlmodel import Field, Column, Enum

from app.enums import ChatPersona
from .base import BaseModel


class ChatThread(BaseModel, table=True):
    __tablename__ = "chat_threads"

    user_id: str = Field(foreign_key="users.id", nullable=False)
    course_id: str = Field(foreign_key="courses.id", nullable=False)
    title: str = Field(default="", nullable=False, max_length=50)
    persona: ChatPersona = Field(
        default=ChatPersona.Encouraging, sa_column=Column(Enum(ChatPersona), nullable=False)
    )
