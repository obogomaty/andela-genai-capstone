from typing import Literal

from loguru import logger

from app.config import AppSettings
from .factory import create_moderation_guard


class ContentModerationService:
    """Comprehensive content moderation service with academic integrity."""

    def __init__(self, settings: AppSettings):
        self.guard = create_moderation_guard(settings)

    async def moderate_content(
        self,
        text: str,
        user_id: str,
        context: Literal["user_query", "document_upload", "llm_output"] = "user_query",
    ) -> bool:
        """
        Comprehensive content moderation.
        Returns True if content is safe to proceed.
        """

        if self.guard is None:
            logger.debug("Content moderation is off")
            return True

        role = "user" if context == "user_query" else "assistant"
        result = await self.guard.moderate(text, role)

        if not result.safe:
            self._log_moderation(
                user_id, f"{self.guard.get_name()} - {','.join(result.categories)}", context
            )
            return False

        return True

    def _log_moderation(self, user_id: str, reason: str, context: str):
        logger.warning("Content blocked", user_id=user_id, reason=reason, context=context)
