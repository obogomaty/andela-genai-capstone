from typing import Annotated

from pydantic import Field, SecretStr, StringConstraints, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.enums import EmailProvider
from .constants import (
    DEFAULT_EMAIL_PROVIDER,
)


class EmailSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROVIDER: Annotated[
        EmailProvider,
        StringConstraints(to_lower=True),
        Field(alias="EMAIL_PROVIDER", default=DEFAULT_EMAIL_PROVIDER),
    ]
    FROM_ADDRESS: Annotated[
        str, Field(alias="EMAIL_FROM_ADDRESS", default="noreply@yourdomain.com")
    ]

    MAILERSEND_BASE_URL: Annotated[str, Field(default="https://api.mailersend.com/v1")]
    MAILERSEND_API_KEY: Annotated[SecretStr, Field(default="")]
    MAILERSEND_FROM_EMAIL: Annotated[str, Field(default="noreply@yourdomain.com")]

    @model_validator(mode="after")
    def validate_config(self):
        providers = ["console", "mailersend"]
        if self.PROVIDER not in providers:
            raise ValueError(
                f"Invalid EMAIL_PROVIDER: {self.PROVIDER}. Available providers: {', '.join(providers)}."
            )

        if self.PROVIDER == "mailersend":
            return self._validate_mailersend()

        return self

    def _validate_mailersend(self):
        if not self.MAILERSEND_API_KEY:
            raise ValueError("MAILERSEND_API_KEY is required when EMAIL_PROVIDER is mailersend")

        return self
