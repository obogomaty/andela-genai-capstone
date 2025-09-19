from typing import Annotated

from fastapi import APIRouter, Depends, Query, HTTPException
from langchain_core.documents import Document

from app.config import get_settings, AppSettings
from app.services.ai.indexing import query_index

router = APIRouter(prefix="/vectorstore", tags=["vector store"])


@router.get("/query", tags=["vector store"], summary="Query the vector store")
async def query_document(
    query: str,
    settings: Annotated[AppSettings, Depends(get_settings)],
    course_id: Annotated[str | None, Query(description="Course ID")] = None,
    limit: Annotated[int, Query(ge=1, le=20, description="Number of results to return")] = 5,
) -> list[tuple[Document, float]]:
    if settings.APP_ENV in ["prod", "production"]:
        raise HTTPException(status_code=403, detail="Not allowed in production")

    return query_index(query, limit, course_id)
