import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException

from app.logger import logger
from app.models import Document
from app.repositories import CourseRepository, DocumentRepository
from app.config import AppSettings


class DocumentService:
    def __init__(
        self,
        settings: AppSettings,
        course_repo: CourseRepository,
        document_repo: DocumentRepository,
    ):
        self.settings = settings
        self.course_repo = course_repo
        self.document_repo = document_repo
        self.upload_dir = settings.UPLOAD_DIR

    def _validate_file(self, file: UploadFile) -> None:
        """Validate uploaded file"""

        logger.debug(f"Validating file {file.filename} of size {file.size} bytes")
        max_size = self.settings.UPLOAD_MAX_FILE_SIZE
        if file.size and file.size > max_size:
            logger.warning(
                f"File {file.filename} exceeds maximum size of {max_size.human_readable(False)}"
            )
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size is {max_size.human_readable(False)}",
            )

        # Check file type
        allowed_types = {
            "application/pdf",
            "text/plain",
            "application/msword",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "text/markdown",
        }

        if file.content_type not in allowed_types:
            logger.warning(f"Unsupported file type {file.filename}")
            raise HTTPException(
                status_code=400, detail="Invalid file type. Allowed: PDF, TXT, DOC, DOCX, MD"
            )

    async def upload_document(self, course_id: str, user_id: str, file: UploadFile) -> Document:
        """Upload and save document"""
        self._validate_file(file)

        # Generate unique filename
        file_extension = Path(file.filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = self.upload_dir / unique_filename

        # Check if course is for the user
        course = await self.course_repo.get_by_id_and_user(course_id, user_id)
        if course is None:
            raise HTTPException(status_code=404, detail="Course not found")

        # Save file to disk
        try:
            content = await file.read()
            with open(file_path, "wb") as f:
                f.write(content)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

        # Create document record
        document = Document(
            course_id=course_id,
            user_id=user_id,
            filename=unique_filename,
            original_filename=file.filename,
            file_size=len(content),
            content_type=file.content_type,
        )

        return await self.document_repo.create(document)

    async def get_course_documents(self, course_id: str) -> list[Document]:
        """Get all documents for a course"""
        return await self.document_repo.get_by_course_id(course_id)
