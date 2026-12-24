
from sqlalchemy import select
from sqlalchemy.orm import Session

from tms.models.user import User
from tms.models.work_item import WorkItem




def get_by_email(db: Session, email: str):
    statement = select(User).where(User.email == email)
    return db.scalar(statement)


def get_by_employee_id(db: Session, employee_id: str):
    statement = select(User).where(User.employee_id == employee_id)
    return db.scalar(statement)


def get_by_identifier(db: Session, identifier: str):
    statement = select(User).where(
        (User.email == identifier) |
        (User.employee_id == identifier)
    )
    return db.scalar(statement)


def get_by_id(db: Session, user_id: int):
    statement = select(User).where(User.id == user_id)
    return db.scalar(statement)


def get_pending_users(db: Session):
    statement = select(User).where(User.role.is_(None))
    return list(db.scalars(statement).all())


def create_user(db: Session, user: User):
    db.add(user)
    db.flush()
    return user



def get_recent_registrations(db: Session, limit: int = 50):
    statement = (
        select(User)
        .order_by(User.created_at.desc())
        .limit(limit)
    )

    return db.scalars(statement).all()


def get_all_users(db: Session):
    statement = select(User).order_by(User.name)
    return db.scalars(statement).all()

def get_all(db: Session):
    from sqlalchemy import select
    return list(db.scalars(select(User).order_by(User.created_at.desc())))


def get_work_items_assigned_to(db: Session, user_id: int):
    return list(db.scalars(select(WorkItem).where(WorkItem.assigned_to == user_id)))


def get_tasks_assigned_to(db: Session, user_id: int):
    from tms.models.tasks import Task
    return list(db.scalars(select(Task).where(Task.assigned_to == user_id)))


def get_work_item_by_id(db: Session, item_id: int):
    return db.get(WorkItem, item_id)
