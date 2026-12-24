
from fastapi import HTTPException
from sqlalchemy.orm import Session

from tms.models import TaskDiscussion
from tms.models.user import User
from tms.core.project_helpers import (
    task_or_404,
    collect_discussion_files,
    safely_remove_uploads,
)
from tms.schemas.discussion import CommentIn, CommentPatch

from tms.repositories import discussion_repository as repo


def add_comment(tid: int, data: CommentIn, db: Session, user: User):
    task_or_404(db, tid, user)

    if data.parent_comment_id:
        parent = repo.get(db, TaskDiscussion, data.parent_comment_id)

        if not parent or parent.task_id != tid:
            raise HTTPException(
                400,
                "Parent comment must belong to this Task."
            )

    c = TaskDiscussion(
        task_id=tid,
        user_id=user.id,
        **data.model_dump()
    )

    repo.add(db, c)
    repo.commit(db)
    repo.refresh(db, c)

    return c


def comments(tid: int, db: Session, user: User):
    task_or_404(db, tid, user)

    return repo.list_for_task(db, tid)


def edit_comment(cid: int, data: CommentPatch, db: Session, user: User):
    c = repo.get(db, TaskDiscussion, cid)

    if not c:
        raise HTTPException(404, "Comment not found.")

    task_or_404(db, c.task_id, user)

    if c.user_id != user.id and user.role not in (
        "manager",
        "superadmin"
    ):
        raise HTTPException(
            403,
            "Only the author, a Manager or a Superadmin can edit this comment."
        )

    c.content = data.content

    repo.commit(db)
    repo.refresh(db, c)

    return c


def delete_comment(cid: int, db: Session, user: User):
    c = repo.get(db, TaskDiscussion, cid)

    if not c:
        raise HTTPException(404, "Comment not found.")

    task_or_404(db, c.task_id, user)

    if c.user_id != user.id and user.role not in (
        "manager",
        "superadmin"
    ):
        raise HTTPException(
            403,
            "Only the author, a Manager or a Superadmin can delete this comment."
        )

    files = collect_discussion_files(c)

    repo.delete(db, c)
    repo.commit(db)

    safely_remove_uploads(files)
