from datetime import datetime, timezone

from pydantic import ConfigDict
from sqlmodel import Field, Column, Enum

from app.enums import SubscriptionPlan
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
    last_login: datetime | None = Field(default=None)
    login_count: int = Field(default=0)
    plan: SubscriptionPlan = Field(
        default=SubscriptionPlan.FREE, sa_column=Column(Enum(SubscriptionPlan), nullable=False)
    )
    terms_accepted: datetime | None = Field(default=None)

    def login(self):
        self.last_login = datetime.now(timezone.utc)
        self.login_count += 1

    def agree_to_terms(self):
        self.terms_accepted = datetime.now(timezone.utc)

    def needs_onboarding(self) -> bool:
        return self.terms_accepted is None
