
from fastapi import HTTPException
from sqlalchemy.orm import Session

from tms.models.user import User
from tms.repositories import user_repository
from tms.services.work_item_service import epic_of


def get_recent_registrations(db: Session):
    return user_repository.get_recent_registrations(db)


def deactivate_user(
    db: Session,
    target_user_id: int,
    current_user: User
):
    target_user = user_repository.get_by_id(db, target_user_id)

    if not target_user:
        raise HTTPException(404, "User not found.")

    if target_user.id == current_user.id:
        raise HTTPException(
            400,
            "You cannot deactivate your own account."
        )

    if not target_user.is_active:
        raise HTTPException(
            400,
            "User is already deactivated."
        )

    if current_user.role == "lead":
        if target_user.role != "developer":
            raise HTTPException(
                403,
                "Leads can deactivate Developers only."
            )

        assigned_items = user_repository.get_work_items_assigned_to(
            db, target_user.id
        )

        assigned_tasks = user_repository.get_tasks_assigned_to(
            db, target_user.id
        )

        in_lead_epic = False

        for item in assigned_items:
            epic = epic_of(db, item)

            if epic and epic.assigned_to == current_user.id:
                in_lead_epic = True
                break

        if not in_lead_epic:
            for task in assigned_tasks:
                story = user_repository.get_work_item_by_id(
                    db, task.story_id
                )

                epic = epic_of(db, story)

                if epic and epic.assigned_to == current_user.id:
                    in_lead_epic = True
                    break

        if not in_lead_epic:
            raise HTTPException(
                403,
                "You can deactivate only Developers working "
                "in your assigned Epics."
            )

    elif current_user.role == "manager":
        if target_user.role in ("manager", "superadmin"):
            raise HTTPException(
                403,
                "Managers cannot deactivate other Managers or Superadmins."
            )

    elif current_user.role != "superadmin":
        raise HTTPException(
            403,
            "You do not have permission to deactivate users."
        )

    target_user.is_active = False

    try:
        db.commit()
        db.refresh(target_user)
    except Exception:
        db.rollback()
        raise

    return target_user


def update_user_role(
    db: Session,
    target_user_id: int,
    new_role: str,
    current_user: User
):
    target_user = user_repository.get_by_id(db, target_user_id)

    if not target_user:
        raise HTTPException(404, "User not found.")

    if target_user.id == current_user.id:
        raise HTTPException(
            400,
            "You cannot change your own role."
        )

    if current_user.role == "superadmin":
        allowed_roles = (
            "superadmin",
            "manager",
            "lead",
            "developer"
        )

    elif current_user.role == "manager":
        if target_user.role in ("manager", "superadmin"):
            raise HTTPException(
                403,
                "Managers cannot change the roles of other Managers or Superadmins."
            )

        allowed_roles = ("developer", "lead")

    else:
        raise HTTPException(
            403,
            "Only Superadmins and Managers can assign roles."
        )

    if new_role not in allowed_roles:
        raise HTTPException(
            400,
            "You are not allowed to assign this role."
        )

    if not target_user.is_email_verified:
        raise HTTPException(
            400,
            "Verify the user email before assigning a role."
        )

    target_user.role = new_role
    target_user.registration_status = "approved"
    target_user.is_active = True

    try:
        db.commit()
        db.refresh(target_user)
    except Exception:
        db.rollback()
        raise

    return target_user
