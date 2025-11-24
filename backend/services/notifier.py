import smtplib
from email.mime.text import MIMEText

from ..config import settings


class NotificationService:
    def send_resolution_email(self, recipient: str, body: str) -> None:
        if not settings.smtp_host or not settings.smtp_email:
            print("SMTP not configured; skipping email sending")
            return

        msg = MIMEText(body)
        msg["Subject"] = "Your issue has been resolved"
        msg["From"] = settings.smtp_email
        msg["To"] = recipient

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            server.login(settings.smtp_email, settings.smtp_password)
            server.send_message(msg)


notification_service = NotificationService()

