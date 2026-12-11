"""Cross-site access must look like a missing object, not a forbidden one."""

from uuid import uuid4

from spacelease import demo_ids as ids

TOKEN_A = "demo-token-ops-a"
TOKEN_B = "demo-token-ops-b"


def test_cross_site_lease_detail_is_404(client, auth) -> None:
    response = client.get(f"/api/space/leases/{ids.LEASE_B1}", headers=auth(TOKEN_A))
    assert response.status_code == 404
    assert response.json() == {"detail": {"code": "NOT_FOUND"}}
    assert "青禾" not in response.text
    assert "company_id" not in response.text


def test_cross_site_workstation_detail_is_404(client, auth) -> None:
    response = client.get(f"/api/space/workstations/{ids.WORKSTATION_B1}", headers=auth(TOKEN_A))
    assert response.status_code == 404
    assert "unit_id" not in response.text


def test_cross_site_update_is_404(client, auth) -> None:
    response = client.patch(
        f"/api/space/leases/{ids.LEASE_B1}",
        headers=auth(TOKEN_A),
        json={"monthly_rent_cents": 1},
    )
    assert response.status_code == 404


def test_cross_site_delete_is_404(client, auth) -> None:
    response = client.delete(f"/api/space/leases/{ids.LEASE_B1}", headers=auth(TOKEN_A))
    assert response.status_code == 404


def test_cross_site_unit_update_is_404(client, auth) -> None:
    response = client.patch(
        f"/api/space/units/{ids.UNIT_B1}",
        headers=auth(TOKEN_A),
        json={"name": "改名"},
    )
    assert response.status_code == 404


def test_cross_site_workstation_create_uses_foreign_unit(client, auth) -> None:
    response = client.post(
        "/api/space/workstations",
        headers=auth(TOKEN_A),
        json={"unit_id": ids.UNIT_B1, "code": "WS-DEMO-SITE-B", "capacity": 1},
    )
    assert response.status_code == 404
    assert response.json() == {"detail": {"code": "NOT_FOUND"}}


def test_workstation_create_is_scoped_to_own_site(client, auth) -> None:
    response = client.post(
        "/api/space/workstations",
        headers=auth(TOKEN_A),
        json={"unit_id": ids.UNIT_A1, "code": "WS-DEMO-SITE-A", "capacity": 2},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["site_id"] == ids.SITE_A
    assert body["unit_id"] == ids.UNIT_A1
    listed = client.get("/api/space/workstations", headers=auth(TOKEN_A)).json()
    assert body["id"] in {item["id"] for item in listed["items"]}


def test_existing_and_missing_ids_are_indistinguishable(client, auth) -> None:
    headers = auth(TOKEN_A)
    existing = client.get(f"/api/space/leases/{ids.LEASE_B1}", headers=headers)
    missing = client.get(f"/api/space/leases/{uuid4()}", headers=headers)
    assert existing.status_code == missing.status_code == 404
    assert existing.json() == missing.json()
    assert existing.content == missing.content


def test_lists_only_contain_own_site(client, auth) -> None:
    response = client.get("/api/space/leases", headers=auth(TOKEN_A))
    body = response.json()
    assert response.status_code == 200
    assert body["total"] == 3
    assert {item["site_id"] for item in body["items"]} == {ids.SITE_A}
    ids_in_list = {item["id"] for item in body["items"]}
    assert ids.LEASE_B1 not in ids_in_list


def test_unit_and_occupancy_lists_only_contain_own_site(client, auth) -> None:
    units = client.get("/api/space/units", headers=auth(TOKEN_A)).json()
    assert {item["site_id"] for item in units["items"]} == {ids.SITE_A}
    assert ids.UNIT_B1 not in {item["id"] for item in units["items"]}
    occupancy = client.get("/api/space/occupancy", headers=auth(TOKEN_A)).json()
    assert occupancy["total"] == 5


def test_site_header_mismatch_is_403(client, auth) -> None:
    response = client.get("/api/space/workstations", headers=auth(TOKEN_A, site_id=ids.SITE_B))
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "SITE_MISMATCH"


def test_site_header_matching_session_is_allowed(client, auth) -> None:
    response = client.get("/api/space/workstations", headers=auth(TOKEN_A, site_id=ids.SITE_A))
    assert response.status_code == 200


def test_site_b_staff_cannot_reach_site_a(client, auth) -> None:
    response = client.get(f"/api/space/leases/{ids.LEASE_A1}", headers=auth(TOKEN_B))
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "NOT_FOUND"


def test_cross_site_create_uses_foreign_company_or_workstation(client, auth) -> None:
    headers = auth(TOKEN_A)
    foreign_company = client.post(
        "/api/space/leases",
        headers=headers,
        json={
            "company_id": ids.COMPANY_B1,
            "workstation_id": ids.WORKSTATION_A5,
            "start_date": "2026-04-01",
            "end_date": "2026-12-31",
            "monthly_rent_cents": 1000,
        },
    )
    assert foreign_company.status_code == 404
    foreign_workstation = client.post(
        "/api/space/leases",
        headers=headers,
        json={
            "company_id": ids.COMPANY_A1,
            "workstation_id": ids.WORKSTATION_B1,
            "start_date": "2026-04-01",
            "end_date": "2026-12-31",
            "monthly_rent_cents": 1000,
        },
    )
    assert foreign_workstation.status_code == 404
