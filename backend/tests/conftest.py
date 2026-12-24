
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from tms.core.config import settings
from tms.database.base import Base
from tms.database.database_connection import get_db
from tms.main import app


@pytest.fixture(scope="session")
def test_engine():
    test_url = make_url(settings.DATABASE_URL).set(
        database="tms4_test"
    )

    engine = create_engine(
        test_url,
        echo=False,
        pool_pre_ping=True,
    )

    if engine.url.database != "tms4_test":
        raise RuntimeError(
            "Refusing to run tests on a non-test database."
        )

    # Create missing tables. Keep existing test tables between runs.
    Base.metadata.create_all(engine)

    yield engine

    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    db = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
