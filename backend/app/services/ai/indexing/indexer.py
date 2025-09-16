from datetime import datetime
from dataclasses import dataclass
from pathlib import Path

from langchain_core.document_loaders import BaseLoader
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from app.logger import logger
from app.config import get_settings, AppSettings
from ..common import get_vector_store

settings: AppSettings = get_settings()
store = get_vector_store(settings)

d = "/Users/ransfordokpoti/dev/andela/study-notes-ai/data/samples/"
documents: dict[str, str] = {
    "1": d + "nke-10k-2023.pdf",
    "2": d + "wind-power.txt",
}


@dataclass
class DocumentProcessRequest:
    doc_id: str
    user_id: str
    course_id: str


def index_document(req: DocumentProcessRequest):
    """Indexes a document into a vector store."""
    sts = settings.embedding
    started_at = datetime.now()
    try:
        path = Path(documents[req.doc_id])

        logger.info("File type: {}", path.name)

        loader = _get_loader(path)
        docs = loader.load()

        if sts.MAX_INDEX_PAGES > 0:
            docs = docs[: max(len(docs), sts.MAX_INDEX_PAGES)]

        _update_metadata(req, path, docs)

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=sts.CHUNK_SIZE,
            chunk_overlap=sts.CHUNK_OVERLAP,
            add_start_index=True,
        )
        all_splits = text_splitter.split_documents(docs)

        logger.debug("Chunks: {}", len(all_splits))

        store.delete(where={"doc_id": req.doc_id})
        store.add_documents(documents=all_splits)

        elapsed_time_seconds = (datetime.now() - started_at).total_seconds()
        logger.info("Done indexing document {} in {} seconds", path.name, elapsed_time_seconds)
    except Exception as e:
        elapsed_time_seconds = (datetime.now() - started_at).total_seconds()
        logger.error(
            "Error indexing document {} in {} seconds: {}", path.name, elapsed_time_seconds, e
        )


def _get_loader(file_path: Path) -> BaseLoader:
    """Get appropriate loader based on file type."""
    ext = file_path.suffix.lower()
    if ext == ".pdf":
        return PyPDFLoader(file_path)
    elif ext == ".txt":
        return TextLoader(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def _update_metadata(req: DocumentProcessRequest, file_path: Path, docs: list[Document]):
    """Updates metadata to a document."""
    for doc in docs:
        logger.debug("Processing document: {}", doc.metadata["source"])

        doc.metadata["source"] = file_path.name
        doc.metadata["doc_id"] = req.doc_id
        doc.metadata["user_id"] = req.user_id
        doc.metadata["course_id"] = req.course_id
