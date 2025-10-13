from typing import Annotated
from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config.utils import validate_required_fields
from app.enums import ModerationGuard


class ModerationSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    GUARD: Annotated[ModerationGuard, Field(default=ModerationGuard.NONE, alias="MODERATION_GUARD")]

    LLAMA_GUARD_MODEL: Annotated[str, Field(default="llama-guard3:1b")]
    OPENAI_API_KEY: Annotated[SecretStr, Field(default="")]
    OPENAI_GUARD_MODEL: Annotated[str, Field(default="omni-moderation-latest")]

    @model_validator(mode="after")
    def validate_guard_config(self):
        if self.GUARD == ModerationGuard.OPENAI:
            return self._validate_openai()

        return self

    def _validate_openai(self):
        required_fields = {
            "OPENAI_API_KEY": self.OPENAI_API_KEY.get_secret_value(),
            "OPENAI_GUARD_MODEL": self.OPENAI_GUARD_MODEL,
        }
        validate_required_fields(
            required_fields, "{field}" + f" must be set for '{self.GUARD}' guard"
        )
        return self
