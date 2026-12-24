
from fastapi import HTTPException
from sqlalchemy.orm import Session

from tms.core.config import settings
from tms.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from tms.models.user import User
from tms.repositories import user_repository
from tms.services.email_verification_service import (
    create_email_verification,
    send_verification_email,
)


def validate_company_email(email: str) -> None:
    email = email.strip().lower()
    allowed_domain = settings.ALLOWED_EMAIL_DOMAIN.strip().lower()

    if (
        not allowed_domain
        or "@" not in email
        or email.rsplit("@", 1)[-1] != allowed_domain
    ):
        raise HTTPException(
            status_code=400,
            detail="Please use your company email address."
        )


def register_user(db: Session, user_data):
    email = str(user_data.email).strip().lower()
    employee_id = user_data.employee_id.strip()

    validate_company_email(email)

    # Check duplicate email
    if user_repository.get_by_email(db, email):
        raise HTTPException(
            status_code=409,
            detail="Email is already registered."
        )

    # Check duplicate employee ID
    if user_repository.get_by_employee_id(db, employee_id):
        raise HTTPException(
            status_code=409,
            detail="Employee ID is already registered."
        )

    # Create an inactive, unverified account awaiting Manager role assignment
    new_user = User(
        name=user_data.name.strip(),
        email=email,
        employee_id=employee_id,
        password_hash=hash_password(user_data.password),
        role=None,
        registration_status="pending",
        is_email_verified=False,
        is_active=False,
    )

    try:
        user_repository.create_user(db, new_user)

        # Generate and store OTP
        otp = create_email_verification(db, new_user.id)

        # Save user and OTP together
        db.commit()
        db.refresh(new_user)

    except Exception:
        db.rollback()
        raise

    # Send email after successful database commit
    send_verification_email(new_user.email, otp)

    return {
        "message": (
            "Registration successful. "
            "Please check your email for the verification code."
        )
    }


def login_user(db: Session, user_data):
    identifier = user_data.identifier.strip()

    user = user_repository.get_by_identifier(db, identifier)

    # Check credentials
    if not user or not verify_password(
        user_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials."
        )

    # Check email verification
    if not user.is_email_verified:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email before logging in."
        )

    # Email verification does not grant an application role.
    if user.role is None or user.registration_status != "approved":
        raise HTTPException(
            status_code=403,
            detail="Your email is verified, but your account is awaiting Manager approval."
        )

    # Check account status
    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account has been deactivated."
        )

    # Generate JWT
    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
