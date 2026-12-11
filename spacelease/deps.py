"""FastAPI dependencies: database session and demo IAM principal."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from spacelease.auth import DEMO_PRINCIPALS, Principal
from spacelease.errors import forbidden, unauthorized


def get_session(request: Request) -> Iterator[Session]:
    factory = request.app.state.session_factory
    with factory() as session:
        yield session


def get_principal(
    x_demo_token: Annotated[str | None, Header(alias="X-Demo-Token")] = None,
    x_site_id: Annotated[str | None, Header(alias="X-Site-Id")] = None,
) -> Principal:
    """Resolve the demo token and reject member-app and site overrides."""
    principal = DEMO_PRINCIPALS.get(x_demo_token or "")
    if principal is None:
        raise unauthorized()
    if not principal.is_backend:
        raise forbidden("BACKEND_ONLY")
    if x_site_id and x_site_id != principal.site_id:
        raise forbidden("SITE_MISMATCH")
    return principal


SessionDep = Annotated[Session, Depends(get_session)]
PrincipalDep = Annotated[Principal, Depends(get_principal)]
