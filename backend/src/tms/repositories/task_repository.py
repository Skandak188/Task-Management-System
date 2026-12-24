from sqlalchemy import select
from tms.models.tasks import Task
from tms.models.task_activities import TaskActivity
from .common import get, add, delete, flush, commit, rollback, refresh

def list_tasks(db, story_id=None, status=None, assigned_to=None):
    q=select(Task)
    if story_id is not None: q=q.where(Task.story_id == story_id)
    if status: q=q.where(Task.status == status)
    if assigned_to is not None: q=q.where(Task.assigned_to == assigned_to)
    return list(db.scalars(q.order_by(Task.created_at.desc())))
def list_activities(db, task_id): return list(db.scalars(select(TaskActivity).where(TaskActivity.task_id == task_id).order_by(TaskActivity.created_at)))
