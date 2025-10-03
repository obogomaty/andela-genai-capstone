from sqlmodel import Field

from ..base import BaseModel


class Review(BaseModel, table=True):
    __tablename__ = "l_reviews"
    # __table_args__ = (
    #     UniqueConstraint("user_id", "name", "educational_level", name="unique_course"),
    # )

    activity_id: str = Field(foreign_key="l_states.id", nullable=False)
    outcome: int = Field(default=0)  # 0 to 5
    interval: int = Field(default=1)

    @property
    def reviewed_at(self):
        return self.updated_at or self.created_at
