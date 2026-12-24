
from tms.models.user import User
from tms.core.security import create_access_token, hash_password


def test_core_workflow(client, db_session):
    # Create test users.
    manager = User(
        name="Manager",
        email="manager@example.com",
        employee_id="M-1",
        password_hash=hash_password("pw"),
        role="manager",
        registration_status="approved",
        is_active=True,
        is_email_verified=True,
    )

    developer = User(
        name="Developer",
        email="developer@example.com",
        employee_id="D-1",
        password_hash=hash_password("pw"),
        role="developer",
        registration_status="approved",
        is_active=True,
        is_email_verified=True,
    )

    developer2 = User(
        name="Developer Two",
        email="developer2@example.com",
        employee_id="D-2",
        password_hash=hash_password("pw"),
        role="developer",
        registration_status="approved",
        is_active=True,
        is_email_verified=True,
    )

    pending = User(
        name="Pending",
        email="pending@example.com",
        employee_id="P-1",
        password_hash=hash_password("pw"),
        role=None,
        registration_status="pending",
        is_active=False,
        is_email_verified=True,
    )

    db_session.add_all([manager, developer, developer2, pending])
    db_session.flush()

    manager_id = manager.id
    developer_id = developer.id
    developer2_id = developer2.id
    pending_id = pending.id

    manager_token = create_access_token(manager_id)

    auth = {
        "Authorization": f"Bearer {manager_token}"
    }

    # Create Epic.
    epic = client.post(
        "/work-items",
        headers=auth,
        json={"type": "epic", "title": "Epic"},
    )

    assert epic.status_code == 201
    epic_id = epic.json()["id"]

    # Create Feature.
    feature = client.post(
        "/work-items",
        headers=auth,
        json={
            "type": "feature",
            "title": "Feature",
            "parent_id": epic_id,
        },
    )

    assert feature.status_code == 201

    # Create Sprint.
    sprint = client.post(
        "/sprints",
        headers=auth,
        json={
            "name": "Sprint 1",
            "epic_id": epic_id,
            "start_date": "2026-12-22T00:00:00Z",
            "end_date": "2027-01-05T00:00:00Z",
        },
    )

    assert sprint.status_code == 201

    # Create Story.
    story = client.post(
        "/work-items",
        headers=auth,
        json={
            "type": "story",
            "title": "Story",
            "parent_id": feature.json()["id"],
            "sprint_id": sprint.json()["id"],
        },
    )

    assert story.status_code == 201

    # Create Task.
    task = client.post(
        "/tasks",
        headers=auth,
        json={
            "story_id": story.json()["id"],
            "title": "Task",
            "assigned_to": developer_id,
            "priority": 2,
            "estimated_hours": 3,
        },
    )

    assert task.status_code == 201

    # Developer reassigns Task and changes status.
    developer_auth = {
        "Authorization": f"Bearer {create_access_token(developer_id)}"
    }

    moved = client.patch(
        f"/tasks/{task.json()['id']}",
        headers=developer_auth,
        json={
            "assigned_to": developer2_id,
            "status": "In Progress",
        },
    )

    assert moved.status_code == 200

    # Manager adds a comment.
    comment = client.post(
        f"/tasks/{task.json()['id']}/comments",
        headers=auth,
        json={"content": "First comment"},
    )

    assert comment.status_code == 201

    # Remove Story from Sprint.
    move = client.patch(
        f"/work-items/{story.json()['id']}",
        headers=auth,
        json={"sprint_id": None},
    )

    assert move.status_code == 200

    # Verify Sprint movement history.
    history = client.get(
        f"/work-items/{story.json()['id']}/sprint-history",
        headers=auth,
    )

    assert history.status_code == 200
    assert history.json()[0]["removed_at"] is not None

    # Pending user cannot log in.
    pending_login = client.post(
        "/auth/login",
        json={
            "identifier": "pending@example.com",
            "password": "pw",
        },
    )

    assert pending_login.status_code == 403

    # Manager approves pending user.
    approval = client.patch(
        f"/users/{pending_id}/role?new_role=developer",
        headers=auth,
    )

    assert approval.status_code == 200
    assert approval.json()["is_active"] is True

    # Approved user can now log in.
    approved_login = client.post(
        "/auth/login",
        json={
            "identifier": "pending@example.com",
            "password": "pw",
        },
    )

    assert approved_login.status_code == 200
