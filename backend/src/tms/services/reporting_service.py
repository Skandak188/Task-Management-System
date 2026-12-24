from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import mimetypes
from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from tms.models import Sprint, WorkItem, Task, TaskActivity, TaskDiscussion, TaskPR, Tag, TaskTag, StorySprintHistory, DiscussionAttachment
from tms.models.user import User
from tms.core.project_helpers import *

from tms.repositories import reporting_repository as repo

def work_item_progress(wid: int, db: Session, user: User):
    item = repo.get(db, WorkItem, wid)
    if not item:
        raise HTTPException(404, 'WorkItem not found.')
    ensure_access(db, item, user)
    stories = []

    def walk(node):
        if node.type == 'story':
            stories.append(node)
        for child in node.children:
            walk(child)
    walk(item)
    tasks = [t for st in stories for t in st.tasks]
    progress = round(sum((t.progress for t in tasks)) / len(tasks)) if tasks else 0
    return {'work_item_id': wid, 'progress': progress, 'task_count': len(tasks), 'completed_tasks': sum((t.status.lower() == 'completed' for t in tasks))}

def sprint_history(wid: int, db: Session, user: User):
    story = repo.get(db, WorkItem, wid)
    if not story or story.type != 'story':
        raise HTTPException(404, 'Story not found.')
    ensure_access(db, story, user)
    return repo.history_for_story(db, wid)
