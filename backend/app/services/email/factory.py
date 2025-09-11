from app.config import get_settings

from .base import EmailProvider
from .providers import ConsoleEmailProvider, MailerSendEmailProvider


def get_email_provider() -> EmailProvider:
    settings = get_settings()
    provider = settings.email.PROVIDER

    if provider == "mailersend":
        return MailerSendEmailProvider(
            base_url=settings.email.MAILERSEND_BASE_URL,
            api_key=settings.email.MAILERSEND_API_KEY,
            from_email=settings.email.MAILERSEND_FROM_EMAIL or settings.email.FROM_ADDRESS,
            settings=settings,
        )
    elif provider == "console":
        return ConsoleEmailProvider()
    else:
        raise ValueError(f"Unsupported email provider: {provider}")
