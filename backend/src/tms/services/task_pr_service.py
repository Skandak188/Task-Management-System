
from fastapi import HTTPException
from sqlalchemy.orm import Session

from tms.models import TaskPR
from tms.models.user import User
from tms.core.project_helpers import task_or_404
from tms.schemas.task_pr import PRIn

from tms.repositories import task_pr_repository as repo


def add_pr(tid: int, data: PRIn, db: Session, user: User):
    task_or_404(db, tid, user)

    p = TaskPR(
        task_id=tid,
        pr_url=str(data.pr_url),
        added_by=user.id
    )

    repo.add(db, p)
    repo.commit(db)
    repo.refresh(db, p)

    return p


def list_prs(tid: int, db: Session, user: User):
    task_or_404(db, tid, user)

    return repo.list_for_task(db, tid)


def delete_pr(pid: int, db: Session, user: User):
    p = repo.get(db, TaskPR, pid)

    if not p:
        raise HTTPException(404, "PR link not found.")

    task_or_404(db, p.task_id, user)

    if p.added_by != user.id and user.role not in (
        "superadmin",
        "manager",
        "lead"
    ):
        raise HTTPException(
            403,
            "Only the author, an authorized Lead, a Manager or a Superadmin can delete this PR link."
        )

    repo.delete(db, p)
    repo.commit(db)


def update_pr(pid: int, data: PRIn, db: Session, user: User):
    p = repo.get(db, TaskPR, pid)

    if not p:
        raise HTTPException(404, "PR link not found.")

    task_or_404(db, p.task_id, user)

    if p.added_by != user.id and user.role not in (
        "superadmin",
        "manager",
        "lead"
    ):
        raise HTTPException(
            403,
            "Only the author, an authorized Lead, a Manager or a Superadmin can update this PR link."
        )

    p.pr_url = str(data.pr_url)

    repo.commit(db)
    repo.refresh(db, p)

    return p
