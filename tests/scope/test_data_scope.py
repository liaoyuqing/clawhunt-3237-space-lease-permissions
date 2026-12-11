"""Row-level scope: same role, different ownership must yield 404."""

from spacelease import demo_ids as ids

TOKEN_CONSULTANT_1 = "demo-token-consultant-1-a"
TOKEN_CONSULTANT_2 = "demo-token-consultant-2-a"
TOKEN_MANAGER_1 = "demo-token-member-manager-1-a"
TOKEN_MANAGER_2 = "demo-token-member-manager-2-a"
TOKEN_OPS = "demo-token-ops-a"
TOKEN_RECEPTION = "demo-token-reception-a"


def _lease_ids(response) -> set[str]:
    return {item["id"] for item in response.json()["items"]}


def test_consultant_lists_only_own_customer_leases(client, auth) -> None:
    response = client.get("/api/space/leases", headers=auth(TOKEN_CONSULTANT_1))
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert _lease_ids(response) == {ids.LEASE_A1}


def test_consultant_other_customer_lease_is_404(client, auth) -> None:
    for lease_id in (ids.LEASE_A2, ids.LEASE_A3, ids.LEASE_B1):
        response = client.get(f"/api/space/leases/{lease_id}", headers=auth(TOKEN_CONSULTANT_1))
        assert response.status_code == 404, lease_id
        assert "澜图" not in response.text


def test_second_consultant_sees_only_own_customer(client, auth) -> None:
    response = client.get("/api/space/leases", headers=auth(TOKEN_CONSULTANT_2))
    assert _lease_ids(response) == {ids.LEASE_A2}
    other = client.get(f"/api/space/leases/{ids.LEASE_A1}", headers=auth(TOKEN_CONSULTANT_2))
    assert other.status_code == 404


def test_member_manager_lists_only_own_members(client, auth) -> None:
    response = client.get("/api/space/leases", headers=auth(TOKEN_MANAGER_1))
    assert response.status_code == 200
    assert _lease_ids(response) == {ids.LEASE_A1}


def test_member_manager_other_member_lease_is_404(client, auth) -> None:
    for lease_id in (ids.LEASE_A2, ids.LEASE_A3):
        response = client.get(f"/api/space/leases/{lease_id}", headers=auth(TOKEN_MANAGER_1))
        assert response.status_code == 404, lease_id


def test_second_member_manager_sees_only_own_member(client, auth) -> None:
    response = client.get("/api/space/leases", headers=auth(TOKEN_MANAGER_2))
    assert _lease_ids(response) == {ids.LEASE_A2}


def test_receptionist_cannot_read_leases(client, auth) -> None:
    response = client.get("/api/space/leases", headers=auth(TOKEN_RECEPTION))
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "FORBIDDEN"
    detail = client.get(f"/api/space/leases/{ids.LEASE_A1}", headers=auth(TOKEN_RECEPTION))
    assert detail.status_code == 403


def test_ops_manager_sees_whole_site(client, auth) -> None:
    response = client.get("/api/space/leases", headers=auth(TOKEN_OPS))
    assert _lease_ids(response) == {ids.LEASE_A1, ids.LEASE_A2, ids.LEASE_A3}


def test_history_follows_lease_visibility(client, auth) -> None:
    own = client.get(f"/api/space/leases/{ids.LEASE_A2}/history", headers=auth(TOKEN_CONSULTANT_2))
    assert own.status_code == 200
    assert own.json()["total"] == 2
    other = client.get(
        f"/api/space/leases/{ids.LEASE_A2}/history", headers=auth(TOKEN_CONSULTANT_1)
    )
    assert other.status_code == 404


def test_history_is_empty_for_new_lease(client, auth) -> None:
    response = client.get(f"/api/space/leases/{ids.LEASE_A1}/history", headers=auth(TOKEN_OPS))
    assert response.status_code == 200
    assert response.json()["items"] == []
