import re
from typing import Callable
from collections.abc import Awaitable

from fastapi import Request, Response
from loguru import logger

from app.repositories import CourseRepository
from app.database import async_session
from app.config import get_settings


async def course_access(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    settings = get_settings()
    is_course_route = request.url.path.startswith(f"{settings.API_PREFIX}/v1/courses/")
    if is_course_route and request.method in ["GET", "POST", "PUT", "PATCH"]:
        course_id_match = re.search(r"/courses/([^/]+)", request.url.path)

        if course_id_match:
            course_id = course_id_match.group(1)

            logger.debug(f"Course ID: {course_id}")

            if course_id not in ["search", "create", ""]:
                try:
                    user_id = getattr(request.state, "user_id", None)
                    logger.debug(f"User ID: {user_id}")
                    if user_id:
                        async with async_session() as session:
                            repo = CourseRepository(session)

                            course = await repo.get(course_id)
                            if course and not course.accessed_recently():
                                course.accessed()
                                await repo.update(
                                    course_id, course.model_dump(include={"last_accessed"})
                                )

                except Exception as e:
                    logger.error(f"Error updating course access time: {e}")

    response = await call_next(request)
    return response
