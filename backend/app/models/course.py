from typing import Optional
from sqlmodel import Field, UniqueConstraint

from .base import BaseModel


class Course(BaseModel, table=True):
    __tablename__ = "courses"
    __table_args__ = (
        UniqueConstraint("user_id", "name", "educational_level", name="unique_course"),
    )

    name: str = Field(max_length=100, nullable=False)
    educational_level: str = Field(max_length=100, nullable=False)
    description: Optional[str] = Field(default=None, max_length=500)
    user_id: str = Field(foreign_key="users.id", nullable=False)
