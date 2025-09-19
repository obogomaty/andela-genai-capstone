from datetime import datetime

from pydantic import ConfigDict
from sqlmodel import Field

from .base import BaseModel


class User(BaseModel, table=True):
    __tablename__ = "users"
    model_config = ConfigDict(
        indexes=[
            ("email",),
            ("is_active", "email"),
        ]
    )

    email: str = Field(unique=True, index=True)
    name: str | None = Field(default=None, max_length=50)
    educational_level: str | None = Field(default=None, max_length=100)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    last_login: datetime | None = Field(default=None)
