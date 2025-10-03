from app.logger import logger
from app.services.ai.indexing import index_document, DocumentProcessInput
from app.config import get_settings
from app.repositories import DocumentRepository
from app.models import Document
from app.database import async_session


async def process_document(input: DocumentProcessInput):
    async with async_session() as session:
        repo = DocumentRepository(session)
        logger.info(f"Processing document {input.doc_id}")
        await index_document(get_settings(), input, repo)
    # other processing steps here...


def build_process_document_request(doc: Document) -> DocumentProcessInput:
    return DocumentProcessInput(doc_id=doc.id, user_id=doc.user_id, course_id=doc.course_id)
