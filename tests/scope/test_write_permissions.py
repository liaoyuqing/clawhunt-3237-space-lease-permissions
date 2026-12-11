"""Write permissions, validation and soft-delete behaviour."""

from spacelease import demo_ids as ids

TOKEN_OPS = "demo-token-ops-a"
TOKEN_CONSULTANT = "demo-token-consultant-1-a"
TOKEN_MANAGER = "demo-token-member-manager-1-a"
TOKEN_RECEPTION = "demo-token-reception-a"

NEW_LEASE = {
    "company_id": ids.COMPANY_A1,
    "workstation_id": ids.WORKSTATION_A5,
    "start_date": "2026-04-01",
    "end_date": "2026-12-31",
    "monthly_rent_cents": 100000,
}


def test_consultant_cannot_write_leases(client, auth) -> None:
    headers = auth(TOKEN_CONSULTANT)
    assert client.post("/api/space/leases", headers=headers, json=NEW_LEASE).status_code == 403
    path = f"/api/space/leases/{ids.LEASE_A1}"
    assert client.patch(path, headers=headers, json={"status": "active"}).status_code == 403
    assert client.delete(path, headers=headers).status_code == 403


def test_consultant_cannot_update_space(client, auth) -> None:
    headers = auth(TOKEN_CONSULTANT)
    workstation = client.patch(
        f"/api/space/workstations/{ids.WORKSTATION_A1}",
        headers=headers,
        json={"status": "reserved"},
    )
    assert workstation.status_code == 403
    unit = client.patch(f"/api/space/units/{ids.UNIT_A1}", headers=headers, json={"name": "改名"})
    assert unit.status_code == 403


def test_receptionist_cannot_update_workstation(client, auth) -> None:
    response = client.patch(
        f"/api/space/workstations/{ids.WORKSTATION_A1}",
        headers=auth(TOKEN_RECEPTION),
        json={"status": "maintenance"},
    )
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "FORBIDDEN"


def test_member_manager_cannot_create_lease(client, auth) -> None:
    response = client.post("/api/space/leases", headers=auth(TOKEN_MANAGER), json=NEW_LEASE)
    assert response.status_code == 403


def test_ops_manager_can_create_lease(client, auth) -> None:
    response = client.post("/api/space/leases", headers=auth(TOKEN_OPS), json=NEW_LEASE)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "draft"
    assert body["site_id"] == ids.SITE_A
    assert body["monthly_rent_cents"] == 100000
    created = client.get(f"/api/space/leases/{body['id']}", headers=auth(TOKEN_OPS))
    assert created.status_code == 200
    listed = client.get("/api/space/leases", headers=auth(TOKEN_OPS)).json()
    assert listed["total"] == 4


def test_create_lease_rejects_body_site_id(client, auth) -> None:
    payload = dict(NEW_LEASE)
    payload["site_id"] = ids.SITE_B
    response = client.post("/api/space/leases", headers=auth(TOKEN_OPS), json=payload)
    assert response.status_code == 422


def test_create_lease_rejects_foreign_company(client, auth) -> None:
    payload = dict(NEW_LEASE)
    payload["company_id"] = ids.COMPANY_B1
    response = client.post("/api/space/leases", headers=auth(TOKEN_OPS), json=payload)
    assert response.status_code == 404


def test_create_lease_rejects_occupied_workstation(client, auth) -> None:
    payload = dict(NEW_LEASE)
    payload["workstation_id"] = ids.WORKSTATION_A1
    response = client.post("/api/space/leases", headers=auth(TOKEN_OPS), json=payload)
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "WORKSTATION_OCCUPIED"


def test_create_lease_rejects_bad_date_range(client, auth) -> None:
    payload = dict(NEW_LEASE)
    payload["start_date"] = "2026-12-01"
    payload["end_date"] = "2026-04-01"
    response = client.post("/api/space/leases", headers=auth(TOKEN_OPS), json=payload)
    assert response.status_code == 422


def test_empty_patch_body_is_rejected(client, auth) -> None:
    response = client.patch(f"/api/space/leases/{ids.LEASE_A1}", headers=auth(TOKEN_OPS), json={})
    assert response.status_code == 422


def test_patch_lease_updates_rent_and_history(client, auth) -> None:
    headers = auth(TOKEN_OPS)
    response = client.patch(
        f"/api/space/leases/{ids.LEASE_A2}",
        headers=headers,
        json={"monthly_rent_cents": 185000},
    )
    assert response.status_code == 200
    assert response.json()["monthly_rent_cents"] == 185000
    history = client.get(f"/api/space/leases/{ids.LEASE_A2}/history", headers=headers)
    assert history.json()["total"] == 3
    assert history.json()["items"][-1]["action"] == "updated"


def test_patch_lease_rejects_end_before_start(client, auth) -> None:
    response = client.patch(
        f"/api/space/leases/{ids.LEASE_A2}",
        headers=auth(TOKEN_OPS),
        json={"end_date": "2025-12-01"},
    )
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "INVALID_DATE_RANGE"


def test_soft_delete_hides_lease(client, auth) -> None:
    headers = auth(TOKEN_OPS)
    response = client.delete(f"/api/space/leases/{ids.LEASE_A3}", headers=headers)
    assert response.status_code == 200
    assert response.json() == {"id": ids.LEASE_A3, "deleted": True}
    detail = client.get(f"/api/space/leases/{ids.LEASE_A3}", headers=headers)
    assert detail.status_code == 404
    listed = client.get("/api/space/leases", headers=headers).json()
    assert listed["total"] == 2
    assert ids.LEASE_A3 not in {item["id"] for item in listed["items"]}


def test_workstation_update_by_ops_manager(client, auth) -> None:
    headers = auth(TOKEN_OPS)
    response = client.patch(
        f"/api/space/workstations/{ids.WORKSTATION_A5}",
        headers=headers,
        json={"status": "reserved", "capacity": 2},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "reserved"
    assert response.json()["capacity"] == 2


def test_unit_update_by_ops_manager(client, auth) -> None:
    response = client.patch(
        f"/api/space/units/{ids.UNIT_A1}",
        headers=auth(TOKEN_OPS),
        json={"name": "一层接待区（演示改名）"},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "一层接待区（演示改名）"
