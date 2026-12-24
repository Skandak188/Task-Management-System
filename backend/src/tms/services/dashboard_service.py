
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from tms.models.user import User
from tms.core.project_helpers import *
from tms.services.work_item_service import epic_of
from tms.repositories import dashboard_repository as repo


def dashboard(db: Session, user: User):
    tasks = repo.get_all_tasks(db)

    if user.role == "developer":
        tasks = [t for t in tasks if t.assigned_to == user.id]

    elif user.role == "lead":
        tasks = [
            t for t in tasks
            if (
                (epic := epic_of(db, repo.get_work_item(db, t.story_id)))
                and epic.assigned_to == user.id
            )
        ]

    return {
        "role": user.role,
        **summarize_tasks(tasks),
    }


def summarize_tasks(tasks):
    counts = {
        status: sum(t.status.lower() == status.lower() for t in tasks)
        for status in ("Open", "In Progress", "Completed")
    }

    now = datetime.now(timezone.utc)

    overdue = sum(
        bool(
            t.due_date
            and utc_datetime(t.due_date) < now
            and t.status.lower() != "completed"
        )
        for t in tasks
    )

    return {
        "total_tasks": len(tasks),
        "status_counts": counts,
        "overdue_tasks": overdue,
        "completion_percentage": (
            round(100 * counts["Completed"] / len(tasks)) if tasks else 0
        ),
    }


def employee_summaries(db: Session, user: User):
    if user.role not in ("superadmin", "manager"):
        raise HTTPException(
            403,
            "Only Superadmins and Managers can view all employee summaries."
        )

    people = repo.get_employees_and_leads(db)
    results = []

    for person in people:
        if person.role == "developer":
            tasks = repo.get_tasks_for_user(db, person.id)

        else:
            all_tasks = repo.get_all_tasks(db)
            tasks = [
                t for t in all_tasks
                if (
                    (epic := epic_of(db, repo.get_work_item(db, t.story_id)))
                    and epic.assigned_to == person.id
                )
            ]

        results.append({
            "user_id": person.id,
            "name": person.name,
            "employee_id": person.employee_id,
            "role": person.role,
            **summarize_tasks(tasks),
        })

    return results


def employee_summary(employee_id: int, db: Session, user: User):
    target = repo.get(db, User, employee_id)

    if not target:
        raise HTTPException(404, "User not found.")

    if target.role not in ("developer", "lead"):
        raise HTTPException(
            400,
            "Summaries are available for Developers and Leads."
        )

    if user.role in ("superadmin", "manager"):
        pass

    elif user.role == "lead":
        if target.id == user.id:
            pass

        elif target.role == "developer":
            tasks = repo.get_tasks_for_user(db, target.id)
            tasks = [
                t for t in tasks
                if (
                    (epic := epic_of(db, repo.get_work_item(db, t.story_id)))
                    and epic.assigned_to == user.id
                )
            ]

            if not tasks:
                raise HTTPException(
                    403,
                    "This Developer has no tasks in your assigned Epics."
                )

            return {
                "user_id": target.id,
                "name": target.name,
                "employee_id": target.employee_id,
                "role": target.role,
                **summarize_tasks(tasks),
            }

        else:
            raise HTTPException(
                403,
                "Leads can view only their own summary and their Developers' summaries."
            )

    elif target.id != user.id:
        raise HTTPException(
            403,
            "You can view only your own summary."
        )

    if target.role == "developer":
        tasks = repo.get_tasks_for_user(db, target.id)

    else:
        all_tasks = repo.get_all_tasks(db)
        tasks = [
            t for t in all_tasks
            if (
                (epic := epic_of(db, repo.get_work_item(db, t.story_id)))
                and epic.assigned_to == target.id
            )
        ]

    return {
        "user_id": target.id,
        "name": target.name,
        "employee_id": target.employee_id,
        "role": target.role,
        **summarize_tasks(tasks),
    }
