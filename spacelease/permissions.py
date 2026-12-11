"""Role capabilities used by the space and lease API."""

from spacelease.auth import Principal
from spacelease.errors import forbidden

SPACE_READ = "space:read"
SPACE_WRITE = "space:write"
LEASE_READ = "lease:read"
LEASE_WRITE = "lease:write"

ROLE_LABELS = {
    "ops_manager": "运营主管",
    "invest_manager": "招商负责人",
    "invest_consultant": "招商顾问",
    "member_manager": "会员经理",
    "receptionist": "前台",
    "member_app": "会员端",
}

ROLE_CAPABILITIES: dict[str, frozenset[str]] = {
    "ops_manager": frozenset({SPACE_READ, SPACE_WRITE, LEASE_READ, LEASE_WRITE}),
    "invest_manager": frozenset({SPACE_READ, SPACE_WRITE, LEASE_READ, LEASE_WRITE}),
    "invest_consultant": frozenset({SPACE_READ, LEASE_READ}),
    "member_manager": frozenset({LEASE_READ}),
    "receptionist": frozenset({SPACE_READ}),
    "member_app": frozenset(),
}


def has_capability(principal: Principal, capability: str) -> bool:
    return capability in ROLE_CAPABILITIES.get(principal.role, frozenset())


def require_capability(principal: Principal, capability: str) -> None:
    if not has_capability(principal, capability):
        raise forbidden()
