"""IAM stub: demo tokens mapped to backend principals and data scopes.

In production this module is replaced by the platform IAM (S2-IAM) which
issues signed tokens and resolves role, site and org claims. Here every
token is fictional and the mapping is static so tests never need network.
"""

from dataclasses import dataclass

from spacelease import demo_ids as ids

ROLES = (
    "ops_manager",
    "invest_manager",
    "invest_consultant",
    "member_manager",
    "receptionist",
    "member_app",
)


@dataclass(frozen=True)
class Principal:
    """Authenticated caller resolved from a demo token."""

    staff_id: str
    site_id: str
    role: str
    display_name: str
    is_backend: bool = True


DEMO_PRINCIPALS: dict[str, Principal] = {
    "demo-token-ops-a": Principal(ids.STAFF_OPS_A, ids.SITE_A, "ops_manager", "运营主管甲"),
    "demo-token-invest-a": Principal(
        ids.STAFF_INVEST_A, ids.SITE_A, "invest_manager", "招商负责人甲"
    ),
    "demo-token-consultant-1-a": Principal(
        ids.STAFF_CONSULTANT_1_A, ids.SITE_A, "invest_consultant", "招商顾问甲"
    ),
    "demo-token-consultant-2-a": Principal(
        ids.STAFF_CONSULTANT_2_A, ids.SITE_A, "invest_consultant", "招商顾问乙"
    ),
    "demo-token-member-manager-1-a": Principal(
        ids.STAFF_MEMBER_MANAGER_1_A, ids.SITE_A, "member_manager", "会员经理甲"
    ),
    "demo-token-member-manager-2-a": Principal(
        ids.STAFF_MEMBER_MANAGER_2_A, ids.SITE_A, "member_manager", "会员经理乙"
    ),
    "demo-token-reception-a": Principal(
        ids.STAFF_RECEPTION_A, ids.SITE_A, "receptionist", "前台甲"
    ),
    "demo-token-member-app-a": Principal(
        ids.MEMBER_APP_A, ids.SITE_A, "member_app", "演示会员甲", is_backend=False
    ),
    "demo-token-ops-b": Principal(ids.STAFF_OPS_B, ids.SITE_B, "ops_manager", "运营主管乙"),
    "demo-token-consultant-b": Principal(
        ids.STAFF_CONSULTANT_B, ids.SITE_B, "invest_consultant", "招商顾问丙"
    ),
}
