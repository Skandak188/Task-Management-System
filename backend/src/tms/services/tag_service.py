
from fastapi import HTTPException
from sqlalchemy.orm import Session

from tms.models import Tag, TaskTag
from tms.models.user import User
from tms.core.project_helpers import task_or_404
from tms.schemas.tag import TagIn, TagAttach

from tms.repositories import tag_repository as repo


def create_tag(data: TagIn, db: Session, user: User):
    tag = Tag(
        name=data.name.strip(),
        created_by=user.id
    )

    repo.add(db, tag)

    try:
        repo.commit(db)
        repo.refresh(db, tag)
        return tag

    except Exception:
        repo.rollback()
        raise HTTPException(
            409,
            "A Tag with this name already exists."
        )


def list_tags(db: Session, user: User):
    return repo.list_tags(db)


def update_tag(tag_id: int, data: TagIn, db: Session, user: User):
    tag = repo.get(db, Tag, tag_id)

    if not tag:
        raise HTTPException(404, "Tag not found.")

    if tag.created_by != user.id and user.role not in (
        "manager",
        "superadmin"
    ):
        raise HTTPException(
            403,
            "Only the creator, a Manager or a Superadmin can edit this Tag."
        )

    tag.name = data.name.strip()

    try:
        repo.commit(db)
        repo.refresh(db, tag)
        return tag

    except Exception:
        repo.rollback()
        raise HTTPException(
            409,
            "A Tag with this name already exists."
        )


def delete_tag(tag_id: int, db: Session, user: User):
    tag = repo.get(db, Tag, tag_id)

    if not tag:
        raise HTTPException(404, "Tag not found.")

    if tag.created_by != user.id and user.role not in (
        "manager",
        "superadmin"
    ):
        raise HTTPException(
            403,
            "Only the creator, a Manager or a Superadmin can delete this Tag."
        )

    repo.delete(db, tag)
    repo.commit()


def attach_tag(tid: int, data: TagAttach, db: Session, user: User):
    task_or_404(db, tid, user)

    tag = repo.get(db, Tag, data.tag_id)

    if not tag:
        raise HTTPException(404, "Tag not found.")

    link = repo.get(db, TaskTag, (tid, data.tag_id))

    if link:
        return {"message": "Tag already attached."}

    repo.add(db, TaskTag(task_id=tid, tag_id=data.tag_id))
    repo.commit()

    return {"message": "Tag attached."}


def detach_tag(tid: int, tag_id: int, db: Session, user: User):
    task_or_404(db, tid, user)

    link = repo.get(db, TaskTag, (tid, tag_id))

    if not link:
        raise HTTPException(
            404,
            "Task Tag association not found."
        )

    repo.delete(db, link)
    repo.commit()


def list_task_tags(tid: int, db: Session, user: User):
    t = task_or_404(db, tid, user)

    return [link.tag for link in t.task_tags]
