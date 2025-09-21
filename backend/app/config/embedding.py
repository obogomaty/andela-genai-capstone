from typing import Annotated
from pydantic import Field, SecretStr, PositiveInt, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.enums import EmbeddingProvider
from .utils import validate_required_fields


class EmbeddingSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROVIDER: Annotated[
        EmbeddingProvider, Field(default=EmbeddingProvider.OLLAMA, alias="EMBEDDING_PROVIDER")
    ]

    OLLAMA_MODEL: Annotated[str, Field(default="nomic-embed-text:latest")]

    # Google
    GOOGLE_API_KEY: Annotated[SecretStr, Field(default="")]
    GOOGLE_EMBEDDING_MODEL: Annotated[str, Field(default="gemini-embedding-001")]

    # OpenAI
    OPENAI_API_KEY: Annotated[SecretStr, Field(default="")]
    OPENAI_EMBEDDING_MODEL: Annotated[str, Field(default="text-embedding-3-small")]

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
        elif self.PROVIDER == EmbeddingProvider.OPENAI:
            return self._validate_openai()

        return self

    def _validate_google(self):
        required_fields = {
            "GOOGLE_API_KEY": self.GOOGLE_API_KEY.get_secret_value(),
            "GOOGLE_EMBEDDING_MODEL": self.GOOGLE_EMBEDDING_MODEL,
        }
        validate_required_fields(
            required_fields, "{field}" + f" must be set for '{self.PROVIDER}' provider"
        )

        return self

    def _validate_openai(self):
        required_fields = {
            "OPENAI_API_KEY": self.OPENAI_API_KEY.get_secret_value(),
            "OPENAI_EMBEDDING_MODEL": self.OPENAI_EMBEDDING_MODEL,
        }
        validate_required_fields(
            required_fields, "{field}" + f" must be set for '{self.PROVIDER}' provider"
        )

        return self
