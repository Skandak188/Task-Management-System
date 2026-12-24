
import jwt

from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash

import secrets
import hmac
import hashlib

from tms.core.config import settings


password_hash = PasswordHash.recommended()


# Hash a password before storing it
def hash_password(password: str) -> str:
    return password_hash.hash(password)


# Verify a submitted password against its stored hash
def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


# Create a JWT access token
def create_access_token(user_id: int) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expires_at
    }

    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return token


# Decode a JWT access token
def decode_access_token(token: str) -> int:
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )

    user_id = payload.get("sub")

    if user_id is None:
        raise jwt.InvalidTokenError("Token has no user ID")

    try:
        return int(user_id)
    except (ValueError, TypeError):
        raise jwt.InvalidTokenError("Invalid user ID in token")


#Generating email otp

def generate_email_otp() -> tuple[str, str]:
    otp = f"{secrets.randbelow(1_000_000):06d}"

    code_hash = hmac.new(
        settings.SECRET_KEY.encode(),
        otp.encode(),
        hashlib.sha256
    ).hexdigest()

    return otp, code_hash


def verify_email_otp(otp: str, stored_hash: str) -> bool:
    expected_hash = hmac.new(
        settings.SECRET_KEY.encode(),
        otp.encode(),
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected_hash, stored_hash)