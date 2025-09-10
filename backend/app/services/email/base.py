# app/email/base.py
from abc import ABC, abstractmethod
from typing import List, Optional


class EmailProvider(ABC):
    @abstractmethod
    async def send_email(
        self,
        to: List[str],
        subject: str,
        body: str,
        from_email: Optional[str] = None,
        html_body: Optional[str] = None,
        attachments: Optional[List[dict]] = None,  # e.g., {"filename": "x.pdf", "content": b"..."}
    ) -> bool:
        """
        Send an email. Return True if successful, False or raise exception if failed.
        """
        pass
