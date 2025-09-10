from datetime import datetime, timezone
from typing import Optional

from sqlmodel import SQLModel, Field

import uuid


def updated_at_field_factory():
    return Field(default=None, sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)})


class BaseModel(SQLModel):
    id: Optional[str] = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        index=True,
        nullable=False,
        max_length=36,
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: Optional[datetime] = updated_at_field_factory()
