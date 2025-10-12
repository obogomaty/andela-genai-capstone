from datetime import datetime
from typing import Annotated, Any

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    UploadFile,
    File,
    BackgroundTasks,
)
from pydantic import BaseModel, Field

from app.logger import logger
from app.dependencies import get_current_user
from app.models import User, LearningActivity
from app.dependencies import (
    get_course_service,
    get_document_service,
    LearningActivityServiceDep,
    CurrentUserDep,
    FlashcardGeneratorDep,
    MCQGeneratorDep,
    FillInTheBlankQuestionGeneratorDep,
    TrueFalseQuestionGeneratorDep,
)
from app.services import CourseService, DocumentService
from app.enums import DocumentStatus, LearningActivityType
from app.exceptions import FileValidationException, TokensQuotaExceeded
from app.schemas.learning import GenerationInput
from app.schemas.types import UUID_Path_Param
from app.schemas.pagination import PaginatedResponse, PaginationParamsDep, CursorPaginatedResponse

router = APIRouter(prefix="/courses", tags=["courses"])


class CourseCreateRequest(BaseModel):
    name: str = Field(..., max_length=100, examples=["Biology", "Physics", "Chemistry"])
    educational_level: str = Field(
        ...,
        max_length=100,
        examples=["Primary", "Secondary", "Undergraduate", "Graduate", "General"],
    )
    description: str | None = Field(None, max_length=255, examples=[""])


class CourseResponse(BaseModel):
    id: str
    name: str
    educational_level: str
    description: str | None
    user_id: str


class DocumentResponse(BaseModel):
    id: str
    filename: str
    status: DocumentStatus
    created_at: datetime


class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    storage_key: str
    status: DocumentStatus
    created_at: datetime


@router.get("", response_model=list[CourseResponse], summary="Get courses")
async def get_courses(
    current_user: Annotated[User, Depends(get_current_user)],
    course_service: Annotated[CourseService, Depends(get_course_service)],
    skip: int = 0,
    limit: int = 10,
):
    return await course_service.get_courses(current_user.id, skip=skip, limit=limit)


@router.post("", response_model=CourseResponse, summary="Create a new course")
async def create_course(
    course_data: CourseCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    course_service: Annotated[CourseService, Depends(get_course_service)],
):
    try:
        created_course = await course_service.create_course(
            user_id=current_user.id,
            name=course_data.name,
            educational_level=course_data.educational_level,
            description=course_data.description,
        )
        return CourseResponse.model_validate(created_course.model_dump())
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="It appears the course already exists.",
        )


@router.put("/{id}", response_model=CourseResponse, summary="Update a course")
async def update_course(
    id: str,
    course_data: CourseCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    course_service: Annotated[CourseService, Depends(get_course_service)],
):
    try:
        updated_course = await course_service.update_course(
            course_id=id,
            user_id=current_user.id,
            updates=course_data.model_dump(exclude_unset=True),
        )
        if not updated_course:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
        return CourseResponse.model_validate(updated_course.model_dump())

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="It appears the course already exists.",
        )


@router.get("/{id}", response_model=CourseResponse, summary="Get a course")
async def get_course(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    course_service: Annotated[CourseService, Depends(get_course_service)],
):
    course = await course_service.get_course(user_id=current_user.id, course_id=id)
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    return CourseResponse.model_validate(course.model_dump())


@router.delete("/{id}", summary="Delete a course")
async def delete_course(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    course_service: Annotated[CourseService, Depends(get_course_service)],
):
    success = await course_service.delete_course(course_id=id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    return {"message": "Course deleted successfully"}


@router.post(
    "/{id}/upload",
    summary="Upload a study note",
    tags=["documents"],
    status_code=status.HTTP_202_ACCEPTED,
    response_model=DocumentUploadResponse,
)
async def upload_study_note(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    document_service: Annotated[DocumentService, Depends(get_document_service)],
    file: Annotated[UploadFile, File(...)],
    background_tasks: BackgroundTasks,
):
    """Upload a document to a course"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    try:
        doc = await document_service.upload_document(
            course_id=id, user_id=str(current_user.id), file=file, background_tasks=background_tasks
        )

        return DocumentUploadResponse(
            id=doc.id,
            filename=doc.filename,
            storage_key=doc.storage_key,
            status=doc.status,
            created_at=doc.created_at,
        )

    except FileValidationException as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{id}/documents", tags=["documents"], summary="Get documents for a course")
async def get_course_documents(
    id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    document_service: Annotated[DocumentService, Depends(get_document_service)],
):
    """Get all documents for a course"""
    logger.info(f"Getting documents for course {id}")
    documents = await document_service.get_course_documents(id)

    return [DocumentResponse.model_validate(doc.model_dump()) for doc in documents]


class GenerateInput(BaseModel):
    num_items: int = Field(default=10, ge=1, le=50, description="Number of items to generate")
    type: LearningActivityType = Field(description="Type of learning activity")
    document_ids: list[str] = Field(default=[], description="List of document IDs")


@router.post(
    "/{id}/generate-learning-activities",
    summary="Generate learning activities such as flashcards or multiple choice questions, etc.",
)
async def generate(
    id: str,
    data: GenerateInput,
    current_user: CurrentUserDep,
    flashcard_generator: FlashcardGeneratorDep,
    mcq_generator: MCQGeneratorDep,
    fitb_generator: FillInTheBlankQuestionGeneratorDep,
    true_false_generator: TrueFalseQuestionGeneratorDep,
    background_tasks: BackgroundTasks,
):
    generators: dict[LearningActivityType, Any] = {
        LearningActivityType.FLASHCARD: flashcard_generator,
        LearningActivityType.MULTIPLE_CHOICE_QUESTION: mcq_generator,
        LearningActivityType.FILL_IN_THE_BLANK: fitb_generator,
        LearningActivityType.TRUE_FALSE: true_false_generator,
    }

    input = GenerationInput(
        user=current_user,
        user_id=current_user.id,
        course_id=id,
        document_ids=data.document_ids,
        num_items=data.num_items,
    )
    try:
        generator = generators.get(data.type, None)
        if generator is None:
            raise HTTPException(status_code=400, detail="Invalid learning activity type")

        items = await generator.generate(
            input=input,
            background_tasks=background_tasks,
        )

        return items
    except TokensQuotaExceeded as e:
        raise HTTPException(status_code=429, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/{id}/learning-activities",
    summary="Get learning activities such as flashcards or multiple choice questions, etc.",
    response_model=PaginatedResponse[LearningActivity],
)
async def get_learning_activities(
    id: UUID_Path_Param,
    type: LearningActivityType,
    pagination: PaginationParamsDep,
    current_user: CurrentUserDep,
    learning_activity_service: LearningActivityServiceDep,
):
    items, total = await learning_activity_service.get_course_activities_with_count(
        user_id=current_user.id,
        course_id=id,
        type=type,
        pagination=pagination,
    )

    return PaginatedResponse[LearningActivity](
        items=items,
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=pagination.compute_pages(total),
    )


@router.get(
    "/{id}/learning-activities-v2",
    summary="Get learning activities such as flashcards or multiple choice questions, etc. (cursor-based)",
    response_model=CursorPaginatedResponse[LearningActivity],
)
async def get_learning_activities_v2(
    id: UUID_Path_Param,
    type: LearningActivityType,
    pagination: PaginationParamsDep,
    current_user: CurrentUserDep,
    learning_activity_service: LearningActivityServiceDep,
):
    print(pagination)
    items, next_cursor, total = await learning_activity_service.get_course_activities_with_cursor(
        user_id=current_user.id,
        course_id=id,
        type=type,
        pagination=pagination,
    )

    return CursorPaginatedResponse[LearningActivity](
        items=items,
        next_cursor=next_cursor,
        total=total,
        has_more=next_cursor is not None,
    )
