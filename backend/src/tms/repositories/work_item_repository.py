from sqlalchemy import select
from sqlalchemy.orm import Session
from tms.models.work_item import WorkItem


def create_work_item(db: Session, item: WorkItem):
    db.add(item); db.flush(); return item

def get_by_id(db: Session, item_id: int):
    return db.scalar(select(WorkItem).where(WorkItem.id == item_id))

def get_all(db: Session):
    return list(db.scalars(select(WorkItem).order_by(WorkItem.id)))

def get_by_type(db: Session, item_type: str):
    return list(db.scalars(select(WorkItem).where(WorkItem.type == item_type).order_by(WorkItem.id)))

def update_work_item(db: Session, item: WorkItem):
    db.add(item); db.flush(); return item

def delete_work_item(db: Session, item: WorkItem):
    db.delete(item); db.flush()

# Generic lookup used by shared project authorization helpers.
def get(db: Session, model, key: int):
    return db.get(model, key)

from tms.models.sprints import Sprint
from tms.models.story_sprint_history import StorySprintHistory

def get_sprint_by_id(db: Session, sprint_id: int):
    return db.get(Sprint, sprint_id)

def add_story_sprint_history(db: Session, history: StorySprintHistory):
    db.add(history)

def get_active_story_sprint_history(db: Session, story_id: int, sprint_id: int):
    statement = (select(StorySprintHistory)
        .where(StorySprintHistory.story_id == story_id,
               StorySprintHistory.sprint_id == sprint_id,
               StorySprintHistory.removed_at.is_(None))
        .order_by(StorySprintHistory.assigned_at.desc()))
    return db.scalar(statement)

def flush_changes(db: Session):
    db.flush()

def delete_and_flush(db: Session, item: WorkItem):
    db.delete(item)
    db.flush()
