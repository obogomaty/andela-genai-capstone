from sqlmodel import Field, Index

from .base import BaseModel


class AITokenTracker(BaseModel, table=True):
    __tablename__ = "ai_token_tracker"
    __table_args__ = (Index("ix_ai_token_tracker_user_course", "user_id", "course_id"),)

    user_id: str = Field(foreign_key="users.id", nullable=False)
    course_id: str = Field(foreign_key="courses.id", nullable=False)
    session_id: str = Field(nullable=False)
    model: str = Field(max_length=100, nullable=False)

    input_tokens: int = Field(default=0)
    output_tokens: int = Field(default=0)
