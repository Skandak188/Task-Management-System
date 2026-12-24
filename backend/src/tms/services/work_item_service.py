
from datetime import datetime, timezone

from fastapi import HTTPException

from tms.models.work_item import WorkItem
from tms.models.story_sprint_history import StorySprintHistory
from tms.repositories import work_item_repository, user_repository


def epic_of(db, item):
    seen = set()

    while item and item.type != "epic":
        if item.id in seen:
            raise HTTPException(400, "Invalid WorkItem hierarchy.")

        seen.add(item.id)

        item = (
            work_item_repository.get_by_id(db, item.parent_id)
            if item.parent_id
            else None
        )

    return item


def ensure_access(db, item, user):
    if user.role in ("superadmin", "manager"):
        return

    epic = epic_of(db, item)

    if not epic or (
        user.role == "lead" and epic.assigned_to != user.id
    ):
        raise HTTPException(
            403,
            "You do not have access to this Epic."
        )

    if user.role == "developer":

        def contains_assignment(node):
            if any(task.assigned_to == user.id for task in node.tasks):
                return True

            return any(
                contains_assignment(child)
                for child in node.children
            )

        if not contains_assignment(item):
            raise HTTPException(
                403,
                "You do not have access to this WorkItem."
            )


def validate_parent(db, kind, parent_id):
    if kind == "epic":
        if parent_id is not None:
            raise HTTPException(
                400,
                "An Epic cannot have a parent."
            )

        return None

    if parent_id is None:
        raise HTTPException(
            400,
            f"A {kind} must have a parent."
        )

    parent = work_item_repository.get_by_id(db, parent_id)

    expected = {
        "feature": "epic",
        "story": "feature"
    }[kind]

    if not parent:
        raise HTTPException(404, "Parent WorkItem not found.")

    if parent.type != expected:
        raise HTTPException(
            400,
            f"A {kind} must belong to a {expected}."
        )

    return parent


def validate_epic_lead(db, lead_id):
    if lead_id is None:
        raise HTTPException(
            400,
            "An Epic must have an assigned Lead."
        )

    lead = user_repository.get_by_id(db, lead_id)

    if (
        not lead
        or lead.role != "lead"
        or not lead.is_active
        or lead.registration_status != "approved"
    ):
        raise HTTPException(
            400,
            "Assigned user must be an active, approved Lead."
        )

    return lead


def validate_developer(db, developer_id):
    if developer_id is None:
        return None

    developer = user_repository.get_by_id(db, developer_id)

    if (
        not developer
        or developer.role != "developer"
        or not developer.is_active
        or developer.registration_status != "approved"
    ):
        raise HTTPException(
            400,
            "Assigned user must be an active, approved Developer."
        )

    return developer


def validate_sprint(db, story_parent, sprint_id):
    if sprint_id is None:
        return

    sprint = work_item_repository.get_sprint_by_id(db, sprint_id)

    if not sprint:
        raise HTTPException(404, "Sprint not found.")

    epic = epic_of(db, story_parent)

    if not epic or sprint.epic_id != epic.id:
        raise HTTPException(
            400,
            "Sprint must belong to the same Epic as the Story."
        )


def create_work_item(db, data, user):
    if user.role not in ("superadmin", "manager", "lead"):
        raise HTTPException(
            403,
            "Only Superadmins, Leads and Managers can create WorkItems."
        )

    parent = validate_parent(db, data.type, data.parent_id)

    if data.type == "epic":
        if user.role not in ("superadmin", "manager"):
            raise HTTPException(
                403,
                "Only Superadmins and Managers can create Epics."
            )

        validate_epic_lead(db, data.assigned_to)

    else:
        if data.assigned_to is not None:
            raise HTTPException(
                400,
                "Only Epics can have an assigned Lead. "
                "Features and Stories inherit their Lead from the Epic."
            )

        if user.role == "lead":
            ensure_access(db, parent, user)

    if data.sprint_id is not None and data.type != "story":
        raise HTTPException(
            400,
            "Only Stories can belong to Sprints."
        )

    if data.type == "story":
        validate_sprint(db, parent, data.sprint_id)

    item = WorkItem(**data.model_dump())

    try:
        work_item_repository.create_work_item(db, item)

        if item.type == "story" and item.sprint_id is not None:
            work_item_repository.add_story_sprint_history(
                db,
                StorySprintHistory(
                    story_id=item.id,
                    sprint_id=item.sprint_id,
                    changed_by_id=user.id
                )
            )

        db.commit()
        db.refresh(item)

        return item

    except:
        db.rollback()
        raise


def get_work_item(db, item_id, user):
    item = work_item_repository.get_by_id(db, item_id)

    if not item:
        raise HTTPException(404, "WorkItem not found.")

    ensure_access(db, item, user)

    return item


def get_work_items(db, user, item_type=None):
    items = (
        work_item_repository.get_by_type(db, item_type)
        if item_type
        else work_item_repository.get_all(db)
    )

    if user.role in ("superadmin", "manager"):
        return items

    def has_developer_work(node):
        if any(task.assigned_to == user.id for task in node.tasks):
            return True

        return any(
            has_developer_work(child)
            for child in node.children
        )

    visible = []

    for item in items:
        epic = epic_of(db, item)

        if (
            user.role == "lead"
            and epic
            and epic.assigned_to == user.id
        ):
            visible.append(item)

        elif (
            user.role == "developer"
            and has_developer_work(item)
        ):
            visible.append(item)

    return visible


def update_work_item(db, item_id, data, user):
    item = work_item_repository.get_by_id(db, item_id)

    if not item:
        raise HTTPException(404, "WorkItem not found.")

    if (
        item.type == "epic"
        and user.role not in ("superadmin", "manager")
    ):
        raise HTTPException(
            403,
            "Only Superadmins and Managers can edit Epics."
        )

    ensure_access(db, item, user)

    updates = data.model_dump(exclude_unset=True)

    old_sprint_id = item.sprint_id
    parent = item.parent

    if "parent_id" in updates:
        parent = validate_parent(
            db,
            item.type,
            updates["parent_id"]
        )

        # Prevent cycles even if hierarchy is malformed.
        cursor = parent

        while cursor:
            if cursor.id == item.id:
                raise HTTPException(
                    400,
                    "A WorkItem cannot be moved under its own descendant."
                )

            cursor = cursor.parent

        if user.role == "lead" and parent:
            ensure_access(db, parent, user)

    if "assigned_to" in updates:
        if item.type == "epic":
            validate_epic_lead(db, updates["assigned_to"])

        elif updates["assigned_to"] is not None:
            raise HTTPException(
                400,
                "Only Epics can have an assigned Lead. "
                "Features and Stories inherit their Lead from the Epic."
            )

    if "sprint_id" in updates:
        if item.type != "story":
            raise HTTPException(
                400,
                "Only Stories can belong to Sprints."
            )

        validate_sprint(db, parent, updates["sprint_id"])

    elif "parent_id" in updates and item.type == "story":
        validate_sprint(db, parent, item.sprint_id)

    elif "parent_id" in updates and item.type == "feature":
        for child in item.children:
            if child.type == "story":
                validate_sprint(db, parent, child.sprint_id)

    for key, value in updates.items():
        setattr(item, key, value)

    if updates.get("status") == "Completed":
        item.completed_at = datetime.now(timezone.utc)

    elif "status" in updates:
        item.completed_at = None

    try:
        work_item_repository.flush_changes(db)

        if (
            "sprint_id" in updates
            and updates["sprint_id"] != old_sprint_id
        ):
            now = datetime.now(timezone.utc)

            if old_sprint_id is not None:
                previous = (
                    work_item_repository.get_active_story_sprint_history(
                        db,
                        item.id,
                        old_sprint_id
                    )
                )

                if previous:
                    previous.removed_at = now

            if updates["sprint_id"] is not None:
                work_item_repository.add_story_sprint_history(
                    db,
                    StorySprintHistory(
                        story_id=item.id,
                        sprint_id=updates["sprint_id"],
                        changed_by_id=user.id,
                        assigned_at=now
                    )
                )

        db.commit()
        db.refresh(item)

        return item

    except:
        db.rollback()
        raise


def delete_work_item(db, item_id, user):
    item = work_item_repository.get_by_id(db, item_id)

    if not item:
        raise HTTPException(404, "WorkItem not found.")

    if (
        item.type == "epic"
        and user.role not in ("superadmin", "manager")
    ):
        raise HTTPException(
            403,
            "Only Superadmins and Managers can delete Epics."
        )

    ensure_access(db, item, user)

    if item.children or item.tasks:
        raise HTTPException(
            409,
            "Cannot delete a WorkItem that has child WorkItems or Tasks."
        )

    try:
        work_item_repository.delete_work_item(db, item)
        db.commit()

    except:
        db.rollback()
        raise
