from pathlib import Path
from typing import TypeAlias

from langchain_core.stores import BaseStore
from langchain.storage import LocalFileStore

from app.logger import logger
from app.config import AppSettings

Store: TypeAlias = BaseStore[str, bytes]


class KeyValStoreService:
    def __init__(
        self,
        settings: AppSettings,
    ):
        self.settings = settings

    def get_store(self) -> Store:
        path = Path(self.settings.DATA_DIR.resolve(), "docstore")
        path.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Key-Value storage path: {path}")

        return LocalFileStore(path)
