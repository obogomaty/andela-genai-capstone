from typing import Annotated

from pydantic import (
    Field,
    ByteSize,
    DirectoryPath,
)
from pydantic_settings import BaseSettings, SettingsConfigDict


class UploadSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DIR: Annotated[DirectoryPath, Field(alias="UPLOAD_DIR", default="../data/uploads")]
    MAX_FILE_SIZE: Annotated[ByteSize, Field(alias="UPLOAD_MAX_FILE_SIZE", default="5MiB")]
    ALLOWED_FILES: Annotated[
        set[str], Field(alias="UPLOAD_ALLOWED_FILES", default=[".txt", ".docx", ".pdf", ".md"])
    ]
