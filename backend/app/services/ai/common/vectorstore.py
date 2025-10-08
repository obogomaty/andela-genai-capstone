from langchain_chroma import Chroma
from langchain_core.vectorstores import VectorStore

from app.logger import logger
from app.config import AppSettings
from app.enums import VectorStoreProvider, ChromaMode
from .embeddings import get_embeddings

_store_client: VectorStore | None = None


# TODO: rename to create_vector_store
def get_vector_store(settings: AppSettings) -> VectorStore:
    global _store_client

    sts = settings.vectorstore
    if _store_client is not None:
        return _store_client

    if sts.PROVIDER == VectorStoreProvider.CHROMA:
        _store_client = _get_chroma_client(settings)
    else:
        raise Exception(f"Unsupported vector database: {sts.PROVIDER}")

    return _store_client


def _get_chroma_client(settings: AppSettings) -> VectorStore:
    sts = settings.vectorstore
    logger.info("Creating a Chroma client in {} mode", sts.CHROMA_MODE)

    kwargs = {
        "collection_name": f"{sts.COLLECTION_NAME}-{settings.embedding.PROVIDER}",
        "embedding_function": get_embeddings(settings),
    }

    if sts.CHROMA_MODE == ChromaMode.CLOUD:
        kwargs["chroma_cloud_api_key"] = sts.CHROMA_API_KEY.get_secret_value()
        kwargs["tenant"] = sts.CHROMA_TENANT
        kwargs["database"] = sts.CHROMA_DATABASE
    elif sts.CHROMA_MODE == ChromaMode.PERSISTENT:
        kwargs["persist_directory"] = sts.CHROMA_PERSISTENT_DIR

    return Chroma(**kwargs)
