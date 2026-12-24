
from tms.models.user import User
from tms.core.security import create_access_token, hash_password


def test_unauthenticated_user_cannot_create_epic(client):
    response = client.post(
        "/work-items",
        json={
            "type": "epic",
            "title": "Unauthorized Epic",
        },
    )

    assert response.status_code == 401


def test_developer_cannot_create_epic(client, db_session):
    developer = User(
        name="Test Developer",
        email="testdeveloper@example.com",
        employee_id="TEST-D-1",
        password_hash=hash_password("pw"),
        role="developer",
        registration_status="approved",
        is_active=True,
        is_email_verified=True,
    )

    db_session.add(developer)
    db_session.flush()

    token = create_access_token(developer.id)

    response = client.post(
        "/work-items",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "type": "epic",
            "title": "Developer Epic",
        },
    )

    assert response.status_code == 403


def test_invalid_login_credentials(client):
    response = client.post(
        "/auth/login",
        json={
            "identifier": "nobody@example.com",
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 401


def test_pending_user_cannot_login(client, db_session):
    pending = User(
        name="Pending User",
        email="pending_test@example.com",
        employee_id="TEST-PENDING-1",
        password_hash=hash_password("password123"),
        role=None,
        registration_status="pending",
        is_active=False,
        is_email_verified=True,
    )

    db_session.add(pending)
    db_session.flush()

    response = client.post(
        "/auth/login",
        json={
            "identifier": "pending_test@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 403


def test_developer_cannot_change_user_role(client, db_session):
    developer = User(
        name="Test Developer",
        email="approve_test@example.com",
        employee_id="TEST-APPROVE-1",
        password_hash=hash_password("password123"),
        role="developer",
        registration_status="approved",
        is_active=True,
        is_email_verified=True,
    )

    db_session.add(developer)
    db_session.flush()

    token = create_access_token(developer.id)

    response = client.patch(
        "/users/1/role",
        params={"new_role": "lead"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403