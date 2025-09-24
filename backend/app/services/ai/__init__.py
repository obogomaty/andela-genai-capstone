from app.config import AppSettings
from .common import get_embeddings, get_vector_store, get_llm


def init_services(settings: AppSettings):
    get_embeddings(settings)
    get_vector_store(settings)
    get_llm(settings)
