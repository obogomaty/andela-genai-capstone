from sqlmodel import Field, Index

from .base import BaseModel


class Document(BaseModel, table=True):
    __tablename__ = "documents"
    __table_args__ = (Index("ix_documents_user_id", "user_id", "filename"),)

    user_id: str = Field(foreign_key="users.id", nullable=False)
    course_id: str = Field(foreign_key="courses.id", nullable=False)
    filename: str
    original_filename: str
    file_size: int
    content_type: str
