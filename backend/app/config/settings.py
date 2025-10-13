from typing import Annotated

from pydantic import (
    Field,
    SecretStr,
    StringConstraints,
    DirectoryPath,
)
from pydantic_settings import BaseSettings, SettingsConfigDict

from .constants import (
    DEFAULT_ACCESS_TOKEN_EXPIRY_SECONDS,
    DEFAULT_LOGIN_TOKEN_EXPIRY_SECONDS,
    DEFAULT_JWT_ALGORITHM,
)
from .email import EmailSettings
from .vectorstore import VectorStoreSettings
from .embedding import EmbeddingSettings
from .llm import LLMSettings
from .upload import UploadSettings
from .cors import CORSSettings
from .cache import CacheSettings
from .subscription import SubscriptionSettings
from .moderation import ModerationSettings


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
    ENABLE_RATE_LIMITING: Annotated[bool, Field(default=True)]

    DEBUG: Annotated[bool, Field(default=False)]

    DATA_DIR: Annotated[DirectoryPath, Field(default="../data")]

    # Logging
    LOG_LEVEL: Annotated[str, Field(default="INFO")]
    LOG_FORMAT: Annotated[str, Field(default="text")]  # json or text

    email: Annotated[EmailSettings, Field(default_factory=lambda: EmailSettings())]
    vectorstore: Annotated[
        VectorStoreSettings, Field(default_factory=lambda: VectorStoreSettings())
    ]
    embedding: Annotated[EmbeddingSettings, Field(default_factory=lambda: EmbeddingSettings())]
    llm: Annotated[LLMSettings, Field(default_factory=lambda: LLMSettings())]
    upload: Annotated[UploadSettings, Field(default_factory=lambda: UploadSettings())]
    cors: Annotated[CORSSettings, Field(default_factory=lambda: CORSSettings())]
    cache: Annotated[CacheSettings, Field(default_factory=lambda: CacheSettings())]
    subscription: Annotated[
        SubscriptionSettings, Field(default_factory=lambda: SubscriptionSettings())
    ]
    moderation: Annotated[ModerationSettings, Field(default_factory=lambda: ModerationSettings())]

    DATABASE_URL: Annotated[str, Field(default="sqlite+aiosqlite:///../data/db.sqlite3")]
    DATABASE_DEBUG: Annotated[bool, Field(default=False)]

    # JWT Configuration
    JWT_SECRET_KEY: Annotated[SecretStr, Field(min_length=32)]
    JWT_ALGORITHM: Annotated[str, Field(default=DEFAULT_JWT_ALGORITHM)]
    ACCESS_TOKEN_EXPIRY_SECONDS: Annotated[int, Field(default=DEFAULT_ACCESS_TOKEN_EXPIRY_SECONDS)]
    LOGIN_TOKEN_EXPIRY_SECONDS: Annotated[int, Field(default=DEFAULT_LOGIN_TOKEN_EXPIRY_SECONDS)]
