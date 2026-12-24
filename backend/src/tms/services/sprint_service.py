
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from tms.models import Sprint, WorkItem
from tms.models.user import User
from tms.core.project_helpers import manager_or_lead, ensure_access
from tms.repositories import sprint_repository as repo
from tms.schemas.sprint import SprintIn, SprintPatch


def create_sprint(data: SprintIn, db: Session, user: User):
    manager_or_lead(user)

    epic = repo.get(db, WorkItem, data.epic_id)

    if not epic or epic.type != "epic":
        raise HTTPException(
            400,
            "epic_id must reference an Epic."
        )

    ensure_access(db, epic, user)

    if data.end_date <= data.start_date:
        raise HTTPException(
            400,
            "Sprint end_date must be after start_date."
        )

    s = Sprint(**data.model_dump(), created_by_id=user.id)

    if s.status == "Active":
        s.started_at = datetime.now(timezone.utc)

    if s.status == "Completed":
        s.started_at = s.started_at or datetime.now(timezone.utc)
        s.completed_at = datetime.now(timezone.utc)

    repo.add(db, s)
    repo.commit(db)
    repo.refresh(db, s)

    return s


def list_sprints(epic_id: int | None, db: Session, user: User):
    items = repo.list_sprints(db, epic_id)

    if user.role in ("superadmin", "manager"):
        return items

    visible = []

    for sprint in items:
        try:
            ensure_access(
                db,
                repo.get(db, WorkItem, sprint.epic_id),
                user
            )
            visible.append(sprint)

        except HTTPException:
            continue

    return visible


def get_sprint(sid: int, db: Session, user: User):
    s = repo.get(db, Sprint, sid)

    if not s:
        raise HTTPException(404, "Sprint not found.")

    ensure_access(
        db,
        repo.get(db, WorkItem, s.epic_id),
        user
    )

    return s


def update_sprint(sid: int, data: SprintPatch, db: Session, user: User):
    s = repo.get(db, Sprint, sid)

    if not s:
        raise HTTPException(404, "Sprint not found.")

    ensure_access(
        db,
        repo.get(db, WorkItem, s.epic_id),
        user
    )

    manager_or_lead(user)

    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(s, k, v)

    if s.end_date <= s.start_date:
        raise HTTPException(
            400,
            "Sprint end_date must be after start_date."
        )

    if s.status not in ("Planned", "Active", "Completed", "Cancelled"):
        raise HTTPException(400, "Invalid Sprint status.")

    if s.status == "Active" and not s.started_at:
        s.started_at = datetime.now(timezone.utc)

    if s.status == "Completed" and not s.completed_at:
        s.completed_at = datetime.now(timezone.utc)

    if s.status != "Completed":
        s.completed_at = None

    repo.commit(db)
    repo.refresh(db, s)

    return s


def delete_sprint(sid: int, db: Session, user: User):
    s = repo.get(db, Sprint, sid)

    if not s:
        raise HTTPException(404, "Sprint not found.")

    ensure_access(
        db,
        repo.get(db, WorkItem, s.epic_id),
        user
    )

    manager_or_lead(user)

    if s.stories:
        raise HTTPException(
            409,
            "Move Stories out of this Sprint before deleting it."
        )

    if repo.has_history(db, sid):
        raise HTTPException(
            409,
            "Sprint has movement history and cannot be deleted."
        )

    repo.delete(db, s)
    repo.commit(db)
