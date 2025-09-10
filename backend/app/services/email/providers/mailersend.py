from typing import List, Optional
import base64

import httpx

from app.logger import logger
from app.config import AppSettings

from ..base import EmailProvider


class MailerSendEmailProvider(EmailProvider):
    def __init__(self, api_key: str, from_email: str, base_url: str, settings: AppSettings):
        self.api_key = api_key
        self.from_email = from_email
        self.base_url = base_url
        self.settings = settings

        if not self.api_key:
            raise ValueError("MAILERSEND_API_KEY is required for MailerSend service")

    async def send_email(
        self,
        to: List[str],
        subject: str,
        body: str,
        from_email: Optional[str] = None,
        html_body: Optional[str] = None,
        attachments: Optional[List[dict]] = None,
    ) -> bool:
        recipients = [{"email": email} for email in to]

        mail_from = {
            "email": from_email or self.from_email,
        }

        payload = {
            "from": mail_from,
            "to": recipients,
            "subject": subject,
            "text": body,
        }

        if html_body:
            payload["html"] = html_body

        if attachments:
            payload["attachments"] = []
            for attachment in attachments:
                content = attachment["content"]
                if isinstance(content, str):
                    content = content.encode("utf-8")

                encoded_content = base64.b64encode(content).decode("utf-8")

                payload["attachments"].append(
                    {"filename": attachment["filename"], "content": encoded_content}
                )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": f"{self.settings.APP_NAME}/{self.settings.APP_VERSION}",
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.base_url, json=payload, headers=headers)

                # Raise if 4xx/5xx
                response.raise_for_status()

                # MailerSend returns 202 Accepted on success
                if response.status_code == 202:
                    return True
                else:
                    logger.warning(f"Unexpected status: {response.status_code} - {response.text}")
                    return False

        except Exception as e:
            logger.error(f"Failed to send email via MailerSend (httpx): {e}")
            return False

    def __repr__(self) -> str:
        return f"MailerSendEmailProvider(base_url={self.base_url}, api_key={self.api_key}, from_email={self.from_email})"
