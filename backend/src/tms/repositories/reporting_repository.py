from sqlalchemy import select
from tms.models.story_sprint_history import StorySprintHistory
from .common import get

def history_for_story(db, story_id): return list(db.scalars(select(StorySprintHistory).where(StorySprintHistory.story_id == story_id).order_by(StorySprintHistory.assigned_at)))
