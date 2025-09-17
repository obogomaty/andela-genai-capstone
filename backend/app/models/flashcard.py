from sqlmodel import Field, Index

from .base import BaseModel


class Flashcard(BaseModel, table=True):
    __tablename__ = "flashcards"
    __table_args__ = (Index("ix_flashcards_user_course", "user_id", "course_id"),)

    question: str = Field(..., max_length=500)
    answer: str = Field(..., max_length=1000)
    user_id: str = Field(foreign_key="users.id", nullable=False)
    course_id: str = Field(foreign_key="courses.id", nullable=False)
