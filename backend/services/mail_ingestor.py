from __future__ import annotations

import email
import imaplib
from dataclasses import dataclass
from typing import Iterator

from ..config import settings


@dataclass
class MailMessage:
    subject: str
    sender: str
    body: str


class MailIngestor:
    def __init__(self) -> None:
        if not settings.imap_host:
            raise RuntimeError("IMAP credentials not configured")

    def fetch_unread(self, limit: int = 10) -> Iterator[MailMessage]:
        with imaplib.IMAP4_SSL(settings.imap_host) as client:
            client.login(settings.imap_email, settings.imap_password)
            client.select("INBOX")
            status, data = client.search(None, "UNSEEN")
            if status != "OK":
                return iter(())

            message_ids = data[0].split()[:limit]
            messages: list[MailMessage] = []
            for message_id in message_ids:
                status, msg_data = client.fetch(message_id, "(RFC822)")
                if status != "OK":
                    continue
                raw_email = msg_data[0][1]
                message = email.message_from_bytes(raw_email)
                body = self._extract_body(message)
                messages.append(
                    MailMessage(
                        subject=message.get("Subject", ""),
                        sender=message.get("From", ""),
                        body=body,
                    )
                )
            return iter(messages)

    def _extract_body(self, message: email.message.Message) -> str:
        if message.is_multipart():
            for part in message.walk():
                content_type = part.get_content_type()
                disposition = part.get("Content-Disposition", "")
                if content_type == "text/plain" and "attachment" not in disposition:
                    return part.get_payload(decode=True).decode(errors="ignore")
        return message.get_payload(decode=True).decode(errors="ignore")

