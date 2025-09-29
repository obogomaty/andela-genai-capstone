from functools import lru_cache
from dotenv import load_dotenv

from .settings import AppSettings, EmbeddingSettings

load_dotenv()


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()


__all__ = ["AppSettings", "EmbeddingSettings"]
