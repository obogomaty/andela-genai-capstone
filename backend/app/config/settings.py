from typing import Annotated

from pydantic import (
    Field,
    HttpUrl,
    ByteSize,
    DirectoryPath,
    field_validator,
    ValidationInfo,
    StringConstraints,
)
from pydantic_settings import BaseSettings, SettingsConfigDict

from .constants import (
    DEFAULT_ACCESS_TOKEN_EXPIRY_SECONDS,
    DEFAULT_LOGIN_TOKEN_EXPIRY_SECONDS,
    DEFAULT_JWT_SECRET,
    DEFAULT_JWT_ALGORITHM,
)
from .email import EmailSettings
from .vectorstore import VectorStoreSettings
from .embedding import EmbeddingSettings
from .llm import LLMSettings


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Environment
    APP_NAME: Annotated[str, Field(default="dev")]
    APP_VERSION: Annotated[str, Field(default="v0.0.0")]
    APP_ENV: Annotated[
        str, StringConstraints(to_lower=True), Field(default="dev")
    ]  # dev, staging, prod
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

    email: Annotated[EmailSettings, Field(default_factory=EmailSettings)]
    vectorstore: Annotated[VectorStoreSettings, Field(default_factory=VectorStoreSettings)]
    embedding: Annotated[EmbeddingSettings, Field(default_factory=EmbeddingSettings)]
    llm: Annotated[LLMSettings, Field(default_factory=LLMSettings)]

    DATABASE_URL: Annotated[str, Field(default="sqlite+aiosqlite:///../data/db.sqlite3")]

    # Upload
    UPLOAD_DIR: Annotated[DirectoryPath, Field(default="../data/uploads")]
    UPLOAD_MAX_FILE_SIZE: Annotated[ByteSize, Field(default="5MiB")]

    # JWT Configuration
    JWT_SECRET_KEY: Annotated[
        str,
        Field(min_length=32, default=DEFAULT_JWT_SECRET),
    ]
    JWT_ALGORITHM: Annotated[str, Field(default=DEFAULT_JWT_ALGORITHM)]
    ACCESS_TOKEN_EXPIRY_SECONDS: Annotated[int, Field(default=DEFAULT_ACCESS_TOKEN_EXPIRY_SECONDS)]
    LOGIN_TOKEN_EXPIRY_SECONDS: Annotated[int, Field(default=DEFAULT_LOGIN_TOKEN_EXPIRY_SECONDS)]

    @field_validator("JWT_SECRET_KEY")
    def validate_jwt_secret(cls, v: str, info: ValidationInfo):
        if v == DEFAULT_JWT_SECRET:
            if info.data["APP_ENV"] in ["prod", "production"]:
                raise ValueError("JWT_SECRET_KEY must be changed from default in production!")

            import warnings

            warnings.warn("Using default JWT secret key! Change this in production!")
        return v

    @field_validator("CORS_WHITELIST")
    def validate_cors_whitelist(cls, v: list[str]):
        for origin in v:
            try:
                HttpUrl(origin)
            except ValueError:
                if origin != "*":
                    raise ValueError(f"Invalid CORS origin: {origin}")
        return v
