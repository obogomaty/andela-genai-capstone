from datetime import datetime, timezone

import sqlalchemy as sa
from sqlmodel import Field, Column

from .base import BaseModel


class AuthToken(BaseModel, table=True):
    __tablename__ = "auth_tokens"

    user_id: str = Field(foreign_key="users.id")
    token: str = Field(unique=True, index=True)
    expires_at: datetime = Field(sa_column=Column(sa.DateTime(timezone=True)))
    is_used: bool = Field(default=False)

    @property
    def is_expired(self) -> bool:
        aware_expires_at = self.expires_at.replace(tzinfo=timezone.utc)

        return datetime.now(timezone.utc) > aware_expires_at
