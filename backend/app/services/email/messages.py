from app.config import AppSettings
from .factory import create_email_service


async def send_login_magic_link(
    settings: AppSettings, email: str, token: str, base_url: str
) -> bool:
    subject = "Login Magic Link"
    body = f"""
    Either click on the link or copy the token and paste it into the login form.
    Link: {base_url}/login?token={token}
    Token: {token}

    The login token expires in {settings.LOGIN_TOKEN_EXPIRY_SECONDS / 60} minutes.
    """

    provider = create_email_service(settings)
    return await provider.send_email(
        to=[email],
        subject=subject,
        body=body,
    )
