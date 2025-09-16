from concurrent.futures import ThreadPoolExecutor

from app.logger import logger
from app.services.ai.indexing import index_document, DocumentProcessRequest


executor = ThreadPoolExecutor(max_workers=4)  # Limit concurrent jobs


def process_document(req: DocumentProcessRequest):
    logger.info(f"Processing document {req.doc_id}")
    index_document(req)
    # other processing steps here...


def enqueue_document_processing(req: DocumentProcessRequest):
    # Enqueue the document processing task
    logger.info(f"Queuing document {req.doc_id} for processing")
    executor.submit(process_document, req)

    pass
