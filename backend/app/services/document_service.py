from datetime import datetime
from pathlib import Path
from fastapi import UploadFile, HTTPException, BackgroundTasks
import aiofiles

from langchain_core.documents import Document as LangchainDocument
from langchain_core.vectorstores import VectorStore

from app.logger import logger
from app.models import Document
from app.models.document import DocumentStatus
from app.repositories import CourseRepository, DocumentRepository
from app.config import AppSettings
from app.utils import compute_file_hash, generate_uuid
from app.exceptions import FileValidationException, DocumentNotFoundException
from app import tasks
from app.services.ai.search import BM25Cache

from .kv_store import Store


class DocumentService:
    def __init__(
        self,
        *,
        settings: AppSettings,
        course_repo: CourseRepository,
        document_repo: DocumentRepository,
        doc_store: Store,
        vector_store: VectorStore,
    ):
        self.settings = settings
        self.course_repo = course_repo
        self.document_repo = document_repo
        self.upload_dir = settings.upload.DIR
        self.doc_store = doc_store
        self.vector_store = vector_store

    def _validate_file(self, file: UploadFile) -> None:
        """Validate uploaded file"""
        logger.debug(f"Validating file {file.filename} of size {file.size} bytes")
        max_size = self.settings.upload.MAX_FILE_SIZE
        if file.size and file.size > max_size:
            logger.warning(
                f"File {file.filename} exceeds maximum size of {max_size.human_readable(False)}"
            )

            raise FileValidationException(
                detail=f"File too large. Maximum size is {max_size.human_readable(False)}",
            )

        allowed_types = {
            "application/pdf",
            "text/plain",
            "application/msword",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "text/markdown",
            "text/x-markdown",  # Some systems use this MIME type
        }

        file_extension = file.filename.split(".")[-1].lower()

        is_acceptable_file = file.content_type in allowed_types or (
            file_extension in ["md", "mdx"] and file.content_type == "application/octet-stream"
        )

        if not is_acceptable_file:
            logger.warning(
                f"Unsupported file: name {file.filename} type {file.content_type} file extension {file_extension}"
            )
            raise FileValidationException(
                detail="Invalid file type. Allowed: PDF, TXT, DOC, DOCX, MD. You provided: {file_extension}"
            )

    def _generate_unique_filename(self, original_filename: str) -> str:
        """Generate unique filename with timestamp and UUID"""
        file_extension = Path(original_filename).suffix
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"{timestamp}-{generate_uuid()}{file_extension}"

    async def _save_file_to_disk(self, file: UploadFile, file_path: Path) -> bytes:
        """Save uploaded file to disk and return content"""
        try:
            content = await file.read()
            async with aiofiles.open(file_path, "wb") as f:
                await f.write(content)
            return content
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    def _queue_task(self, document: Document, background_tasks: BackgroundTasks) -> None:
        """Queue document processing task"""
        task_input = tasks.build_process_document_request(document)
        background_tasks.add_task(tasks.process_document, task_input)

    async def _update_existing_document(
        self,
        document: Document,
        unique_filename: str,
        content: bytes,
        file_hash: str,
        content_type: str,
        background_tasks: BackgroundTasks,
    ) -> Document:
        """Update existing document with new file data"""
        logger.info(f"Updating existing document {document.id}")
        document.storage_key = unique_filename
        document.file_size = len(content)
        document.file_hash = file_hash
        document.content_type = content_type
        document.status = DocumentStatus.PENDING

        await self.document_repo.update(
            document.id,
            document.model_dump(exclude=["id", "updated_at"]),
        )

        self._queue_task(document, background_tasks)
        return document

    async def _create_new_document(
        self,
        course_id: str,
        user_id: str,
        unique_filename: str,
        original_filename: str,
        content: bytes,
        file_hash: str,
        content_type: str,
        background_tasks: BackgroundTasks,
    ) -> Document:
        """Create new document"""
        logger.info(f"Creating a new document {original_filename}")
        document = Document(
            course_id=course_id,
            user_id=user_id,
            storage_key=unique_filename,
            filename=original_filename,
            file_size=len(content),
            file_hash=file_hash,
            content_type=content_type,
        )

        await self.document_repo.create(document)
        self._queue_task(document, background_tasks)
        return document

    async def upload_document(
        self, course_id: str, user_id: str, file: UploadFile, background_tasks: BackgroundTasks
    ) -> Document:
        """Upload and save document"""
        self._validate_file(file)

        # Verify course ownership
        course = await self.course_repo.get_by_id_and_user(course_id, user_id)
        if course is None:
            raise HTTPException(status_code=404, detail="Course not found")

        unique_filename = self._generate_unique_filename(file.filename)
        file_path = self.upload_dir / unique_filename

        file_hash = compute_file_hash(file)
        await file.seek(0)

        logger.debug(f"Computed hash for file {file.filename} {file_hash}")

        # Check for duplicate by hash
        existing_by_hash = await self.document_repo.get_by_course_id_and_file_hash(
            course_id, file_hash
        )
        if existing_by_hash is not None:
            raise HTTPException(status_code=409, detail="Document already exists")

        content = await self._save_file_to_disk(file, file_path)

        existing_by_name = await self.document_repo.get_by_course_id_and_filename(
            course_id, file.filename
        )

        if existing_by_name:
            return await self._update_existing_document(
                existing_by_name,
                unique_filename,
                content,
                file_hash,
                file.content_type,
                background_tasks,
            )

        return await self._create_new_document(
            course_id,
            user_id,
            unique_filename,
            file.filename,
            content,
            file_hash,
            file.content_type,
            background_tasks,
        )

    async def delete_document(self, user_id: str, id: str) -> None:
        logger.info("Deleting document", user_id=user_id, id=id)
        doc = await self.document_repo.get_by_owner(user_id, id)
        if doc is None:
            raise DocumentNotFoundException(f"Document with id {id} not found")

        ids, _ = doc.get_child_chunks()

        deleted = await self.vector_store.adelete(ids)
        logger.debug(f"Document deleted from vector store: {deleted}", doc_id=doc.id)

        await self.doc_store.amdelete(doc.parent_chunk_ids)

        await BM25Cache.delete_child_chunks(self.doc_store, doc.id)

        deleted = await self.document_repo.delete(id)
        logger.debug(f"Document deleted from database: {deleted}", doc_id=doc.id)

    async def get_course_documents(self, course_id: str) -> list[Document]:
        """Get all documents for a course"""
        return await self.document_repo.get_by_course_id(course_id)

    async def get_documents_contents(
        self, course_id: str, document_ids: list[str]
    ) -> list[LangchainDocument]:
        """Get specified documents or all course documents contents"""
        if document_ids:
            logger.info(
                "Fetching documents contents by document ids", course_id=course_id, ids=document_ids
            )
            documents = await self.document_repo.get_by_ids_for_course(course_id, document_ids)
        else:
            logger.info("Fetching documents contents by course")
            documents = await self.document_repo.get_by_course_id(course_id)

        contents: list[LangchainDocument] = []
        for index, doc in enumerate(documents):
            logger.debug(
                f"Retrieved parent chunks ids for doc {index + 1}/{len(documents)}: {doc.parent_chunk_ids}"
            )
            ids, metadata = doc.get_parent_chunks()
            b = await self.doc_store.amget(ids)
            z = zip(b, metadata)
            contents.extend(
                [
                    LangchainDocument(page_content=str(byte_content), metadata=metadata)
                    for byte_content, metadata in z
                ]
            )

        return contents
