from langchain_core.embeddings import Embeddings
from langchain_ollama import OllamaEmbeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_openai import OpenAIEmbeddings

from app.logger import logger
from app.config import AppSettings
from app.enums import EmbeddingProvider

_embedding_model = None


def get_embeddings(settings: AppSettings) -> Embeddings:
    global _embedding_model

    sts = settings.embedding

    if _embedding_model is not None:
        return _embedding_model

    logger.debug("Initializing embedding model")

    match settings.embedding.PROVIDER:
        case EmbeddingProvider.OLLAMA:
            _embedding_model = OllamaEmbeddings(model=sts.OLLAMA_MODEL)

        case EmbeddingProvider.GOOGLE:
            _embedding_model = GoogleGenerativeAIEmbeddings(
                model=sts.GOOGLE_EMBEDDING_MODEL,
                google_api_key=sts.GOOGLE_API_KEY,
                task_type="RETRIEVAL_DOCUMENT",
            )

        case EmbeddingProvider.OPENAI:
            _embedding_model = OpenAIEmbeddings(
                model=sts.OPENAI_EMBEDDING_MODEL,
                openai_api_key=sts.OPENAI_API_KEY,
            )

        case _:
            raise Exception(f"Unknown embedding provider: {settings.embedding.PROVIDER}")

    return _embedding_model
