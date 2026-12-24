import smtplib
from email.message import EmailMessage

from fastapi import HTTPException

from tms.core.config import settings


def send_email(to_email: str, subject: str, body: str) -> None:
    if not all([
        settings.SMTP_HOST,
        settings.SMTP_USERNAME,
        settings.SMTP_PASSWORD,
        settings.SMTP_FROM
    ]):
        raise HTTPException(
            status_code=503,
            detail="Email service is not configured."
        )

    message = EmailMessage()
    message["From"] = settings.SMTP_FROM
    message["To"] = to_email
    message["Subject"] = subject
    message.set_content(body)

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(
                settings.SMTP_USERNAME,
                settings.SMTP_PASSWORD
            )
            server.send_message(message)

    except (smtplib.SMTPException, OSError):
        raise HTTPException(
            status_code=502,
            detail="Unable to send email."
        )