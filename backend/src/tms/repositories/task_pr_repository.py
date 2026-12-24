from sqlalchemy import select
from tms.models.task_prs import TaskPR
from .common import get, add, delete, commit, rollback, refresh

def list_for_task(db, task_id): return list(db.scalars(select(TaskPR).where(TaskPR.task_id == task_id)))
