from collections.abc import Sequence
from typing import Optional

from app.config import AppSettings
from app.models.course import Course
from app.repositories.courses import CourseRepository


class CourseService:
    def __init__(self, settings: AppSettings, course_repo: CourseRepository):
        self.settings = settings
        self.repo = course_repo

    async def get_courses(self, user_id: str, skip: int = 0, limit: int = 10) -> Sequence[Course]:
        """Retrieve paginated courses for a user."""
        return await self.repo.get_by_user(user_id, skip=skip, limit=limit)

    async def create_course(
        self, user_id: str, name: str, educational_level: str, description: Optional[str]
    ) -> Course:
        """Create a new course for a user."""
        course = Course(
            name=name,
            educational_level=educational_level,
            description=description,
            user_id=user_id,
        )
        return await self.repo.create(course)

    async def update_course(self, course_id: str, user_id: str, updates: dict) -> Optional[Course]:
        """Update a course if the user owns it."""
        course = await self.repo.get_by_id_and_user(course_id, user_id)
        if not course:
            return None
        return await self.repo.update(course_id, updates)

    async def get_course(self, course_id: str, user_id: str) -> Course | None:
        """Retrieve a course if the user owns it."""
        course = await self.repo.get_by_id_and_user(course_id, user_id)
        if not course:
            return None
        return course

    async def delete_course(self, course_id: str, user_id: str) -> bool:
        """Delete a course if the user owns it."""
        course = await self.repo.get_by_id_and_user(course_id, user_id)
        if not course:
            return False
        return await self.repo.delete(course_id)
