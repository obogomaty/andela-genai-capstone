from typing import Annotated
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.enums import CacheProvider


class CacheSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROVIDER: Annotated[CacheProvider, Field(default=CacheProvider.MEMORY, alias="CACHE_PROVIDER")]
