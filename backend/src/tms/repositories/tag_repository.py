from sqlalchemy import select
from tms.models.tags import Tag
from tms.models.task_tags import TaskTag
from .common import get, add, delete, commit, rollback, refresh

def list_tags(db): return list(db.scalars(select(Tag).order_by(Tag.name)))
