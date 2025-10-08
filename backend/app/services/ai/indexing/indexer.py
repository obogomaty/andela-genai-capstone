from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Any
from pathlib import Path

from langchain_core.document_loaders import BaseLoader
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
    Docx2txtLoader,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from loguru import logger

from app.config import get_settings, AppSettings, EmbeddingSettings
from app.services.kv_store import KeyValStoreService
from app.repositories import DocumentRepository
from app.models.document import DocumentStatus
from app import models
from app.utils import generate_uuid

from app.telemetry.metrics import (
    record_document_indexing_start,
    record_document_indexing_success,
    record_document_indexing_failure,
)

from ..common import get_vector_store
from ..search import BM25Cache

settings = get_settings()
vector_store = get_vector_store(settings)

# File extension to loader mapping for extensibility
LOADER_MAPPING: dict[str, type[BaseLoader]] = {
    ".pdf": PyPDFLoader,
    ".txt": TextLoader,
    ".md": UnstructuredMarkdownLoader,
    ".docx": Docx2txtLoader,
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

    doc_store = KeyValStoreService(settings).get_store()

    doc, file_path = None, None
    file_type = ""

    try:
        doc, file_path = await _get_document(input.doc_id, repo)
        file_type = file_path.suffix.lower().split(".")[1]

        record_document_indexing_start(file_type)

        doc.status = DocumentStatus.PROCESSING
        # doc = await repo.update(doc.id, doc.model_dump(exclude={"id", "created_at", "updated_at"}))
        doc = await repo.update(doc.id, {"status": DocumentStatus.PROCESSING})

        loader = _get_loader(file_path)
        docs = _get_valid_documents(sts, loader.load())

        _update_metadata(input, doc.filename, docs)
        parent_ids, parent_chunks = _split_into_parents(settings.embedding, input.doc_id, docs)
        keys_to_copy = ["source", "page"]
        parent_metadata = [
            {
                key: p.metadata[key]
                for p in parent_chunks
                for key in p.metadata.keys()
                if key in keys_to_copy
            }
        ]

        logger.debug("Parent metadata: {}", parent_metadata)

        doc_store.mset(
            list(zip(parent_ids, [bytes(p.page_content, "utf-8") for p in parent_chunks]))
        )

        child_ids, child_chunks = _split_into_children(settings.embedding, parent_chunks)

        logger.debug("Parent metadata: {}", parent_chunks[0].metadata)
        logger.debug("Child metadata: {}", child_chunks[0].metadata)

        await BM25Cache.save_child_chunks(
            store=doc_store, doc_id=input.doc_id, child_chunks=child_chunks
        )
        # serializable = [
        #     {"page_content": doc.page_content, "metadata": doc.metadata} for doc in child_chunks
        # ]
        # json_data = json.dumps(serializable, ensure_ascii=False)

        # # Compress to save memory
        # compressed = zlib.compress(json_data.encode("utf-8"))
        # doc_store.mset(list(zip([f"{input.doc_id}_children_2"], [compressed])))
        _ = vector_store.delete(where={"doc_id": input.doc_id})
        child_ids = vector_store.add_documents(documents=child_chunks)

        logger.debug("Parent chunk IDs: {}", parent_ids)
        # doc.parent_chunk_ids = parent_ids
        doc.set_parent_chunks(parent_ids, parent_metadata)
        doc.set_child_chunks(child_ids)
        doc.status = DocumentStatus.COMPLETED

        file_path.unlink(missing_ok=True)

        duration_seconds = (datetime.now() - started_at).total_seconds()
        record_document_indexing_success(file_type=file_type, duration_seconds=duration_seconds)
        logger.info(
            "Done indexing document {} in Duration {} sec", file_path.name, duration_seconds
        )

    except Exception as e:
        duration_seconds = (datetime.now() - started_at).total_seconds()
        record_document_indexing_failure(file_type=file_type, error_type="unknown")

        logger.error(
            "Error indexing document. Error: {} Duration: {} sec", str(e), duration_seconds
        )
        if doc:
            doc.status = DocumentStatus.FAILED

    if doc:
        doc.processed_at = datetime.now(timezone.utc)
        doc = await repo.update(doc.id, doc.model_dump(exclude={"id", "created_at", "updated_at"}))


def _get_valid_documents(settings: EmbeddingSettings, documents: list[Document]) -> list[Document]:
    limit_pages = settings.MAX_INDEX_PAGES > 0
    if limit_pages:
        return documents[: min(len(documents), settings.MAX_INDEX_PAGES)]

    return documents


def _split_into_children(
    settings: EmbeddingSettings, parent_chunks: list[Document]
) -> tuple[list[str], list[Document]]:
    child_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        add_start_index=True,
    )

    chunks: list[Document] = []
    ids: list[str] = []
    for _, p in enumerate(parent_chunks):
        children = child_splitter.split_documents([p])
        # child_chunks.extend(children)
        for _, c in enumerate(children):
            id = generate_uuid()
            ids.append(id)
            c.metadata.pop("id", None)
            c.metadata.update(
                {
                    "id": id,
                    "parent_id": p.metadata["id"],
                    "total_chunks": len(children),
                }
            )
            chunks.append(c)

    return ids, chunks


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
                "id": id,
            }
        )
        ids.append(id)
    return ids, chunks


def query_index(query: str, limit: int, course_id: str | None = None):
    args: dict[str, Any] = {
        "query": query,
        "k": limit,
    }
    args["filter"] = {}

    if course_id:
        args["filter"]["course_id"] = course_id

    return vector_store.similarity_search_with_score(**args)


async def _get_document(doc_id: str, repo: DocumentRepository) -> tuple[models.Document, Path]:
    """Get a document by ID."""
    doc = await repo.get(doc_id)

    if doc is None:
        raise Exception(f"Document {doc_id} not found")

    path = Path(settings.upload.DIR.resolve(), doc.storage_key)

    if not path.exists():
        raise Exception(f"Document {doc_id} file {path} not found")

    return doc, path


def _get_loader(file_path: Path) -> BaseLoader:
    """Get appropriate loader based on file type."""
    ext = file_path.suffix.lower()
    loader_cls = LOADER_MAPPING.get(ext)
    if loader_cls is None:
        raise ValueError(f"Unsupported file type: {ext}. No loader available")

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
