from typing import Annotated

from fastapi import APIRouter, Depends, BackgroundTasks
from fastapi.responses import JSONResponse

from app.dependencies import get_current_user, get_document_repository
from app.models.user import User
from app.services.ai.indexing import DocumentProcessInput
from app.tasks import document_processor
from app.repositories import DocumentRepository

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post(
    "/{id}/process",
    deprecated=True,
    summary="Index document into the vector store",
    description="This will be deprecated in the future as document processing happens on upload",
)
async def process_document(
    id: str,
    background_tasks: BackgroundTasks,
    document_repo: Annotated[DocumentRepository, Depends(get_document_repository)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    doc = await document_repo.get(id=id)

    if doc is None:
        return JSONResponse(
            status_code=404,
            content={"message": "Document not found"},
        )

    if doc.user_id != current_user.id:
        return JSONResponse(
            status_code=403,
            content={"message": "Document not owned by user"},
        )

    status = 200
    message = "Document already processed or is being processed"
    if doc.is_processable():
        status = 202
        message = "Document queued for processing"
        req = DocumentProcessInput(doc_id=id, course_id=doc.course_id, user_id=current_user.id)
        background_tasks.add_task(document_processor.process_document, req, document_repo)

    return JSONResponse(
        status_code=status,
        content={"message": message, "status": doc.status},
    )
