from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.dependencies import get_current_user
from app.models.user import User
from app.tasks.document_processor import enqueue_document_processing, DocumentProcessRequest

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/{id}/process")
async def process_document(id: str, current_user: User = Depends(get_current_user)):
    # Get document, validate it is for the user, check if it needs processing

    status = 202
    can_process = True
    if can_process:
        req = DocumentProcessRequest(doc_id=id, course_id="1", user_id=current_user.id)
        enqueue_document_processing(req)

    return JSONResponse(
        status_code=status,
        content={"message": "Document processing queued"},
    )
