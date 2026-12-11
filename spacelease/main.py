"""FastAPI application factory for the demo space and lease module."""

from fastapi import FastAPI
from sqlalchemy.orm import Session, sessionmaker

from spacelease.api import router
from spacelease.config import database_url
from spacelease.db import make_engine, make_session_factory
from spacelease.models import Base
from spacelease.seed import seed_demo_data

DESCRIPTION = "会员空间平台 · 空间与租约（虚构演示数据，IAM 使用接口桩）"


def create_app(session_factory: sessionmaker[Session] | None = None) -> FastAPI:
    if session_factory is None:
        engine = make_engine(database_url())
        Base.metadata.create_all(engine)
        session_factory = make_session_factory(engine)
        with session_factory() as session:
            seed_demo_data(session)
            session.commit()

    app = FastAPI(title=DESCRIPTION, version="1.0.0")
    app.state.session_factory = session_factory
    app.include_router(router, prefix="/api")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
