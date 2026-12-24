
from datetime import datetime, timezone
from pathlib import Path

from fastapi import HTTPException

from tms.models import Task, WorkItem
from tms.services.work_item_service import ensure_access

UPLOAD_DIR = Path("uploads/discussions")
MAX_UPLOAD = 10 * 1024 * 1024

ALLOWED = {
    "image/jpeg",
    "image/png",
    "image/gif",
    "image/webp",
    "application/pdf",
    "text/plain"
}


def utc_datetime(value):
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def collect_discussion_files(comment):
    paths = [Path(a.file_path) for a in comment.attachments]

    for reply in comment.replies:
        paths.extend(collect_discussion_files(reply))

    return paths


def safely_remove_uploads(paths):
    root = UPLOAD_DIR.resolve()

    for path in paths:
        try:
            resolved = path.resolve()

            if resolved.is_relative_to(root) and resolved.is_file():
                resolved.unlink(missing_ok=True)

        except OSError:
            pass


def task_or_404(db, task_id, user):
    from tms.repositories.task_repository import get
    from tms.repositories.work_item_repository import get as get_item

    t = get(db, Task, task_id)

    if not t:
        raise HTTPException(404, "Task not found.")

    # Superadmin can access every task.
    if user.role == "superadmin":
        return t

    story = get_item(db, WorkItem, t.story_id)
    ensure_access(db, story, user)

    if user.role == "developer" and t.assigned_to != user.id:
        raise HTTPException(
            403,
            "You can access only your assigned tasks."
        )

    return t


def manager_or_lead(user):
    if user.role not in ("superadmin", "manager", "lead"):
        raise HTTPException(
            403,
            "Lead, Manager or Superadmin access required."
        )
