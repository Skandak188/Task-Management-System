
from pathlib import Path
from uuid import uuid4
import mimetypes

from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from tms.models import TaskDiscussion, DiscussionAttachment
from tms.models.user import User
from tms.core.project_helpers import (
    task_or_404,
    UPLOAD_DIR,
    MAX_UPLOAD,
    ALLOWED,
)

from tms.repositories import attachment_repository as repo


async def upload_attachment(
    cid: int,
    file: UploadFile,
    db: Session,
    user: User
):
    c = repo.get(db, TaskDiscussion, cid)

    if not c:
        raise HTTPException(404, "Comment not found.")

    task_or_404(db, c.task_id, user)

    mime = (
        file.content_type
        or mimetypes.guess_type(file.filename or "")[0]
        or "application/octet-stream"
    )

    if mime not in ALLOWED:
        raise HTTPException(415, "Unsupported attachment type.")

    data = await file.read(MAX_UPLOAD + 1)

    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "Attachment exceeds 10 MB.")

    detected = None

    if data.startswith(b"\xff\xd8\xff"):
        detected = "image/jpeg"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        detected = "image/png"
    elif data.startswith((b"GIF87a", b"GIF89a")):
        detected = "image/gif"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        detected = "image/webp"
    elif data.startswith(b"%PDF-"):
        detected = "application/pdf"
    else:
        try:
            data.decode("utf-8")
            if b"\x00" not in data:
                detected = "text/plain"
        except UnicodeDecodeError:
            pass

    if detected not in ALLOWED:
        raise HTTPException(
            415,
            "File content is not an allowed image, PDF or text file."
        )

    mime = detected

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    safe_name = Path(file.filename or "upload").name
    stored = f"{uuid4().hex}_{safe_name}"
    path = UPLOAD_DIR / stored

    path.write_bytes(data)

    a = DiscussionAttachment(
        discussion_id=cid,
        file_name=safe_name,
        file_path=str(path),
        file_type=mime,
        file_size=len(data)
    )

    repo.add(db, a)
    repo.commit(db)
    repo.refresh(db, a)

    return {
        "id": a.id,
        "file_name": a.file_name,
        "file_type": a.file_type,
        "file_size": a.file_size
    }


def list_attachments(cid: int, db: Session, user: User):
    c = repo.get(db, TaskDiscussion, cid)

    if not c:
        raise HTTPException(404, "Comment not found.")

    task_or_404(db, c.task_id, user)

    return [
        {
            "id": a.id,
            "file_name": a.file_name,
            "file_type": a.file_type,
            "file_size": a.file_size
        }
        for a in c.attachments
    ]


def delete_attachment(aid: int, db: Session, user: User):
    a = repo.get(db, DiscussionAttachment, aid)

    if not a:
        raise HTTPException(404, "Attachment not found.")

    c = repo.get(db, TaskDiscussion, a.discussion_id)

    if not c:
        raise HTTPException(404, "Comment not found.")

    task_or_404(db, c.task_id, user)

    if c.user_id != user.id and user.role not in (
        "manager",
        "superadmin"
    ):
        raise HTTPException(
            403,
            "Only the comment author, a Manager or a Superadmin can delete this attachment."
        )

    path = Path(a.file_path)

    repo.delete(db, a)
    repo.commit(db)

    if path.is_file() and path.parent.resolve() == UPLOAD_DIR.resolve():
        path.unlink(missing_ok=True)


def download_attachment(aid: int, db: Session, user: User):
    a = repo.get(db, DiscussionAttachment, aid)

    if not a:
        raise HTTPException(404, "Attachment not found.")

    c = repo.get(db, TaskDiscussion, a.discussion_id)

    if not c:
        raise HTTPException(404, "Comment not found.")

    task_or_404(db, c.task_id, user)

    path = Path(a.file_path)

    if not path.is_file() or path.parent.resolve() != UPLOAD_DIR.resolve():
        raise HTTPException(404, "Attachment file is unavailable.")

    return FileResponse(
        path,
        media_type=a.file_type,
        filename=a.file_name
    )
