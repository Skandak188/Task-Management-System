
FROM python:3.13-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Configure Python and uv
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

# Copy project files
COPY . .

# Install dependencies from the lockfile
RUN uv sync --frozen --no-dev

# FastAPI port
EXPOSE 8000

# Apply database migrations, then start the API
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn tms.main:app --host 0.0.0.0 --port 8000"]
