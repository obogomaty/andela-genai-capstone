from typing import Any

from sqlmodel import Field, Enum, Column, JSON
from sqlalchemy.ext.mutable import MutableDict

from app.enums import LearningActivityType, ActivityCreator
from app.schemas.learning import Flashcard, MCQ

from ..base import BaseModel


class Activity(BaseModel, table=True):
    __tablename__ = "l_activities"
    # __table_args__ = (
    #     UniqueConstraint("user_id", "name", "educational_level", name="unique_course"),
    # )

    user_id: str = Field(foreign_key="users.id", nullable=False)
    course_id: str = Field(foreign_key="courses.id", nullable=False)
    collection_id: str = Field(foreign_key="l_collections.id", nullable=True)
    type: LearningActivityType = Field(
        default=LearningActivityType.FLASHCARD,
        sa_column=Column(Enum(LearningActivityType), nullable=False),
    )
    creator: ActivityCreator = Field(
        default=ActivityCreator.AI, sa_column=Column(Enum(ActivityCreator), nullable=False)
    )
    content: dict[str, Any] = Field(default={}, sa_column=Column(MutableDict.as_mutable(JSON)))

    def to_flashcard(self) -> Flashcard | None:
        if self.type != LearningActivityType.FLASHCARD:
            return None

        card = Flashcard(**self.content)
        card.id = self.id
        return card

    def to_mcq(self) -> MCQ | None:
        if self.type != LearningActivityType.MCQ:
            return None

        mcq = MCQ(**self.content)
        mcq.id = self.id
        return mcq
