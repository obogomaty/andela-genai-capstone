from sqlmodel import Field

from ..base import BaseModel


class Collection(BaseModel, table=True):
    __tablename__ = "l_collections"
    # __table_args__ = (
    #     UniqueConstraint("user_id", "name", "educational_level", name="unique_course"),
    # )

    user_id: str = Field(foreign_key="users.id", nullable=False)
    course_id: str = Field(foreign_key="courses.id", nullable=False)
    name: str | None = Field(nullable=True, default=None, max_length=100)
