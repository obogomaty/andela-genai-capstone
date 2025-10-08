import json
import zlib

from langchain_core.documents import Document
from langchain_core.stores import BaseStore

from loguru import logger
# from app.config.redis import redis_client

# from app.services import KeyValStoreService

# store = KeyValStoreService(get_settings()).get_store()


class BM25Cache:
    @staticmethod
    def _get_key(doc_id: str) -> str:
        # return f"bm25:{doc_id}"
        # return f"{doc_id}-bm25"
        return doc_id

    @staticmethod
    async def save_child_chunks(
        # user_id: str,
        # course_id: str,
        store: BaseStore[str, bytes],
        doc_id: str,
        child_chunks: list[Document],
        ttl_seconds: int = 604800,  # 7 days
    ) -> None:
        """Save child chunks to Redis (compressed JSON)."""
        key = BM25Cache._get_key(doc_id)

        # Serialize to JSON
        serializable = [
            {"page_content": doc.page_content, "metadata": doc.metadata} for doc in child_chunks
        ]
        json_data = json.dumps(serializable, ensure_ascii=False)

        # Compress to save memory
        compressed = zlib.compress(json_data.encode("utf-8"))

        await store.amset(list(zip([key], [compressed])))
        # Save to Redis with TTL
        # await redis_client.set(key, compressed, ex=ttl_seconds)

    @staticmethod
    async def delete_child_chunks(
        store: BaseStore[str, bytes],
        doc_id: str,
    ) -> None:
        key = BM25Cache._get_key(doc_id)

        await store.amdelete([key])

    @staticmethod
    async def load_child_chunks(store: BaseStore[str, bytes], doc_id: str) -> list[Document] | None:
        """Load child chunks from Redis."""
        key = BM25Cache._get_key(doc_id)
        # compressed = await redis_client.get(key)
        compressed = await store.amget([key])
        print("TEYP:", type(compressed), len(compressed))
        if not compressed[0]:
            logger.debug(f"No child chunks found for doc_id: {doc_id}")
            return None

        logger.debug(f"Loading child chunks for doc_id: {doc_id}")
        logger.debug(compressed)
        if not compressed:
            return None

        try:
            # Decompress and parse
            json_data = zlib.decompress(compressed[0]).decode("utf-8")
            data = json.loads(json_data)

            return [
                Document(page_content=item["page_content"], metadata=item["metadata"])
                for item in data
            ]
        except (json.JSONDecodeError, zlib.error, KeyError):
            # Corrupted cache — delete
            # await redis_client.delete(key)
            return None

    @staticmethod
    async def extend_ttl(user_id: str, course_id: str, ttl_seconds: int = 604800) -> None:
        """Extend TTL on access (optional)."""
        _ = BM25Cache._get_key(course_id)
        # await redis_client.expire(key, ttl_seconds)
