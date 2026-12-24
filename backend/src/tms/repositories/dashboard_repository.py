
from sqlalchemy import select

from .common import get
from tms.models.tasks import Task
from tms.models.user import User
from tms.models.work_item import WorkItem


def get_all_tasks(db):
    return list(db.scalars(select(Task)))


def get_developers(db):
    return list(
        db.scalars(
            select(User)
            .where(User.role == "developer")
            .order_by(User.name)
        )
    )


def get_employees_and_leads(db):
    return list(
        db.scalars(
            select(User)
            .where(User.role.in_(["developer", "lead"]))
            .order_by(User.name)
        )
    )


def get_tasks_for_user(db, user_id):
    return list(
        db.scalars(
            select(Task).where(Task.assigned_to == user_id)
        )
    )


def get_work_item(db, item_id):
    return db.get(WorkItem, item_id)
