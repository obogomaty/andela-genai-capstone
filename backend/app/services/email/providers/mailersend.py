from typing import Any, override
import base64

import httpx
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    retry_if_result,
    RetryCallState,
)

from app.logger import logger
from app.config import AppSettings

from ..base import EmailService


def loguru_retry_handler(retry_state: RetryCallState):
    """
    Log message before each retry with Loguru.
    """
    logger.debug("Retrying... {} {}", retry_state.attempt_number, retry_state.next_action)


class MailerSendService(EmailService):
    def __init__(self, api_key: str, from_email: str, base_url: str, settings: AppSettings):
        self.api_key = api_key
        self.from_email = from_email
        self.base_url = base_url
        self.settings = settings

        if not self.api_key:
            raise ValueError("MAILERSEND_API_KEY is required for MailerSend service")

    @override
    async def send_email(
        self,
        to: list[str],
        subject: str,
        body: str,
        from_email: str | None = None,
        html_body: str | None = None,
        attachments: list[dict[str, Any]] | None = None,
    ) -> bool:
        payload = self._build_payload(to, subject, body, from_email, html_body, attachments)

        headers = self._build_headers()

        try:
            logger.debug("Sending email via MailerSend: {} to {}", self.base_url, to)
            response = await self._send_request(payload, headers)
            success = response.status_code == 200
            logger.info("Email '{}' via MailerSend to {}. Success: {}", subject, to, success)
            return success
        except Exception as e:
            logger.error(f"Failed to send email '{subject}' to {to} via MailerSend (httpx): {e}")
            return False

    def _build_payload(
        self,
        to: list[str],
        subject: str,
        body: str,
        from_email: str | None,
        html_body: str | None,
        attachments: list[dict[str, Any]] | None,
    ) -> dict[str, Any]:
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

        return payload

    def _build_headers(self) -> dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": f"{self.settings.APP_NAME}/{self.settings.APP_VERSION}",
        }
        return headers

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=60),
        retry=(
            retry_if_exception_type(
                (httpx.TimeoutException, httpx.ConnectError, httpx.NetworkError)
            )
            | retry_if_result(
                lambda result: hasattr(result, "status_code")
                and result.status_code in {429, 500, 502, 503, 504}
            )
        ),
        before=loguru_retry_handler,
        reraise=True,
    )
    async def _send_request(
        self, payload: dict[str, Any], headers: dict[str, str]
    ) -> httpx.Response:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.base_url, json=payload, headers=headers)

            # Don't retry 4xx errors except rate limiting
            if 400 <= response.status_code < 500 and response.status_code != 429:
                response.raise_for_status()

            return response

    @override
    def __repr__(self) -> str:
        return f"MailerSendEmailProvider(api_key={'***'}, from_email={self.from_email}, base_url={self.base_url})"
