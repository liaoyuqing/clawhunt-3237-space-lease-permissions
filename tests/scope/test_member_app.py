"""Member-app token must be rejected by every backend endpoint."""

import pytest

from scripts.render_matrix import ENDPOINT_ORDER
from spacelease import demo_ids as ids

TOKEN = "demo-token-member-app-a"
NEW_LEASE = {
    "company_id": ids.COMPANY_A1,
    "workstation_id": ids.WORKSTATION_A5,
    "start_date": "2026-04-01",
    "end_date": "2026-12-31",
    "monthly_rent_cents": 100000,
}


def _call(client, headers, endpoint: str):
    if endpoint == "GET /api/space/workstations":
        return client.get("/api/space/workstations", headers=headers)
    if endpoint == "GET /api/space/workstations/{id}":
        path = "/api/space/workstations/" + ids.WORKSTATION_A1
        return client.get(path, headers=headers)
    if endpoint == "PATCH /api/space/workstations/{id}":
        path = "/api/space/workstations/" + ids.WORKSTATION_A1
        return client.patch(path, headers=headers, json={"status": "reserved"})
    if endpoint == "POST /api/space/workstations":
        body = {"unit_id": ids.UNIT_A1, "code": "WS-DEMO-NEW", "capacity": 2}
        return client.post("/api/space/workstations", headers=headers, json=body)
    if endpoint == "GET /api/space/leases":
        return client.get("/api/space/leases", headers=headers)
    if endpoint == "GET /api/space/leases/{id}":
        return client.get("/api/space/leases/" + ids.LEASE_A1, headers=headers)
    if endpoint == "POST /api/space/leases":
        return client.post("/api/space/leases", headers=headers, json=NEW_LEASE)
    if endpoint == "PATCH /api/space/leases/{id}":
        path = "/api/space/leases/" + ids.LEASE_A1
        return client.patch(path, headers=headers, json={"status": "active"})
    if endpoint == "DELETE /api/space/leases/{id}":
        return client.delete("/api/space/leases/" + ids.LEASE_A1, headers=headers)
    if endpoint == "GET /api/space/occupancy":
        return client.get("/api/space/occupancy", headers=headers)
    if endpoint == "GET /api/space/units":
        return client.get("/api/space/units", headers=headers)
    if endpoint == "PATCH /api/space/units/{id}":
        path = "/api/space/units/" + ids.UNIT_A1
        return client.patch(path, headers=headers, json={"name": "改名"})
    if endpoint == "GET /api/space/leases/{id}/history":
        path = "/api/space/leases/" + ids.LEASE_A1 + "/history"
        return client.get(path, headers=headers)
    raise AssertionError("未实现的接口: " + endpoint)


@pytest.mark.parametrize("endpoint", ENDPOINT_ORDER)
def test_member_app_is_forbidden(client, auth, endpoint: str) -> None:
    response = _call(client, auth(TOKEN), endpoint)
    assert response.status_code == 403, endpoint
    assert response.json() == {"detail": {"code": "BACKEND_ONLY"}}
    assert "items" not in response.json()


def test_member_app_site_header_does_not_change_result(client, auth) -> None:
    response = client.get("/api/space/workstations", headers=auth(TOKEN, site_id=ids.SITE_B))
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "BACKEND_ONLY"
