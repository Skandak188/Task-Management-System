from sqlalchemy import select
from sqlalchemy.orm import Session

from tms.models.email_verification import EmailVerification


def get_by_user_id(db: Session, user_id: int) -> EmailVerification | None:
    statement = select(EmailVerification).where(
        EmailVerification.user_id == user_id
    )
    return db.scalar(statement)


def create_verification(
    db: Session,
    verification: EmailVerification
) -> EmailVerification:
    db.add(verification)
    db.flush()
    return verification


def delete_verification(
    db: Session,
    verification: EmailVerification
) -> None:
    db.delete(verification)
    db.flush()