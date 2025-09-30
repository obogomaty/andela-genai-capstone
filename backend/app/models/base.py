from datetime import datetime, timezone

from sqlmodel import SQLModel, Field

from app.utils import generate_uuid


def updated_at_field_factory():
    return Field(default=None, sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)})


class BaseModel(SQLModel):
    id: str = Field(
        default_factory=lambda: generate_uuid(),
        primary_key=True,
        index=True,
        nullable=False,
        max_length=36,
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime | None = updated_at_field_factory()
