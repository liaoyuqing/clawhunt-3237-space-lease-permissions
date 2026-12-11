"""Structural checks on matrix.yaml and the rendered document."""

from pathlib import Path

import yaml

from scripts.render_matrix import DOC_PATH, ENDPOINT_ORDER, render_matrix

MATRIX_PATH = Path(__file__).resolve().parents[1] / "permissions" / "matrix.yaml"
MATRIX = yaml.safe_load(MATRIX_PATH.read_text(encoding="utf-8"))

EXPECTED_ROLES = {
    "ops_manager",
    "invest_manager",
    "invest_consultant",
    "member_manager",
    "receptionist",
    "member_app",
}
ALLOWED_EXPECT = {"200", "403", "404", "empty"}
EXPECTED_CELLS = len(EXPECTED_ROLES) * len(ENDPOINT_ORDER)


def test_roles_are_exactly_six() -> None:
    assert set(MATRIX["roles"]) == EXPECTED_ROLES
    assert len(MATRIX["roles"]) == 6


def test_endpoints_are_exactly_thirteen() -> None:
    assert set(MATRIX["endpoints"]) == set(ENDPOINT_ORDER)
    assert len(ENDPOINT_ORDER) == 13


def test_every_role_covers_every_endpoint() -> None:
    for role, config in MATRIX["roles"].items():
        assert set(config["endpoints"]) == set(ENDPOINT_ORDER), role


def test_every_cell_has_a_known_expect() -> None:
    for role, config in MATRIX["roles"].items():
        for endpoint, cell in config["endpoints"].items():
            assert str(cell["expect"]) in ALLOWED_EXPECT, (role, endpoint)


def test_matrix_has_78_cells() -> None:
    total = sum(len(config["endpoints"]) for config in MATRIX["roles"].values())
    assert total == EXPECTED_CELLS == 78


def test_documentation_matches_matrix() -> None:
    assert DOC_PATH.exists(), "docs/permission-matrix.md 必须存在"
    assert DOC_PATH.read_text(encoding="utf-8") == render_matrix(MATRIX)
