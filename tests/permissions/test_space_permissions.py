"""Role x endpoint matrix: one test case per cell of matrix.yaml."""

from pathlib import Path

import pytest
import yaml

from spacelease import demo_ids as ids

MATRIX_PATH = Path(__file__).with_name("matrix.yaml")
MATRIX = yaml.safe_load(MATRIX_PATH.read_text(encoding="utf-8"))

ROLE_TOKENS = {
    "ops_manager": "demo-token-ops-a",
    "invest_manager": "demo-token-invest-a",
    "invest_consultant": "demo-token-consultant-1-a",
    "member_manager": "demo-token-member-manager-1-a",
    "receptionist": "demo-token-reception-a",
    "member_app": "demo-token-member-app-a",
}

PROBES = {
    "ops_manager": {
        "workstation_id": ids.WORKSTATION_A1,
        "lease_id": ids.LEASE_A1,
        "unit_id": ids.UNIT_A1,
    },
    "invest_manager": {
        "workstation_id": ids.WORKSTATION_A1,
        "lease_id": ids.LEASE_A1,
        "unit_id": ids.UNIT_A1,
    },
    "invest_consultant": {
        "workstation_id": ids.WORKSTATION_A1,
        "lease_id": ids.LEASE_A1,
        "unit_id": ids.UNIT_A1,
    },
    "member_manager": {
        "workstation_id": ids.WORKSTATION_A2,
        "lease_id": ids.LEASE_A1,
        "unit_id": ids.UNIT_A1,
    },
    "receptionist": {
        "workstation_id": ids.WORKSTATION_A1,
        "lease_id": ids.LEASE_A1,
        "unit_id": ids.UNIT_A1,
    },
    "member_app": {
        "workstation_id": ids.WORKSTATION_A1,
        "lease_id": ids.LEASE_A1,
        "unit_id": ids.UNIT_A1,
    },
}

NEW_LEASE_BODY = {
    "company_id": ids.COMPANY_A1,
    "workstation_id": ids.WORKSTATION_A5,
    "start_date": "2026-04-01",
    "end_date": "2026-12-31",
    "monthly_rent_cents": 100000,
}

ROLES = list(MATRIX["roles"])
ENDPOINTS = list(MATRIX["endpoints"])

CASES = [
    (role, endpoint, MATRIX["roles"][role]["endpoints"][endpoint]["expect"])
    for role in ROLES
    for endpoint in ENDPOINTS
]


def _call(client, headers, role: str, endpoint: str):
    probe = PROBES[role]
    if endpoint == "GET /api/space/workstations":
        return client.get("/api/space/workstations", headers=headers)
    if endpoint == "GET /api/space/workstations/{id}":
        path = "/api/space/workstations/" + probe["workstation_id"]
        return client.get(path, headers=headers)
    if endpoint == "PATCH /api/space/workstations/{id}":
        path = "/api/space/workstations/" + probe["workstation_id"]
        return client.patch(path, headers=headers, json={"status": "reserved"})
    if endpoint == "POST /api/space/workstations":
        body = {"unit_id": probe["unit_id"], "code": "WS-DEMO-NEW", "capacity": 2}
        return client.post("/api/space/workstations", headers=headers, json=body)
    if endpoint == "GET /api/space/leases":
        return client.get("/api/space/leases", headers=headers)
    if endpoint == "GET /api/space/leases/{id}":
        return client.get("/api/space/leases/" + probe["lease_id"], headers=headers)
    if endpoint == "POST /api/space/leases":
        return client.post("/api/space/leases", headers=headers, json=NEW_LEASE_BODY)
    if endpoint == "PATCH /api/space/leases/{id}":
        path = "/api/space/leases/" + probe["lease_id"]
        return client.patch(path, headers=headers, json={"monthly_rent_cents": 131400})
    if endpoint == "DELETE /api/space/leases/{id}":
        return client.delete("/api/space/leases/" + probe["lease_id"], headers=headers)
    if endpoint == "GET /api/space/occupancy":
        return client.get("/api/space/occupancy", headers=headers)
    if endpoint == "GET /api/space/units":
        return client.get("/api/space/units", headers=headers)
    if endpoint == "PATCH /api/space/units/{id}":
        path = "/api/space/units/" + probe["unit_id"]
        return client.patch(path, headers=headers, json={"name": "演示单元改名"})
    if endpoint == "GET /api/space/leases/{id}/history":
        path = "/api/space/leases/" + probe["lease_id"] + "/history"
        return client.get(path, headers=headers)
    raise AssertionError("矩阵中出现未实现的接口: " + endpoint)


@pytest.mark.parametrize(
    ("role", "endpoint", "expect"),
    CASES,
    ids=[role + "|" + endpoint for role, endpoint, _ in CASES],
)
def test_matrix_cell(client, auth, role: str, endpoint: str, expect: str) -> None:
    headers = auth(ROLE_TOKENS[role])
    response = _call(client, headers, role, endpoint)

    if expect == "empty":
        assert response.status_code == 200, (role, endpoint, response.text)
        assert response.json()["items"] == []
        return

    assert response.status_code == int(expect), (role, endpoint, response.text)
    if expect == "403":
        assert response.json()["detail"]["code"] in {"FORBIDDEN", "BACKEND_ONLY"}
    if expect == "404":
        assert response.json()["detail"]["code"] == "NOT_FOUND"
