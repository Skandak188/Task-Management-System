
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from tms.database.database_connection import get_db
from tms.core.dependencies import (
    get_current_manager,
    get_current_lead_or_manager,
)
from tms.models.user import User
from tms.schemas.user import UserResponse, UserRole
from tms.services import user_service


router = APIRouter(
    prefix="/users",
    tags=["User Management"]
)


@router.get(
    "/recent-registrations",
    response_model=list[UserResponse]
)
def recent_registrations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_manager)
):
    return user_service.get_recent_registrations(db)


@router.get(
    "",
    response_model=list[UserResponse]
)
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_manager)
):
    return user_service.user_repository.get_all(db)


@router.patch(
    "/{user_id}/deactivate",
    response_model=UserResponse
)
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_lead_or_manager)
):
    return user_service.deactivate_user(
        db,
        user_id,
        current_user
    )


@router.patch(
    "/{user_id}/role",
    response_model=UserResponse
)
def update_user_role(
    user_id: int,
    new_role: UserRole,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_manager)
):
    return user_service.update_user_role(
        db,
        user_id,
        new_role,
        current_user
    )
