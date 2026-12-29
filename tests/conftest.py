"""Shared test setup. pytest loads this file before any test."""

import os

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, make_url, text

# The tests delete everything between runs, so they use a database of their
# own. This has to happen before the app is imported, because app/db.py reads
# DATABASE_URL when it loads.
main_url = make_url(os.environ["DATABASE_URL"])
test_url = main_url.set(database="slotrush_test")
os.environ["DATABASE_URL"] = test_url.render_as_string(hide_password=False)

from fastapi.testclient import TestClient  # noqa: E402

from app.db import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def test_database():
    """Create an empty test database and build its tables with the migrations."""
    server = create_engine(main_url, isolation_level="AUTOCOMMIT")
    with server.connect() as connection:
        connection.execute(text("DROP DATABASE IF EXISTS slotrush_test WITH (FORCE)"))
        connection.execute(text("CREATE DATABASE slotrush_test"))
    server.dispose()
    command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture
def db():
    """A database session, starting from empty tables."""
    with SessionLocal() as session:
        for table in reversed(Base.metadata.sorted_tables):
            session.execute(table.delete())
        session.commit()
        yield session


@pytest.fixture
def client(db):
    return TestClient(app)
