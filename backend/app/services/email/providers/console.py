# app/email/providers/console.py
from typing import List, Optional
from app.services.email.base import EmailProvider


class ConsoleEmailProvider(EmailProvider):
    async def send_email(
        self,
        to: List[str],
        subject: str,
        body: str,
        from_email: Optional[str] = None,
        html_body: Optional[str] = None,
        attachments: Optional[List[dict]] = None,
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
