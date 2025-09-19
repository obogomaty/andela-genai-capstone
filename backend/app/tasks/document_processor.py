from app.logger import logger
from app.services.ai.indexing import index_document, DocumentProcessRequest
from app.config import get_settings
from app.repositories import DocumentRepository


async def process_document(req: DocumentProcessRequest, repo: DocumentRepository):
    logger.info(f"Processing document {req.doc_id}")
    await index_document(get_settings(), req, repo)
    # other processing steps here...
