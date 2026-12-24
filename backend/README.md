# TMS4 Backend

A Task Management System backend built with **FastAPI, SQLAlchemy, PostgreSQL, and Alembic**.

## Tech Stack

- Python 3.13+
- FastAPI
- SQLAlchemy 2.x
- PostgreSQL 17
- Alembic
- Pydantic Settings
- uv
- Docker & Docker Compose

## Project Structure

```text
backend/
├── alembic/
│   └── versions/
├── src/
│   └── tms/
│       ├── cli/
│       ├── controllers/
│       ├── core/
│       ├── database/
│       ├── models/
│       ├── repositories/
│       ├── schemas/
│       └── services/
├── tests/
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── uv.lock
└── .env.example
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Skandak188/Task-Management-System.git
cd Task-Management-System/backend
```

### 2. Configure environment variables

Create a `.env` file using `.env.example` as a template.

```bash
cp .env.example .env
```

Update the values in `.env`, including:

- PostgreSQL credentials
- Secret key
- Email/SMTP configuration
- Allowed email domain

Never commit your actual `.env` file.

### 3. Run with Docker

Make sure Docker and Docker Compose are installed.

```bash
docker compose up --build -d
```

The API will be available at:

- API: http://localhost:8000
- Swagger documentation: http://localhost:8000/docs

Docker Compose starts PostgreSQL and the API. Database migrations are applied when the API container starts.

### 4. Create the first Superadmin

After the containers are running:

```bash
docker compose exec -it api python -m tms.cli.create_superadmin
```

Follow the prompts to create the initial Superadmin account.

This command should only be run by a trusted administrator. Public registration cannot create Superadmin accounts.

## Running Without Docker

From the `backend` directory:

```bash
uv sync
```

Configure `.env` with a PostgreSQL database that is accessible from your machine.

Apply migrations:

```bash
uv run alembic upgrade head
```

Start the development server:

```bash
uv run uvicorn tms.main:app --reload
```

Create the initial Superadmin:

```bash
uv run python -m tms.cli.create_superadmin
```

## Main Features

- User registration and email verification
- Role-based access control
- Superadmin and Manager administration
- Epic, Feature, and Story management
- Task creation, assignment, reassignment, and status tracking
- Task activity history
- Sprint management and Story sprint history
- Threaded task discussions and attachments
- Tags and pull request links
- Progress tracking and dashboards

## Database Migrations

Create a migration:

```bash
uv run alembic revision --autogenerate -m "describe your change"
```

Apply migrations:

```bash
uv run alembic upgrade head
```

Check migration status:

```bash
uv run alembic current
```

## Running Tests

```bash
uv run --with pytest pytest
```

Use a disposable test database when running tests that interact with PostgreSQL.

## Production Notes

- Use strong, unique secrets and database credentials.
- Configure SMTP with valid credentials.
- Use HTTPS through a reverse proxy.
- Persist PostgreSQL data and uploaded files.
- Back up the database and uploaded files.
- Do not expose PostgreSQL directly to the public internet.
- Do not commit secrets, local databases, or uploaded files.