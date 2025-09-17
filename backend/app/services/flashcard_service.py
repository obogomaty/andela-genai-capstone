from typing import Optional

from app.config import AppSettings
from app.models import Flashcard
from app.repositories import FlashcardRepository, CourseRepository


class FlashcardService:
    def __init__(
        self,
        settings: AppSettings,
        flashcard_repo: FlashcardRepository,
        course_repo: CourseRepository,
    ):
        self.settings = settings
        self.flashcard_repo = flashcard_repo
        self.course_repo = course_repo

    async def create_flashcard(
        self, user_id: str, course_id: str, question: str, answer: str
    ) -> Flashcard:
        # Verify course exists and belongs to user
        course = await self.course_repo.get_by_id_and_user(course_id, user_id)
        if not course:
            return None

        flashcard = Flashcard(
            user_id=user_id,
            course_id=course_id,
            question=question,
            answer=answer,
        )
        return await self.flashcard_repo.create(flashcard)

    async def get_course_flashcards(self, user_id: str, course_id: str) -> list[Flashcard]:
        return await self.flashcard_repo.get_by_course(course_id, user_id)

    async def get_flashcard(self, user_id: str, flashcard_id: str) -> Optional[Flashcard]:
        flashcard = await self.flashcard_repo.get(flashcard_id)
        if not flashcard or flashcard.user_id != user_id:
            return None
        return flashcard

    async def delete_flashcard(self, user_id: str, flashcard_id: str) -> bool:
        flashcard = await self.get_flashcard(user_id, flashcard_id)
        if not flashcard:
            return False
        return await self.flashcard_repo.delete(flashcard_id)
