from sqlalchemy import select
from tms.models.sprints import Sprint
from tms.models.story_sprint_history import StorySprintHistory
from .common import get, add, delete, commit, rollback, refresh

def list_sprints(db, epic_id=None):
    q=select(Sprint).order_by(Sprint.start_date.desc())
    if epic_id is not None: q=q.where(Sprint.epic_id == epic_id)
    return list(db.scalars(q))
def has_history(db, sprint_id): return db.scalar(select(StorySprintHistory.id).where(StorySprintHistory.sprint_id == sprint_id)) is not None
