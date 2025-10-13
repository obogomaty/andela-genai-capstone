from abc import ABC, abstractmethod
from typing import Literal


class ModerationResult:
    """Standardized moderation result."""

    def __init__(self, safe: bool, categories: list[str] | None = None, raw_response: str = ""):
        self.safe = safe
        self.categories = categories or []
        self.raw_response = raw_response


class ModerationGuard(ABC):
    """Abstract base class for content moderation guards."""

    @abstractmethod
    async def moderate(
        self, text: str, role: Literal["user", "assistant"] = "user"
    ) -> ModerationResult: ...

    @abstractmethod
    def get_name(self) -> str:
        """Return guard name for logging."""
        ...
