# TMS4 Backend

FastAPI backend for a team task-management system. Python 3.13+, PostgreSQL, SQLAlchemy 2.x and Alembic.

## Setup

```bash
cd backend
cp .env.example .env
# Edit DATABASE_URL, SECRET_KEY, ALLOWED_EMAIL_DOMAIN and SMTP settings and `CORS_ORIGINS`.
uv sync
uv run alembic upgrade head
uv run uvicorn tms.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the API.

## First Manager

Public registration cannot create Managers. After migrations, provision the first Manager from a trusted terminal:

```bash
uv run python scripts/create_manager.py
```

Keep this script restricted to trusted operators. Do not expose it as an HTTP endpoint.

## Registration and access

1. A person registers with a company email address.
2. They verify the emailed one-time code.
3. Their account remains inactive and role-less (`registration_status=pending`).
4. A Manager assigns `developer` or `lead` using `PATCH /users/{user_id}/role?new_role=developer`.
5. Only then can the account log in.

Managers are provisioned separately. A public user cannot self-select a role.

## Main API groups

- `/auth`: register, verify email, resend OTP, login.
- `/users`: user list, recent registrations, role assignment and deactivation.
- `/work-items`: Epic / Feature / Story CRUD and filtering.
- `/sprints`: Sprint CRUD; Stories are assigned by `PATCH /work-items/{id}` with `sprint_id`.
- `/tasks`: task CRUD, assignment, status, activity and effective status.
- `/tasks/{id}/comments` and `/comments/{id}`: threaded discussions.
- `/tasks/{id}/prs`: PR links.
- `/tags` and `/tasks/{id}/tags`: tag management.
- `/comments/{id}/attachments`: attachment upload/list; `/attachments/{id}` delete.
- `/work-items/{id}/progress`: aggregate progress; `/work-items/{id}/sprint-history`: sprint movement history.
- `/dashboards/summary`: role-scoped task summary; Managers can also use `/dashboards/employees` and `/dashboards/employees/{user_id}` for employee summaries.

Priority values are 1 (low), 2 (normal), and 3 (high). Attachment upload accepts JPEG, PNG, GIF, WebP, PDF and plain text, up to 10 MiB per file. Files are stored under `backend/uploads/discussions`; mount that directory on persistent private storage in production and serve files only through an authenticated download endpoint (not a public static mount).

## Important implementation notes

- WorkItem hierarchy is Epic → Feature → Story; Task belongs to Story.
- A Story can only use a Sprint belonging to its Epic.
- WorkItem moves are cycle-checked and Story Sprint changes are recorded in `story_sprint_history`.
- Story/Feature/Epic progress is derived from descendant task progress; a work item without tasks reports 0.
- Task effective status is computed as completed, overdue, in-progress or pending.
- The API is synchronous SQLAlchemy and uses request-scoped database sessions.

## Verification

Run these checks after installing the declared dependencies:

```bash
uv run python -m compileall -q src scripts
uv run --with pytest pytest -q
uv run alembic current
uv run alembic check
```

The included smoke test uses an isolated SQLite database and exercises a core API workflow. It does not verify PostgreSQL-specific behaviour, SMTP delivery, or production file persistence. Before deployment, run the tests against a disposable PostgreSQL database and verify SMTP and private persistent attachment storage in the target environment.
