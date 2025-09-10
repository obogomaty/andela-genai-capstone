from app.config import get_settings

from .base import EmailProvider
from .providers import ConsoleEmailProvider, MailerSendEmailProvider


def get_email_provider() -> EmailProvider:
    settings = get_settings()
    provider = settings.EMAIL_PROVIDER

    if provider == "mailersend":
        return MailerSendEmailProvider(
            base_url=settings.MAILERSEND_BASE_URL,
            api_key=settings.MAILERSEND_API_KEY,
            from_email=settings.MAILERSEND_FROM_EMAIL or settings.EMAIL_FROM_ADDRESS,
            settings=settings,
        )
    elif provider == "console":
        return ConsoleEmailProvider()
    else:
        raise ValueError(f"Unsupported email provider: {provider}")
