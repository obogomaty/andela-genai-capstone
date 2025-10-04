from typing import Annotated

from pydantic import (
    Field,
    HttpUrl,
    field_validator,
)

from pydantic_settings import BaseSettings, SettingsConfigDict


class CORSSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    ALLOW_ORIGINS: Annotated[
        list[str],
        Field(alias="CORS_ALLOW_ORIGINS"),
    ]
    ALLOW_CREDENTIALS: Annotated[bool, Field(default=True, alias="CORS_ALLOW_CREDENTIALS")]
    ALLOW_HEADERS: Annotated[list[str], Field(default=["*"], alias="CORS_ALLOW_HEADERS")]
    ALLOW_METHODS: Annotated[list[str], Field(default=["*"], alias="CORS_ALLOW_METHODS")]

    @field_validator("ALLOW_ORIGINS")
    def validate_cors_whitelist(cls, v: list[str]):
        for origin in v:
            try:
                HttpUrl(origin)
            except ValueError:
                if origin != "*":
                    raise ValueError(f"Invalid CORS origin: {origin}")
        return v
