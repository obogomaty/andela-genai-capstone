from abc import ABC, abstractmethod
from typing import Any


class EmailService(ABC):
    @abstractmethod
    async def send_email(
        self,
        to: list[str],
        subject: str,
        body: str,
        from_email: str | None = None,
        html_body: str | None = None,
        attachments: list[dict[str, Any]]
        | None = None,  # e.g., {"filename": "x.pdf", "content": b"..."}
    ) -> bool:
        """
        Send an email. Return True if successful, False or raise exception if failed.
        """
        pass
