"""Insert the fictional demo dataset used by the API and the tests.

Two sites, seven staff accounts, four companies, six workstations and
four leases. Names, tokens and rents are entirely made up.
"""

from datetime import UTC, date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from spacelease import demo_ids as ids
from spacelease.models import Company, Lease, LeaseHistory, Site, Staff, Unit, Workstation


def seed_demo_data(session: Session) -> None:
    """Seed the demo dataset once; subsequent calls are no-ops."""
    if session.scalar(select(func.count()).select_from(Site)):
        return

    org = ids.ORG_ID
    session.add_all(
        [
            Site(id=ids.SITE_A, org_id=org, name="云栖会所（演示）", code="DEMO-A"),
            Site(id=ids.SITE_B, org_id=org, name="临江会所（演示）", code="DEMO-B"),
        ]
    )
    session.flush()  # PostgreSQL enforces FKs: parents must exist before children

    session.add_all(
        [
            Staff(
                id=ids.STAFF_OPS_A,
                org_id=org,
                site_id=ids.SITE_A,
                name="运营主管甲",
                role="ops_manager",
            ),
            Staff(
                id=ids.STAFF_INVEST_A,
                org_id=org,
                site_id=ids.SITE_A,
                name="招商负责人甲",
                role="invest_manager",
            ),
            Staff(
                id=ids.STAFF_CONSULTANT_1_A,
                org_id=org,
                site_id=ids.SITE_A,
                name="招商顾问甲",
                role="invest_consultant",
            ),
            Staff(
                id=ids.STAFF_CONSULTANT_2_A,
                org_id=org,
                site_id=ids.SITE_A,
                name="招商顾问乙",
                role="invest_consultant",
            ),
            Staff(
                id=ids.STAFF_MEMBER_MANAGER_1_A,
                org_id=org,
                site_id=ids.SITE_A,
                name="会员经理甲",
                role="member_manager",
            ),
            Staff(
                id=ids.STAFF_MEMBER_MANAGER_2_A,
                org_id=org,
                site_id=ids.SITE_A,
                name="会员经理乙",
                role="member_manager",
            ),
            Staff(
                id=ids.STAFF_RECEPTION_A,
                org_id=org,
                site_id=ids.SITE_A,
                name="前台甲",
                role="receptionist",
            ),
            Staff(
                id=ids.MEMBER_APP_A,
                org_id=org,
                site_id=ids.SITE_A,
                name="演示会员甲",
                role="member_app",
            ),
            Staff(
                id=ids.STAFF_OPS_B,
                org_id=org,
                site_id=ids.SITE_B,
                name="运营主管乙",
                role="ops_manager",
            ),
            Staff(
                id=ids.STAFF_CONSULTANT_B,
                org_id=org,
                site_id=ids.SITE_B,
                name="招商顾问丙",
                role="invest_consultant",
            ),
        ]
    )
    session.flush()  # PostgreSQL enforces FKs: parents must exist before children

    session.add_all(
        [
            Unit(
                id=ids.UNIT_A1,
                org_id=org,
                site_id=ids.SITE_A,
                code="A-1F-01",
                name="一层前台区",
                floor="1F",
                status="active",
            ),
            Unit(
                id=ids.UNIT_A2,
                org_id=org,
                site_id=ids.SITE_A,
                code="A-2F-01",
                name="二层会议区",
                floor="2F",
                status="active",
            ),
            Unit(
                id=ids.UNIT_B1,
                org_id=org,
                site_id=ids.SITE_B,
                code="B-1F-01",
                name="一层共享区",
                floor="1F",
                status="active",
            ),
        ]
    )
    session.flush()  # PostgreSQL enforces FKs: parents must exist before children

    session.add_all(
        [
            Workstation(
                id=ids.WORKSTATION_A1,
                org_id=org,
                site_id=ids.SITE_A,
                unit_id=ids.UNIT_A1,
                code="A-W01",
                status="occupied",
                capacity=1,
            ),
            Workstation(
                id=ids.WORKSTATION_A2,
                org_id=org,
                site_id=ids.SITE_A,
                unit_id=ids.UNIT_A2,
                code="A-W02",
                status="occupied",
                capacity=2,
            ),
            Workstation(
                id=ids.WORKSTATION_A3,
                org_id=org,
                site_id=ids.SITE_A,
                unit_id=ids.UNIT_A1,
                code="A-W03",
                status="reserved",
                capacity=1,
            ),
            Workstation(
                id=ids.WORKSTATION_A4,
                org_id=org,
                site_id=ids.SITE_A,
                unit_id=ids.UNIT_A2,
                code="A-W04",
                status="maintenance",
                capacity=1,
            ),
            Workstation(
                id=ids.WORKSTATION_A5,
                org_id=org,
                site_id=ids.SITE_A,
                unit_id=ids.UNIT_A2,
                code="A-W05",
                status="available",
                capacity=1,
            ),
            Workstation(
                id=ids.WORKSTATION_B1,
                org_id=org,
                site_id=ids.SITE_B,
                unit_id=ids.UNIT_B1,
                code="B-W01",
                status="occupied",
                capacity=1,
            ),
        ]
    )
    session.flush()  # PostgreSQL enforces FKs: parents must exist before children

    session.add_all(
        [
            Company(
                id=ids.COMPANY_A1,
                org_id=org,
                site_id=ids.SITE_A,
                name="云杉科技（演示）",
                owner_consultant_id=ids.STAFF_CONSULTANT_1_A,
                member_manager_id=ids.STAFF_MEMBER_MANAGER_1_A,
            ),
            Company(
                id=ids.COMPANY_A2,
                org_id=org,
                site_id=ids.SITE_A,
                name="澜图设计（演示）",
                owner_consultant_id=ids.STAFF_CONSULTANT_2_A,
                member_manager_id=ids.STAFF_MEMBER_MANAGER_2_A,
            ),
            Company(
                id=ids.COMPANY_A3,
                org_id=org,
                site_id=ids.SITE_A,
                name="未归属企业（演示）",
                owner_consultant_id=None,
                member_manager_id=None,
            ),
            Company(
                id=ids.COMPANY_B1,
                org_id=org,
                site_id=ids.SITE_B,
                name="青禾商贸（演示）",
                owner_consultant_id=ids.STAFF_CONSULTANT_B,
                member_manager_id=None,
            ),
        ]
    )
    session.flush()  # PostgreSQL enforces FKs: parents must exist before children

    session.add_all(
        [
            Lease(
                id=ids.LEASE_A1,
                org_id=org,
                site_id=ids.SITE_A,
                company_id=ids.COMPANY_A1,
                workstation_id=ids.WORKSTATION_A1,
                status="active",
                start_date=date(2026, 1, 1),
                end_date=date(2026, 12, 31),
                monthly_rent_cents=120000,
                created_by=ids.STAFF_INVEST_A,
            ),
            Lease(
                id=ids.LEASE_A2,
                org_id=org,
                site_id=ids.SITE_A,
                company_id=ids.COMPANY_A2,
                workstation_id=ids.WORKSTATION_A2,
                status="active",
                start_date=date(2026, 2, 1),
                end_date=date(2026, 12, 31),
                monthly_rent_cents=180000,
                created_by=ids.STAFF_INVEST_A,
            ),
            Lease(
                id=ids.LEASE_A3,
                org_id=org,
                site_id=ids.SITE_A,
                company_id=ids.COMPANY_A3,
                workstation_id=ids.WORKSTATION_A3,
                status="draft",
                start_date=date(2026, 3, 1),
                end_date=date(2026, 12, 31),
                monthly_rent_cents=90000,
                created_by=ids.STAFF_OPS_A,
            ),
            Lease(
                id=ids.LEASE_B1,
                org_id=org,
                site_id=ids.SITE_B,
                company_id=ids.COMPANY_B1,
                workstation_id=ids.WORKSTATION_B1,
                status="active",
                start_date=date(2026, 1, 1),
                end_date=date(2026, 12, 31),
                monthly_rent_cents=150000,
                created_by=ids.STAFF_OPS_B,
            ),
        ]
    )
    session.flush()  # PostgreSQL enforces FKs: parents must exist before children

    session.add_all(
        [
            LeaseHistory(
                id=stable_history_id("a2-created"),
                org_id=org,
                site_id=ids.SITE_A,
                lease_id=ids.LEASE_A2,
                action="created",
                actor_staff_id=ids.STAFF_INVEST_A,
                note="演示数据：初始签约",
                created_by=ids.STAFF_INVEST_A,
                created_at=datetime(2026, 2, 1, 9, 0, tzinfo=UTC),
            ),
            LeaseHistory(
                id=stable_history_id("a2-renewed"),
                org_id=org,
                site_id=ids.SITE_A,
                lease_id=ids.LEASE_A2,
                action="renewed",
                actor_staff_id=ids.STAFF_INVEST_A,
                note="演示数据：续租一年",
                created_by=ids.STAFF_INVEST_A,
                created_at=datetime(2026, 6, 30, 9, 0, tzinfo=UTC),
            ),
            LeaseHistory(
                id=stable_history_id("b1-created"),
                org_id=org,
                site_id=ids.SITE_B,
                lease_id=ids.LEASE_B1,
                action="created",
                actor_staff_id=ids.STAFF_OPS_B,
                note="演示数据：初始签约",
                created_by=ids.STAFF_OPS_B,
                created_at=datetime(2026, 1, 1, 9, 0, tzinfo=UTC),
            ),
        ]
    )
    session.flush()  # PostgreSQL enforces FKs: parents must exist before children


def stable_history_id(name: str) -> str:
    from spacelease.ids import stable_id

    return stable_id("lease-history", name)
