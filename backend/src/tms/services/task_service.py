
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from tms.models import WorkItem, Task, TaskActivity
from tms.models.user import User
from tms.core.project_helpers import *
from tms.schemas.task import TaskIn, TaskPatch

from tms.repositories import task_repository as repo

from tms.services.work_item_service import epic_of

def create_task(data: TaskIn, db: Session, user: User):
    if user.role not in ("superadmin", "manager", "lead"):
        raise HTTPException(
            403,
            "Only Superadmins, Leads and Managers can create Tasks."
        )

    story = repo.get(db, WorkItem, data.story_id)

    if not story or story.type != "story":
        raise HTTPException(400, "Tasks must belong to a Story.")

    ensure_access(db, story, user)

    assignee = repo.get(db, User, data.assigned_to)

    if (
        not assignee
        or assignee.role != "developer"
        or not assignee.is_active
        or assignee.registration_status != "approved"
    ):
        raise HTTPException(
            400,
            "Task assignee must be an active, approved Developer."
        )

    if data.parent_task_id:
        parent = repo.get(db, Task, data.parent_task_id)

        if not parent or parent.story_id != story.id:
            raise HTTPException(
                400,
                "Parent task must belong to the same Story."
            )

    t = Task(**data.model_dump())

    repo.add(db, t)
    repo.flush(db)

    repo.add(
        db,
        TaskActivity(
            task_id=t.id,
            user_id=user.id,
            action="created"
        )
    )

    repo.commit(db)
    repo.refresh(db, t)

    return t


def list_tasks(
    story_id: int | None,
    status: str | None,
    assigned_to: int | None,
    db: Session,
    user: User
):
    tasks = repo.list_tasks(db, story_id, status, assigned_to)

    if user.role in ("superadmin", "manager"):
        return tasks

    if user.role == "developer":
        return [
            t for t in tasks
            if t.assigned_to == user.id
        ]

    if user.role == "lead":
        visible = []

        for task in tasks:
            story = repo.get(db, WorkItem, task.story_id)
            epic = epic_of(db, story)

            if epic and epic.assigned_to == user.id:
                visible.append(task)

        return visible

    return []


def get_task(tid: int, db: Session, user: User):
    return task_or_404(db, tid, user)


def update_task(tid: int, data: TaskPatch, db: Session, user: User):
    t = repo.get(db, Task, tid)

    if not t:
        raise HTTPException(404, "Task not found.")

    ensure_access(db, repo.get(db, WorkItem, t.story_id), user)

    if user.role == "developer" and t.assigned_to != user.id:
        raise HTTPException(
            403,
            "You can update only your assigned tasks."
        )

    updates = data.model_dump(exclude_unset=True)

    if (
        "status" in updates
        and updates["status"].lower().replace("_", " ")
        not in ("open", "in progress", "completed")
    ):
        raise HTTPException(
            400,
            "Task status must be Open, In Progress or Completed."
        )

    if "assigned_to" in updates:
        a = (
            repo.get(db, User, updates["assigned_to"])
            if updates["assigned_to"]
            else None
        )

        if (
            not a
            or a.role != "developer"
            or not a.is_active
            or a.registration_status != "approved"
        ):
            raise HTTPException(
                400,
                "Assignee must be an active, approved Developer."
            )

    for k, v in updates.items():
        old = getattr(t, k)
        setattr(t, k, v)

        if old != v:
            repo.add(
                db,
                TaskActivity(
                    task_id=t.id,
                    user_id=user.id,
                    action=k,
                    old_value=str(old) if old is not None else None,
                    new_value=str(v) if v is not None else None
                )
            )

    normalized_status = updates.get(
        "status", ""
    ).lower().replace("_", " ")

    if normalized_status == "in progress" and not t.started_at:
        t.started_at = datetime.now(timezone.utc)

    if normalized_status == "completed":
        t.completed_at = datetime.now(timezone.utc)
        t.progress = 100

    elif "status" in updates:
        t.completed_at = None

    repo.commit(db)
    repo.refresh(db, t)

    return t


def delete_task(tid: int, db: Session, user: User):
    t = repo.get(db, Task, tid)

    if not t:
        raise HTTPException(404, "Task not found.")

    ensure_access(db, repo.get(db, WorkItem, t.story_id), user)

    if user.role == "developer":
        raise HTTPException(
            403,
            "Only Superadmins, Leads and Managers can delete Tasks."
        )

    files = [
        path
        for comment in t.discussions
        for path in collect_discussion_files(comment)
    ]

    repo.delete(db, t)
    repo.commit(db)

    safely_remove_uploads(files)


def activities(tid: int, db: Session, user: User):
    task_or_404(db, tid, user)
    return repo.list_activities(db, tid)


def effective_task_status(tid: int, db: Session, user: User):
    t = task_or_404(db, tid, user)

    if t.status.lower() == "completed" or t.completed_at:
        return {"task_id": tid, "status": "completed"}

    due = t.due_date

    if due and utc_datetime(due) < datetime.now(timezone.utc):
        return {"task_id": tid, "status": "overdue"}

    if t.started_at or t.status.lower() in ("in progress", "in_progress"):
        return {"task_id": tid, "status": "in_progress"}

    return {"task_id": tid, "status": "pending"}
