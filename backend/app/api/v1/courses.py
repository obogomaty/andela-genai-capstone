from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field


from app.dependencies import get_current_user
from app.models import User
from app.dependencies import get_course_service
from app.services import CourseService


router = APIRouter(prefix="/courses", tags=["courses"])


class CourseCreateRequest(BaseModel):
    name: str = Field(..., max_length=100)
    educational_level: str = Field(..., max_length=100)
    description: Optional[str] = Field(None, max_length=255)


class CourseResponse(BaseModel):
    id: str
    name: str
    educational_level: str
    description: Optional[str]
    user_id: str


@router.get("", response_model=list[CourseResponse], summary="Get paginated courses")
async def get_courses(
    skip: int = 0,
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
):
    return await course_service.get_courses(current_user.id, skip=skip, limit=limit)


@router.post("", response_model=CourseResponse, summary="Create a new course")
async def create_course(
    course_data: CourseCreateRequest,
    current_user: User = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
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
    current_user: User = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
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


@router.delete("/{id}", summary="Delete a course")
async def delete_course(
    id: str,
    current_user: User = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
):
    success = await course_service.delete_course(course_id=id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    return {"message": "Course deleted successfully"}
