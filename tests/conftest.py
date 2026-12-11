"""Shared fixtures: a seeded in-memory app and demo auth headers."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from spacelease.db import make_engine
from spacelease.main import create_app
from spacelease.models import Base
from spacelease.seed import seed_demo_data


@pytest.fixture()
def session_factory():
    engine = make_engine("sqlite+pysqlite://")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as session:
        seed_demo_data(session)
        session.commit()
    yield factory
    engine.dispose()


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
