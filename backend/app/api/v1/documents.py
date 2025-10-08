from typing import Annotated

from fastapi import APIRouter, Depends, BackgroundTasks, status
from fastapi.responses import JSONResponse

from app.dependencies import get_current_user, get_document_repository, get_document_service
from app.models import User
from app.services import DocumentService
from app.services.ai.indexing import DocumentProcessInput
from app.tasks import document_processor
from app.repositories import DocumentRepository
from app.exceptions import DocumentNotFoundException

router = APIRouter(prefix="/documents", tags=["documents"])

DocumentServiceDep = Annotated[DocumentService, Depends(get_document_service)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]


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
        input = DocumentProcessInput(doc_id=id, course_id=doc.course_id, user_id=current_user.id)
        background_tasks.add_task(document_processor.process_document, input)

    return JSONResponse(
        status_code=status,
        content={"message": message, "status": doc.status},
    )


@router.delete("/{id}", summary="Delete document", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    id: str,
    background_tasks: BackgroundTasks,
    service: DocumentServiceDep,
    current_user: CurrentUserDep,
):
    try:
        await service.delete_document(user_id=current_user.id, id=id)
    except DocumentNotFoundException:
        return JSONResponse(
            status_code=404,
            content={"message": "Document not found"},
        )
    except Exception:
        return JSONResponse(
            status_code=500,
            content={"message": "Internal server error"},
        )
