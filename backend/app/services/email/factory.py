from app.config import AppSettings

from .base import EmailService
from .providers import ConsoleService, MailerSendService


_service: EmailService | None = None


def create_email_service(settings: AppSettings) -> EmailService:
    global _service

    provider = settings.email.PROVIDER

    if _service is not None:
        return _service

    if provider == "mailersend":
        _service = MailerSendService(
            base_url=settings.email.MAILERSEND_BASE_URL,
            api_key=settings.email.MAILERSEND_API_KEY.get_secret_value(),
            from_email=settings.email.MAILERSEND_FROM_EMAIL or settings.email.FROM_ADDRESS,
            settings=settings,
        )
    elif provider == "console":
        _service = ConsoleService()
    else:
        raise ValueError(f"Unsupported email provider: {provider}")

    return _service
