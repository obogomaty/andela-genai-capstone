# app/email/providers/console.py
from typing import Any, override
from app.services.email.base import EmailService


class ConsoleService(EmailService):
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
        print("\n" + "=" * 80)
        print("📧 EMAIL (CONSOLE) - NOT ACTUALLY SENT")
        print(f"From: {from_email or 'default@yourapp.com'}")
        print(f"To: {', '.join(to)}")
        print(f"Subject: {subject}")
        print("-" * 80)
        print(body)
        if html_body:
            print("\n[HTML Version Available]")
        if attachments:
            print(f"\n📎 Attachments: {[a['filename'] for a in attachments]}")
        print("=" * 60 + "\n")
        return True

    def __repr__(self) -> str:
        return "ConsoleEmailProvider()"
