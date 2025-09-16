from typing import Annotated
from pydantic import Field, SecretStr, PositiveInt, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.enums import EmbeddingProvider
from .utils import validate_required_fields


class EmbeddingSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", env_prefix="EMBEDDING_", extra="ignore"
    )

    PROVIDER: Annotated[EmbeddingProvider, Field(default=EmbeddingProvider.OLLAMA)]
    MODEL: Annotated[str, Field(default="nomic-embed-text:latest")]
    API_KEY: Annotated[SecretStr, Field(default="")]

    CHUNK_SIZE: Annotated[PositiveInt, Field(default=1000)]
    CHUNK_OVERLAP: Annotated[PositiveInt, Field(default=200)]
    MAX_INDEX_PAGES: Annotated[int, Field(default=10, ge=0)]

    @model_validator(mode="after")
    def validate_chunk_size(self):
        if self.CHUNK_OVERLAP < self.CHUNK_SIZE * 0.1 or self.CHUNK_OVERLAP > self.CHUNK_SIZE * 0.2:
            raise ValueError(
                "EMBEDDING_CHUNK_OVERLAP must be between 10 and 20 percent of EMBEDDING_CHUNK_SIZE"
            )

        return self

    @model_validator(mode="after")
    def validate_model(self):
        if self.PROVIDER == EmbeddingProvider.GOOGLE:
            return self._validate_google()

        return self

    def _validate_google(self):
        required_fields = {
            "EMBEDDING_API_KEY": self.API_KEY,
        }
        validate_required_fields(
            required_fields, "{field}" + f" must be set for '{self.PROVIDER}' provider"
        )

        return self
