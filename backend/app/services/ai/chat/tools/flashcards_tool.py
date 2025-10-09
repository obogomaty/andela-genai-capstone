from typing import Annotated

from langchain_core.tools import tool, ToolException
from loguru import logger

from app.repositories import LearningActivityRepository
from app.enums import LearningActivityType


def create_flashcard_tool(repo: LearningActivityRepository):
    @tool(return_direct=True)
    async def flashcard_tool(
        course_id: Annotated[str, "The ID of the course."],
        user_id: Annotated[str, "The user ID"],
        num_items: Annotated[
            int,
            "The number of flashcards to serve. If unspecified, generate a random number between 1 and 5",
        ],
    ):
        """This tool serves flashcards for a specific course."""
        logger.info(f"[Async] Querying flashcards for course '{course_id}'")

        valid_args = bool(user_id.strip() and course_id.strip())

        if not valid_args:
            logger.warning(
                "Invalid arguments", user_id=user_id, course_id=course_id, num_items=num_items
            )
            return []

        try:
            cards = await repo.get_by_course_and_type(
                course_id, user_id, LearningActivityType.FLASHCARD, skip=0, limit=num_items
            )
            logger.debug(f"Found {len(cards)} flashcards")

            return cards
        except Exception as e:
            raise ToolException(f"Error retrieving flashcards: {e}")

    return flashcard_tool
