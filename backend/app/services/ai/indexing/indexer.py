from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Any
from pathlib import Path

from langchain_core.document_loaders import BaseLoader
from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain.storage import LocalFileStore

from loguru import logger

from app.config import get_settings, AppSettings, EmbeddingSettings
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
    settings: AppSettings, input: DocumentProcessInput, repo: DocumentRepository
) -> None:
    """Indexes a document into a vector store."""
    sts = settings.embedding
    started_at = datetime.now()

    path = Path(settings.DATA_DIR.resolve(), "docstore")
    path.mkdir(parents=True, exist_ok=True)
    logger.debug(f"Document storage path: {path}")
    doc_store = LocalFileStore(path)

    doc, path = None, None

    try:
        doc, path = await _get_document(input.doc_id, repo)

        if doc is None:
            logger.error("Document not found", doc_id=input.doc_id)
            return

        doc.status = DocumentStatus.PROCESSING
        doc = await repo.update(doc.id, doc.model_dump(exclude={"id", "created_at", "updated_at"}))

        logger.debug(doc)

        loader = _get_loader(path)
        docs = loader.load()

        if sts.MAX_INDEX_PAGES > 0:
            docs = docs[: min(len(docs), sts.MAX_INDEX_PAGES)]

        _update_metadata(input, doc.filename, docs)
        parent_ids, parent_chunks = _split_into_parents(settings.embedding, input.doc_id, docs)

        doc_store.mset(
            list(zip(parent_ids, [bytes(p.page_content, "utf-8") for p in parent_chunks]))
        )

        child_chunks = _split_into_children(settings.embedding, parent_chunks)

        logger.debug("Parent metadata: {}", parent_chunks[0].metadata)
        logger.debug("Child metadata: {}", child_chunks[0].metadata)

        _ = store.delete(where={"doc_id": input.doc_id})
        _ = store.add_documents(documents=child_chunks)

        logger.debug("Parent chunk IDs: {}", parent_ids)

        doc.parent_chunk_ids = parent_ids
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
        doc.processed_at = datetime.now(timezone.utc)
        doc = await repo.update(doc.id, doc.model_dump(exclude={"id", "created_at", "updated_at"}))


def _split_into_children(
    settings: EmbeddingSettings, parent_chunks: list[Document]
) -> list[Document]:
    child_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        add_start_index=True,
    )

    chunks: list[Document] = []
    for _, p in enumerate(parent_chunks):
        children = child_splitter.split_documents([p])
        # child_chunks.extend(children)
        for _, c in enumerate(children):
            c.metadata.pop("id", None)
            c.metadata.update(
                {
                    "parent_id": p.metadata["id"],
                    "total_chunks": len(children),
                }
            )
            chunks.append(c)

    return chunks


def _split_into_parents(
    settings: EmbeddingSettings, uploaded_doc_id: str, docs: list[Document]
) -> tuple[list[str], list[Document]]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE * 3,
        chunk_overlap=0,
        separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""],
    )

    ids: list[str] = []
    chunks = splitter.split_documents(docs)
    for i, p in enumerate(chunks):
        id = f"{uploaded_doc_id}_{i}"
        p.metadata.update(
            {
                # "doc_id": req.doc_id,
                "id": id,
                # "parent_id": parent_id,
                # "chunk_index": i,
                # "total_chunks": len(parent_chunks),
            }
        )
        ids.append(id)
    return ids, chunks


def query_index(query: str, limit: int, course_id: str | None = None):
    args: dict[str, Any] = {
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

    path = Path(settings.upload.DIR.resolve(), doc.storage_key)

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


def _update_metadata(input: DocumentProcessInput, source: str, docs: list[Document]) -> None:
    """Updates metadata to a document."""
    for doc in docs:
        logger.debug("Processing document: {}", doc.metadata["source"])
        preserve_keys = ["page", "total_pages"]

        unwanted_keys = doc.metadata.keys() - preserve_keys
        logger.debug("Removing keys: {}", unwanted_keys)
        for key in unwanted_keys:
            doc.metadata.pop(key, None)

        doc.metadata.update(
            {
                "source": source,
                "doc_id": input.doc_id,
                "user_id": input.user_id,
                "course_id": input.course_id,
            }
        )
