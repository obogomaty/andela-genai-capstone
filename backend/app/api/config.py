from typing import Annotated, Literal, cast

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ByteSize, Field

from app.config import AppSettings
from app.dependencies import get_settings

router = APIRouter(prefix="/config")

Mode = Literal["demo", "normal"]


class UploadConfig(BaseModel):
    allowed_files: set[str] = Field(
        description="The file types that can be uploaded", examples=[[".pdf", ".txt"]]
    )
    max_size_bytes: ByteSize = Field(
        description="The maximum size of a file that can be uploaded", examples=[1024 * 1024 * 10]
    )


class ConfigResponse(BaseModel):
    mode: Mode
    env: str = Field(description="The environment the app is running in", examples=["dev", "prod"])
    upload: UploadConfig


@router.get("", summary="Configurations a client app can use to be smarter")
async def config_handler(settings: Annotated[AppSettings, Depends(get_settings)]) -> ConfigResponse:
    su = settings.upload
    return ConfigResponse(
        mode=cast(Mode, ["demo" if settings.DEMO_MODE else "normal"][0]),
        env=settings.APP_ENV,
        upload=UploadConfig(allowed_files=su.ALLOWED_FILES, max_size_bytes=su.MAX_FILE_SIZE),
    )
