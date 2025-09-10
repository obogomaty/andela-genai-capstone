from typing import Annotated

from pydantic import Field, HttpUrl, StringConstraints, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from .constants import (
    DEFAULT_EMAIL_PROVIDER,
    DEFAULT_ACCESS_TOKEN_EXPIRY_SECONDS,
    DEFAULT_LOGIN_TOKEN_EXPIRY_SECONDS,
    DEFAULT_JWT_SECRET,
    DEFAULT_JWT_ALGORITHM,
)


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Environment
    APP_NAME: Annotated[str, Field(default="dev")]
    APP_VERSION: Annotated[str, Field(default="v0.0.0")]
    APP_ENV: Annotated[str, Field(default="dev")]  # dev, staging, prod
    API_PREFIX: Annotated[str, Field(alias="APP_API_PREFIX", default="")]
    DEMO_MODE: Annotated[bool, Field(alias="APP_DEMO_MODE", default=False)]

    DEBUG: Annotated[bool, Field(default=False)]

    # Logging
    LOG_LEVEL: Annotated[str, Field(default="INFO")]
    LOG_FORMAT: Annotated[str, Field(default="text")]  # json or text

    CORS_WHITELIST: Annotated[
        list[str],
        Field(default=["http://localhost:8501"]),
    ]

    # Email Configuration
    EMAIL_PROVIDER: Annotated[
        str, StringConstraints(to_lower=True), Field(default=DEFAULT_EMAIL_PROVIDER)
    ]
    EMAIL_FROM_ADDRESS: Annotated[str, Field(default="noreply@yourdomain.com")]

    MAILERSEND_BASE_URL: Annotated[str, Field(default="https://api.mailersend.com/v1")]
    MAILERSEND_API_KEY: Annotated[str, Field(default="")]
    MAILERSEND_FROM_EMAIL: Annotated[str, Field(default="noreply@yourdomain.com")]

    DATABASE_URL: Annotated[str, Field(default="sqlite+aiosqlite:///../data/db.sqlite3")]

    # JWT Configuration
    JWT_SECRET_KEY: Annotated[
        str,
        Field(min_length=32, default=DEFAULT_JWT_SECRET),
    ]
    JWT_ALGORITHM: Annotated[str, Field(default=DEFAULT_JWT_ALGORITHM)]
    ACCESS_TOKEN_EXPIRY_SECONDS: Annotated[int, Field(default=DEFAULT_ACCESS_TOKEN_EXPIRY_SECONDS)]
    LOGIN_TOKEN_EXPIRY_SECONDS: Annotated[int, Field(default=DEFAULT_LOGIN_TOKEN_EXPIRY_SECONDS)]

    @field_validator("JWT_SECRET_KEY")
    def validate_jwt_secret(cls, v):
        if v == DEFAULT_JWT_SECRET:
            import warnings

            warnings.warn("Using default JWT secret key! Change this in production!")
        return v

    @field_validator("CORS_WHITELIST")
    def validate_cors_whitelist(cls, v):
        for origin in v:
            try:
                HttpUrl(origin)
            except ValueError:
                if origin != "*":
                    raise ValueError(f"Invalid CORS origin: {origin}")
        return v
