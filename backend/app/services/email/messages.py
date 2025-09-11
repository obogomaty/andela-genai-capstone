from .factory import get_email_provider


async def send_login_magic_link(email: str, token: str, base_url: str):
    subject = "Login Magic Link"
    body = f"""
    Either click on the link or copy the token and paste it into the login form.
    Link: {base_url}/login?token={token}
    Token: {token}
    """

    provider = get_email_provider()
    return await provider.send_email(
        to=[email],
        subject=subject,
        body=body,
    )
