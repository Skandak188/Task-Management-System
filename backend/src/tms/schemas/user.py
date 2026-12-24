
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


UserRole = Literal["superadmin", "manager", "lead", "developer"]


# Public registration
class UserRegister(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    employee_id: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=8)


# Login
class UserLogin(BaseModel):
    identifier: str = Field(min_length=1)
    password: str = Field(min_length=1)


# Email verification
class EmailVerificationRequest(BaseModel):
    email: EmailStr
    otp: str = Field(pattern=r"^\d{6}$")


# User information returned by the API
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    employee_id: str
    role: UserRole | None
    is_active: bool
    registration_status: str
    is_email_verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
