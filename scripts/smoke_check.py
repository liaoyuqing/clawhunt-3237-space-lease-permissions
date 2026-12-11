"""Read-only smoke check for the demo space/lease permission API.

Runs a few representative requests against an in-memory instance and prints one
JSON object per check. Exits non-zero if any expectation is not met.

    python -m scripts.smoke_check
"""

from __future__ import annotations

import json
import sys
from typing import Any

from fastapi.testclient import TestClient

from spacelease import demo_ids as ids
from spacelease.main import create_app

CASES: list[dict[str, Any]] = [
    {
        "name": "health is public",
        "method": "GET",
        "path": "/health",
        "token": None,
        "expect": 200,
    },
    {
        "name": "ops_manager lists site A workstations",
        "method": "GET",
        "path": "/api/space/workstations",
        "token": "demo-token-ops-a",
        "expect": 200,
    },
    {
        "name": "consultant lists own-company leases",
        "method": "GET",
        "path": "/api/space/leases",
        "token": "demo-token-consultant-1-a",
        "expect": 200,
    },
    {
        "name": "consultant cannot see another company lease",
        "method": "GET",
        "path": "/api/space/leases/" + ids.LEASE_A2,
        "token": "demo-token-consultant-1-a",
        "expect": 404,
    },
    {
        "name": "member_app is blocked before any lookup",
        "method": "GET",
        "path": "/api/space/workstations",
        "token": "demo-token-member-app-a",
        "expect": 403,
        "code": "BACKEND_ONLY",
    },
    {
        "name": "receptionist cannot create a lease",
        "method": "POST",
        "path": "/api/space/leases",
        "token": "demo-token-reception-a",
        "expect": 403,
        "body": {
            "company_id": ids.COMPANY_A1,
            "workstation_id": ids.WORKSTATION_A5,
            "start_date": "2026-04-01",
            "end_date": "2026-12-31",
            "monthly_rent_cents": 100000,
        },
    },
    {
        "name": "site B manager cannot read site A lease",
        "method": "GET",
        "path": "/api/space/leases/" + ids.LEASE_A1,
        "token": "demo-token-ops-b",
        "expect": 404,
    },
    {
        "name": "receptionist reads occupancy summary",
        "method": "GET",
        "path": "/api/space/occupancy",
        "token": "demo-token-reception-a",
        "expect": 200,
    },
    {
        "name": "member_manager reads own member leases",
        "method": "GET",
        "path": "/api/space/leases",
        "token": "demo-token-member-manager-1-a",
        "expect": 200,
    },
]


def main() -> int:
    failures = 0
    for case in CASES:
        app = create_app()
        client = TestClient(app)
        headers = {"X-Demo-Token": case["token"]} if case["token"] else {}
        response = client.request(
            case["method"], case["path"], headers=headers, json=case.get("body")
        )
        body = response.json() if response.content else {}
        detail = body.get("detail") if isinstance(body, dict) else None
        code = detail.get("code") if isinstance(detail, dict) else None
        ok = response.status_code == case["expect"]
        if "code" in case:
            ok = ok and code == case["code"]
        print(
            json.dumps(
                {
                    "check": case["name"],
                    "method": case["method"],
                    "path": case["path"],
                    "status": response.status_code,
                    "expect": case["expect"],
                    "code": code,
                    "ok": ok,
                },
                ensure_ascii=False,
            )
        )
        failures += 0 if ok else 1
    print(json.dumps({"failures": failures, "total": len(CASES)}, ensure_ascii=False))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
