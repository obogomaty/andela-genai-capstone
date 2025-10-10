from datetime import datetime, timezone, timedelta

from sqlmodel import Field, UniqueConstraint

from app.utils import convert_to_utc
from .base import BaseModel


class Course(BaseModel, table=True):
    __tablename__ = "courses"
    __table_args__ = (
        UniqueConstraint("user_id", "name", "educational_level", name="unique_course"),
    )

    user_id: str = Field(foreign_key="users.id", nullable=False)
    name: str = Field(max_length=100, nullable=False)
    educational_level: str = Field(max_length=100, nullable=False)
    description: str | None = Field(default=None, max_length=500)
    last_accessed: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)},
    )

    def accessed(self):
        self.last_accessed = datetime.now(timezone.utc)

    def accessed_recently(self) -> bool:
        last_accessed = convert_to_utc(self.last_accessed)
        if last_accessed is None:
            return False

        return last_accessed > datetime.now(timezone.utc) - timedelta(minutes=10)
