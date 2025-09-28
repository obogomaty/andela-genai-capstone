from typing import Annotated

from pydantic import (
    Field,
    HttpUrl,
    field_validator,
)

from pydantic_settings import BaseSettings, SettingsConfigDict


class CORSSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore", prefix="CORS_"
    )

    ALLOW_ORIGINS: Annotated[list[str], Field(default=["http://localhost:8501"])]
    ALLOW_CREDENTIALS: Annotated[bool, Field(default=True)]
    ALLOW_HEADERS: Annotated[list[str], Field(default=["*"])]
    ALLOW_METHODS: Annotated[list[str], Field(default=["*"])]

    @field_validator("ALLOW_ORIGINS")
    def validate_cors_whitelist(cls, v: list[str]):
        for origin in v:
            try:
                HttpUrl(origin)
            except ValueError:
                if origin != "*":
                    raise ValueError(f"Invalid CORS origin: {origin}")
        return v
