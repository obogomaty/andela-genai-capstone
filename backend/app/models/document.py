from enum import StrEnum
from datetime import datetime
from typing import Any

from sqlmodel import Field, Index, Column, Enum as SQLEnum, UniqueConstraint, JSON
from sqlalchemy.ext.mutable import MutableDict

from app.enums import DocumentStatus
from .base import BaseModel


class MetadataKeys(StrEnum):
    PARENT_CHUNK_IDS = "parent_chunk_ids"
    PARENT_CHUNK_METADATA = "parent_chunk_metadata"
    CHILD_CHUNK_IDS = "child_chunk_ids"
    CHILD_CHUNK_METADATA = "child_chunk_metadata"


class Document(BaseModel, table=True):
    __tablename__ = "documents"
    __table_args__ = (
        Index("ix_documents_user_id", "user_id", "filename"),
        UniqueConstraint("course_id", "file_hash", name="unq_course_file_hash"),
        UniqueConstraint("course_id", "filename", name="unq_course_filename"),
    )

    user_id: str = Field(foreign_key="users.id", nullable=False)
    course_id: str = Field(foreign_key="courses.id", nullable=False)
    # FIXME: Rename to storage_key
    storage_key: str
    filename: str
    file_size: int
    file_hash: str = Field(max_digits=64, nullable=False)
    content_type: str

    status: DocumentStatus = Field(
        default=DocumentStatus.PENDING, sa_column=Column(SQLEnum(DocumentStatus), nullable=False)
    )
    processed_at: datetime | None = Field(default=None)
    metadata_: dict[str, Any] = Field(default={}, sa_column=Column(MutableDict.as_mutable(JSON)))

    def is_processable(self) -> bool:
        return self.status in [DocumentStatus.PENDING, DocumentStatus.FAILED]

    @property
    def parent_chunk_ids(self) -> list[str]:
        return self.metadata_.get(MetadataKeys.PARENT_CHUNK_IDS, [])

    @parent_chunk_ids.setter
    def parent_chunk_ids(self, chunk_ids: list[str]) -> None:
        self.metadata_[MetadataKeys.PARENT_CHUNK_IDS] = chunk_ids

    def set_parent_chunks(self, ids: list[str], metadata: dict[str, Any]):
        self.metadata_[MetadataKeys.PARENT_CHUNK_IDS] = ids
        self.metadata_[MetadataKeys.PARENT_CHUNK_METADATA] = metadata

    def get_parent_chunks(self) -> tuple[list[str], list[dict[str, Any]]]:
        ids = self.metadata_.get(MetadataKeys.PARENT_CHUNK_IDS, [])
        metadata = self.metadata_.get(MetadataKeys.PARENT_CHUNK_METADATA, [])
        return ids, metadata

    def set_child_chunks(self, ids: list[str], metadata: dict[str, Any] | None = None):
        self.metadata_[MetadataKeys.CHILD_CHUNK_IDS] = ids
        self.metadata_[MetadataKeys.CHILD_CHUNK_METADATA] = metadata or []

    def get_child_chunks(self) -> tuple[list[str], list[dict[str, Any]]]:
        ids = self.metadata_.get(MetadataKeys.CHILD_CHUNK_IDS, [])
        metadata = self.metadata_.get(MetadataKeys.CHILD_CHUNK_METADATA, [])
        return ids, metadata
