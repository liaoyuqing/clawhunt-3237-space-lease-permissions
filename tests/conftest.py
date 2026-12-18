"""Shared fixtures: a seeded app on the configured database and demo auth headers.

The database comes from SPACELEASE_DATABASE_URL (see spacelease.config); the
platform convention is PostgreSQL 16, and CI runs the suite against a
postgres:16 service. Every test starts from the same seeded dataset: the schema
is recreated per test, so row-level scoping, soft delete and UUID-shaped keys
are exercised on the real target engine rather than on SQLite.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from spacelease.config import database_url
from spacelease.db import make_engine
from spacelease.main import create_app
from spacelease.models import Base
from spacelease.seed import seed_demo_data


@pytest.fixture(scope="session")
def engine():
    db_engine = make_engine(database_url())
    Base.metadata.drop_all(db_engine)
    Base.metadata.create_all(db_engine)
    yield db_engine
    Base.metadata.drop_all(db_engine)
    db_engine.dispose()


@pytest.fixture()
def session_factory(engine):
    # Recreate the schema so each test starts from the same seeded demo data.
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as session:
        seed_demo_data(session)
        session.commit()
    yield factory


@pytest.fixture()
def client(session_factory):
    app = create_app(session_factory=session_factory)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def auth():
    def _headers(token: str, site_id: str | None = None) -> dict[str, str]:
        headers = {"X-Demo-Token": token}
        if site_id is not None:
            headers["X-Site-Id"] = site_id
        return headers

    return _headers
