from datetime import datetime

from sqlmodel import Field

from app.utils import convert_to_utc
from ..base import BaseModel


class State(BaseModel, table=True):
    __tablename__ = "l_states"
    # __table_args__ = (
    #     UniqueConstraint("user_id", "name", "educational_level", name="unique_course"),
    # )
    user_id: str = Field(foreign_key="users.id", nullable=False)
    # course_id: str = Field(foreign_key="courses.id", nullable=False)
    activity_id: str = Field(foreign_key="l_activities.id", unique=True)
    interval: int = Field(default=1)
    repetitions: int = Field(default=0)
    ease_factor: float = Field(default=2.5)
    stability: float = Field(default=0.0)
    reliability: float = Field(default=0.0)
    retrievability: float = Field(default=1.0)
    next_review: datetime | None = Field(default=None)

    @property
    def last_reviewed_at(self) -> datetime | None:
        return convert_to_utc(self.updated_at or self.created_at)
