from sqlalchemy import select
from tms.models.task_discussions import TaskDiscussion
from .common import get, add, delete, commit, rollback, refresh

def list_for_task(db, task_id): return list(db.scalars(select(TaskDiscussion).where(TaskDiscussion.task_id == task_id).order_by(TaskDiscussion.created_at)))
