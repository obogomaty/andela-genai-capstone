from enum import StrEnum

from datetime import datetime

from sqlmodel import Field, Index, Column, Enum as SQLEnum, UniqueConstraint

from .base import BaseModel


class DocumentStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Document(BaseModel, table=True):
    __tablename__ = "documents"
    __table_args__ = (
        Index("ix_documents_user_id", "user_id", "filename"),
        UniqueConstraint("course_id", "file_hash", name="unq_course_file_hash"),
        UniqueConstraint("course_id", "original_filename", name="unq_course_original_filename"),
    )

    user_id: str = Field(foreign_key="users.id", nullable=False)
    course_id: str = Field(foreign_key="courses.id", nullable=False)
    filename: str
    original_filename: str
    file_size: int
    file_hash: str = Field(max_digits=64, nullable=False)
    content_type: str

    status: DocumentStatus = Field(
        default=DocumentStatus.PENDING, sa_column=Column(SQLEnum(DocumentStatus), nullable=False)
    )
    processed_at: datetime | None = Field(default=None)

    def is_processable(self) -> bool:
        return self.status in [DocumentStatus.PENDING, DocumentStatus.FAILED]
