"""IAM stub basics: health is open, backend endpoints require a token."""

from spacelease.errors import forbidden, unauthorized


def test_health_is_open(client) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_missing_token_is_401(client) -> None:
    response = client.get("/api/space/workstations")
    assert response.status_code == 401
    assert response.json()["detail"]["code"] == "UNAUTHENTICATED"


def test_unknown_token_is_401(client, auth) -> None:
    response = client.get("/api/space/workstations", headers=auth("demo-token-unknown"))
    assert response.status_code == 401


def test_error_helpers_are_machine_readable() -> None:
    not_authorized = unauthorized()
    not_allowed = forbidden("SITE_MISMATCH")
    assert not_authorized.status_code == 401
    assert not_authorized.detail == {"code": "UNAUTHENTICATED"}
    assert not_allowed.status_code == 403
    assert not_allowed.detail == {"code": "SITE_MISMATCH"}
