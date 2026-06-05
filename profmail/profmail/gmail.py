"""Gmail integration using App Password auth — no extra dependencies needed."""

from __future__ import annotations

import imaplib
import smtplib
import time
from email.message import EmailMessage
from pathlib import Path

from profmail import config


def check_gmail_configured() -> bool:
    """Return True if both GMAIL_ADDRESS and GMAIL_APP_PASSWORD are set."""
    return bool(config.GMAIL_ADDRESS and config.GMAIL_APP_PASSWORD)


def compose_email(
    to_address: str,
    subject: str,
    body: str,
    attachment_path: str | None = None,
) -> EmailMessage:
    """Build a MIME email message with optional PDF attachment."""
    msg = EmailMessage()
    msg["From"] = config.GMAIL_ADDRESS
    msg["To"] = to_address
    msg["Subject"] = subject
    msg.set_content(body)

    if attachment_path is not None:
        path = Path(attachment_path)
        if path.exists():
            msg.add_attachment(
                path.read_bytes(),
                maintype="application",
                subtype="pdf",
                filename=path.name,
            )

    return msg


def send_email(
    to_address: str,
    subject: str,
    body: str,
    attachment_path: str | None = None,
) -> dict:
    """Send an email immediately via Gmail SMTP (port 587, STARTTLS)."""
    msg = compose_email(to_address, subject, body, attachment_path)
    smtp = None
    try:
        smtp = smtplib.SMTP("smtp.gmail.com", 587)
        smtp.starttls()
        try:
            smtp.login(config.GMAIL_ADDRESS, config.GMAIL_APP_PASSWORD)
        except smtplib.SMTPAuthenticationError:
            raise RuntimeError(
                "Gmail authentication failed. Check your GMAIL_ADDRESS and "
                "GMAIL_APP_PASSWORD in .env. Make sure you're using an App "
                "Password, not your regular password."
            )
        smtp.send_message(msg)
        return {"status": "sent", "to": to_address, "subject": subject}
    except RuntimeError:
        raise
    except smtplib.SMTPException as exc:
        raise RuntimeError(f"SMTP error: {exc}") from exc
    finally:
        if smtp is not None:
            try:
                smtp.quit()
            except Exception:
                pass


def create_draft(
    to_address: str,
    subject: str,
    body: str,
    attachment_path: str | None = None,
) -> dict:
    """Create a draft in Gmail via IMAP so the user can schedule-send from Gmail UI."""
    msg = compose_email(to_address, subject, body, attachment_path)
    message_bytes = msg.as_bytes()
    imap = None
    try:
        imap = imaplib.IMAP4_SSL("imap.gmail.com", 993)
        try:
            imap.login(config.GMAIL_ADDRESS, config.GMAIL_APP_PASSWORD)
        except imaplib.IMAP4.error:
            raise RuntimeError(
                "Gmail authentication failed. Check your GMAIL_ADDRESS and "
                "GMAIL_APP_PASSWORD in .env. Make sure you're using an App "
                "Password, not your regular password."
            )
        imap.append(
            "[Gmail]/Drafts",
            "",
            imaplib.Time2Internaldate(time.time()),
            message_bytes,
        )
        return {
            "status": "draft_created",
            "to": to_address,
            "subject": subject,
            "message": "Draft created in Gmail. Open Gmail → Drafts to schedule send.",
        }
    except RuntimeError:
        raise
    except imaplib.IMAP4.error as exc:
        raise RuntimeError(f"IMAP error: {exc}") from exc
    finally:
        if imap is not None:
            try:
                imap.logout()
            except Exception:
                pass
