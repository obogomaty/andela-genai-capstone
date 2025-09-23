from datetime import datetime
from dataclasses import dataclass
from pathlib import Path

from langchain_core.document_loaders import BaseLoader
from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from loguru import logger

from app.config import get_settings, AppSettings
from app.repositories import DocumentRepository
from app.models.document import DocumentStatus
from app import models
from ..common import get_vector_store

settings = get_settings()
store = get_vector_store(settings)

# File extension to loader mapping for extensibility
LOADER_MAPPING: dict[str, type[BaseLoader]] = {
    ".pdf": PyPDFLoader,
    ".txt": TextLoader,
    ".md": UnstructuredMarkdownLoader,
}


@dataclass
class DocumentProcessInput:
    doc_id: str
    user_id: str
    course_id: str


async def index_document(
    settings: AppSettings, req: DocumentProcessInput, repo: DocumentRepository
) -> None:
    """Indexes a document into a vector store."""
    sts = settings.embedding
    started_at = datetime.now()

    # logger.debug("Fetching document {}...", req.doc_id)
    # doc = await repo.get(req.doc_id)

    # if doc is None:
    #     logger.error("Document not found {}", req)
    #     return
    doc, path = None, None

    try:
        doc, path = await _get_document(req.doc_id, repo)
        # doc = docx
        if doc:
            doc.status = DocumentStatus.PROCESSING
        if doc:
            doc = await repo.update(
                doc.id, doc.model_dump(exclude={"id", "created_at", "updated_at"})
            )

        logger.debug(doc)

        loader = _get_loader(path)
        docs = loader.load()

        if sts.MAX_INDEX_PAGES > 0:
            docs = docs[: min(len(docs), sts.MAX_INDEX_PAGES)]

        _update_metadata(req, doc.original_filename, docs)

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=sts.CHUNK_SIZE,
            chunk_overlap=sts.CHUNK_OVERLAP,
            add_start_index=True,
        )
        all_splits = text_splitter.split_documents(docs)

        logger.debug("Document {} # Chunks: {}", path.name, len(all_splits))

        _ = store.delete(where={"doc_id": req.doc_id})
        _ = store.add_documents(documents=all_splits)

        doc.status = DocumentStatus.COMPLETED
        path.unlink(missing_ok=True)

        elapsed_time_seconds = (datetime.now() - started_at).total_seconds()
        logger.info("Done indexing document {} in {} seconds", path.name, elapsed_time_seconds)
    except Exception as e:
        elapsed_time_seconds = (datetime.now() - started_at).total_seconds()
        logger.error("Error indexing document. Error: {}", str(e))
        if doc:
            doc.status = DocumentStatus.FAILED

    if doc:
        doc = await repo.update(doc.id, doc.model_dump(exclude={"id", "created_at", "updated_at"}))


def query_index(query: str, limit: int, course_id: str | None = None):
    args = {
        "query": query,
        "k": limit,
    }
    if course_id:
        args["filter"] = {}
        args["filter"]["course_id"] = course_id

    return store.similarity_search_with_score(**args)


async def _get_document(
    doc_id: str, repo: DocumentRepository
) -> tuple[models.Document | None, Path]:
    """Get a document by ID."""
    doc = await repo.get(doc_id)

    if doc is None:
        raise Exception(f"Document {doc_id} not found")

    path = Path(settings.UPLOAD_DIR.resolve(), doc.filename)

    if not path.exists():
        raise Exception(f"Document {doc_id} file {path} not found")

    return doc, path


def _get_loader(file_path: Path) -> BaseLoader | None:
    """Get appropriate loader based on file type."""
    ext = file_path.suffix.lower()
    loader_cls = LOADER_MAPPING.get(ext)
    if loader_cls is None:
        raise ValueError(f"Unsupported file type: {ext}")

    return loader_cls(file_path)


def _update_metadata(req: DocumentProcessInput, source: str, docs: list[Document]) -> None:
    """Updates metadata to a document."""
    for doc in docs:
        logger.debug("Processing document: {}", doc.metadata["source"])

        doc.metadata["source"] = source
        doc.metadata["doc_id"] = req.doc_id
        doc.metadata["user_id"] = req.user_id
        doc.metadata["course_id"] = req.course_id
