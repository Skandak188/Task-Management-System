
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import jwt

from tms.database.database_connection import get_db
from tms.core.security import decode_access_token
from tms.repositories import user_repository


bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        user_id = decode_access_token(token)

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = user_repository.get_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found."
        )

    if not user.is_active or not user.is_email_verified:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive or unverified."
        )

    return user


def get_current_manager(
    current_user=Depends(get_current_user)
):
    if current_user.role not in ("manager", "superadmin"):
        raise HTTPException(
            status_code=403,
            detail="Manager or Superadmin access required."
        )

    return current_user


def get_current_lead_or_manager(
    current_user=Depends(get_current_user)
):
    if current_user.role not in ("lead", "manager", "superadmin"):
        raise HTTPException(
            status_code=403,
            detail="Lead, Manager or Superadmin access required."
        )

    return current_user
