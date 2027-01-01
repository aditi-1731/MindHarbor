import os
import pytest
from argon2 import PasswordHasher
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app import models  # noqa: F401 - Ensure all SQLAlchemy models are registered on Base.metadata
from app.core import security
from app.core.config import settings
from app.database.session import Base, get_db
from app.main import app


def _validate_test_database_url() -> str:
    """
    Validate TEST_DATABASE_URL before running any tests so pytest can never
    accidentally touch the development database (mindharbor_db).
    """
    test_url = (os.getenv("TEST_DATABASE_URL") or settings.TEST_DATABASE_URL or "").strip()
    dev_url = (os.getenv("DATABASE_URL") or settings.DATABASE_URL or "").strip()

    if not test_url:
        raise RuntimeError(
            "TEST_DATABASE_URL is not set. Configure a dedicated test database "
            "(e.g. mindharbor_test) in backend/.env before running pytest."
        )

    parsed_test = make_url(test_url)
    parsed_dev = make_url(dev_url) if dev_url else None
    db_name = parsed_test.database or ""

    if "test" not in db_name.lower():
        raise RuntimeError(
            f"Refusing to run tests against database '{db_name}': "
            "TEST_DATABASE_URL database name must contain 'test'."
        )

    if test_url == dev_url or (
        parsed_dev is not None
        and parsed_test.host == parsed_dev.host
        and parsed_test.port == parsed_dev.port
        and parsed_test.database == parsed_dev.database
    ):
        raise RuntimeError(
            "Refusing to run tests: TEST_DATABASE_URL must not point to the same "
            "database as DATABASE_URL."
        )

    return test_url


TEST_DB_URL = _validate_test_database_url()
test_engine = create_engine(TEST_DB_URL, pool_pre_ping=True)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Create all schema tables at session start and drop them on teardown."""
    Base.metadata.create_all(bind=test_engine)
    try:
        yield
    finally:
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


@pytest.fixture()
def db_session():
    """
    Provide a transaction-isolated SQLAlchemy session per test.
    Uses SAVEPOINT mode so endpoint .commit() calls do not persist across tests.
    """
    connection = test_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture(scope="session", autouse=True)
def fast_argon2_for_tests():
    """
    Use low-cost Argon2 parameters ONLY during pytest runs to keep tests fast.
    Production defaults in app/core/security.py are never modified.
    """
    original_hasher = security.ph
    security.ph = PasswordHasher(time_cost=1, memory_cost=1024, parallelism=1)
    try:
        yield
    finally:
        security.ph = original_hasher


@pytest.fixture()
def client(db_session: Session):
    """FastAPI TestClient wired to the isolated test database session."""

    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
