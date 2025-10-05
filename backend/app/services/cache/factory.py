from app.config import AppSettings

from app.enums import CacheProvider
from .base import CacheService
from .providers.memory import MemoryCache
from .providers.null import NullCache

_cache: CacheService | None = None


def create_cache_service(settings: AppSettings) -> CacheService:
    global _cache

    sts = settings.cache
    if _cache is not None:
        return _cache

    if sts.PROVIDER == CacheProvider.MEMORY:
        _cache = MemoryCache()
    elif sts.PROVIDER == CacheProvider.NONE:
        _cache = NullCache()
    else:
        raise ValueError(f"Unsupported cache provider: {sts.PROVIDER}")

    return _cache
