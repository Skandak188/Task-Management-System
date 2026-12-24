from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from tms.models.email_verification import EmailVerification
from tms.models.user import User

from tms.repositories import user_repository
import tms.repositories.email_verification_repository as email_verification_repository
from tms.core.security import generate_email_otp, verify_email_otp


from tms.services.email_service import send_email

def create_email_verification(db: Session, user_id: int) -> str:
    otp, code_hash = generate_email_otp()

    existing = email_verification_repository.get_by_user_id(
        db, user_id
    )

    if existing:
        email_verification_repository.delete_verification(
            db, existing
        )

    verification = EmailVerification(
        user_id=user_id,
        code_hash=code_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
        attempts=0
    )

    email_verification_repository.create_verification(
        db, verification
    )

    return otp

def send_verification_email(email: str, otp: str) -> None:
    subject = "Verify your TMS account"

    body = f"""
Hello,

Your verification code for the Task Management System is:

{otp}

This code expires in 10 minutes.

If you did not request this, please ignore this email.

Regards,
TMS Team
"""

    send_email(
        to_email=email,
        subject=subject,
        body=body
    )

def verify_user_email(db: Session, user_id: int, otp: str) -> None:
    verification = email_verification_repository.get_by_user_id(
        db, user_id
    )

    if not verification or verification.consumed_at is not None:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired verification code."
        )

    # Check expiry
    if datetime.now(timezone.utc) >= verification.expires_at:
        email_verification_repository.delete_verification(
            db, verification
        )
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Verification code has expired."
        )

    # Check attempt limit
    if verification.attempts >= 5:
        raise HTTPException(
            status_code=429,
            detail="Too many attempts. Request a new code."
        )

    # Check the submitted OTP
    if not verify_email_otp(otp, verification.code_hash):
        verification.attempts += 1
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Incorrect verification code."
        )

    # Find the associated user
    user = user_repository.get_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    # Email verification is separate from Manager approval.
    user.is_email_verified = True
    user.registration_status = "pending"
    user.is_active = False

    verification.consumed_at = datetime.now(timezone.utc)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

def resend_verification_email(db: Session, user: User) -> None:

    if user.is_email_verified:
        raise HTTPException(
            status_code=400,
            detail="Email is already verified."
        )

    otp = create_email_verification(db, user.id)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    send_verification_email(user.email, otp)