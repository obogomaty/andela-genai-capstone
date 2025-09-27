from typing import Annotated

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.enums import VectorStoreProvider, ChromaMode
from .utils import validate_required_fields


class VectorStoreSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROVIDER: Annotated[
        VectorStoreProvider,
        Field(alias="VECTOR_STORE_PROVIDER", default=VectorStoreProvider.CHROMA),
    ]
    COLLECTION_NAME: Annotated[str, Field(alias="VECTOR_COLLECTION_NAME", default="study-notes")]

    CHROMA_MODE: Annotated[ChromaMode, Field(default=ChromaMode.IN_MEMORY)]
    CHROMA_API_KEY: Annotated[SecretStr, Field(default="")]
    CHROMA_TENANT: Annotated[str, Field(default="")]
    CHROMA_DATABASE: Annotated[str, Field(default="")]
    CHROMA_PERSISTENT_DIR: Annotated[str, Field(default="")]

    @model_validator(mode="after")
    def validate_chroma_config(self):
        if self.PROVIDER == VectorStoreProvider.CHROMA:
            return self._validate_chroma()

        return self

    def _validate_chroma(self):
        if self.CHROMA_MODE == ChromaMode.CLOUD:
            required_fields = {
                "CHROMA_API_KEY": self.CHROMA_API_KEY.get_secret_value(),
                "CHROMA_TENANT": self.CHROMA_TENANT,
                "CHROMA_DATABASE": self.CHROMA_DATABASE,
            }
            validate_required_fields(
                required_fields,
                "{field}" + f" must be set when CHROMA_MODE is '{self.CHROMA_MODE}'",
            )

        elif self.CHROMA_MODE == ChromaMode.PERSISTENT:
            required_fields = {
                "CHROMA_PERSISTENT_DIR": self.CHROMA_PERSISTENT_DIR,
            }
            validate_required_fields(
                required_fields,
                "{field}" + f" must be set when CHROMA_MODE is '{self.CHROMA_MODE}'",
            )

        return self
