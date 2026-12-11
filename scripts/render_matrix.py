"""Render docs/permission-matrix.md from tests/permissions/matrix.yaml.

The matrix YAML is the single source of truth: the permission tests are
generated from it cell by cell, and this script renders the Markdown table.
CI runs --check so the document cannot drift away from the tests.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
MATRIX_PATH = ROOT / "tests" / "permissions" / "matrix.yaml"
DOC_PATH = ROOT / "docs" / "permission-matrix.md"

EXPECT_LABELS = {
    "200": "允许",
    "empty": "允许（空）",
    "403": "拒绝",
    "404": "不可见",
}

EXPECT_ORDER = ["200", "empty", "403", "404"]

ENDPOINT_ORDER = [
    "GET /api/space/workstations",
    "GET /api/space/workstations/{id}",
    "PATCH /api/space/workstations/{id}",
    "POST /api/space/workstations",
    "GET /api/space/leases",
    "GET /api/space/leases/{id}",
    "POST /api/space/leases",
    "PATCH /api/space/leases/{id}",
    "DELETE /api/space/leases/{id}",
    "GET /api/space/occupancy",
    "GET /api/space/units",
    "PATCH /api/space/units/{id}",
    "GET /api/space/leases/{id}/history",
]


def load_matrix(path: Path = MATRIX_PATH) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _table(headers: list[str], rows: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return lines


def render_matrix(data: dict) -> str:
    roles = data["roles"]
    endpoints = data["endpoints"]
    meta = data["meta"]
    role_keys = list(roles)
    cell_total = len(role_keys) * len(ENDPOINT_ORDER)

    lines: list[str] = [
        "# " + meta["title"] + "（虚构演示数据）",
        "",
        "> 组织：" + meta["organization"],
        "> 会所：" + meta["site"],
        "> 矩阵源文件：`tests/permissions/matrix.yaml`；本文档由 `scripts/render_matrix.py` 生成，",
        "> `--check` 模式在 CI 中比对，矩阵与文档不会各写一份。",
        "",
        "## 一、图例",
        "",
    ]
    legend = [
        [EXPECT_LABELS[value], "`" + value + "`", desc]
        for value, desc in [
            ("200", "允许，返回本角色可见的数据"),
            ("empty", "允许，但 items 为空数组"),
            ("403", "角色无该操作权限，统一 FORBIDDEN 或 BACKEND_ONLY"),
            ("404", "数据不在本角色范围（含跨会所），统一 NOT_FOUND"),
        ]
    ]
    lines += _table(["显示", "期望值", "含义"], legend)
    lines += ["", "期望值全集：" + " / ".join(EXPECT_ORDER) + "。", ""]

    lines += [
        "## 二、角色 × 接口矩阵",
        "",
        "单元格为 `matrix.yaml` 中该角色访问该接口的期望结果；每格对应一条测试用例。",
        "",
    ]
    matrix_rows: list[list[str]] = []
    for key in role_keys:
        role = roles[key]
        row = [role["label"] + "（`" + key + "`）"]
        for endpoint in ENDPOINT_ORDER:
            expect = str(role["endpoints"][endpoint]["expect"])
            row.append(EXPECT_LABELS[expect])
        matrix_rows.append(row)
    lines += _table(["角色"] + [endpoints[e]["label"] for e in ENDPOINT_ORDER], matrix_rows)
    lines += ["", "列接口的完整方法与路径见第四节。", ""]

    lines += [
        "## 三、角色与数据范围",
        "",
    ]
    scope_rows: list[list[str]] = []
    for key in role_keys:
        role = roles[key]
        scope_rows.append(
            [
                role["label"] + "（`" + key + "`）",
                role["space_scope"],
                role["lease_scope"],
                role["write_scope"],
                role["cross_site"],
            ]
        )
    lines += _table(["角色", "房态读取范围", "租约读取范围", "写范围", "跨会所访问"], scope_rows)
    lines += [""]

    lines += [
        "## 四、接口与范围规则",
        "",
    ]
    endpoint_rows: list[list[str]] = []
    for index, endpoint in enumerate(ENDPOINT_ORDER, start=1):
        info = endpoints[endpoint]
        endpoint_rows.append([str(index), "`" + endpoint + "`", info["summary"], info["scope"]])
    lines += _table(["#", "接口", "说明", "数据范围"], endpoint_rows)
    lines += [""]

    lines += [
        "## 五、关键边界",
        "",
        "- 跨会所详情：统一 404 `NOT_FOUND`，响应体不含对象字段；",
        "  同一会所内不属于本角色的数据（如他人客户租约）同样 404，",
        "  调用方无法区分「不存在」与「不可见」。",
        "- 角色级拒绝：统一 403 `FORBIDDEN`（前台访问租约、会员经理访问房态、写接口降权等）。",
        "- 会员端：所有 `/api/space/*` 接口统一 403 `BACKEND_ONLY`，"
        "先于任何 id 查询，不泄露对象是否存在。",
        "- 会所请求头：`X-Site-Id` 与会话所属会所不一致时 403 `SITE_MISMATCH`，"
        "不允许通过请求头切换会所。",
        "- 软删除：`DELETE /leases/{id}` 只写 `deleted_at`，之后详情 404、列表不再出现。",
        "- 未认证：缺少或未知演示令牌返回 401 `UNAUTHENTICATED`。",
        "",
    ]

    lines += [
        "## 六、矩阵与测试的绑定",
        "",
        "- 角色数："
        + str(len(role_keys))
        + "；接口数："
        + str(len(ENDPOINT_ORDER))
        + "；单元格数："
        + str(cell_total)
        + "。",
        "- `tests/permissions/test_space_permissions.py` 按本矩阵逐格参数化，每格一条用例；",
        "  矩阵缺格、多格或期望值非法由 `tests/scope/test_matrix_complete.py` 直接判失败。",
        "- 本地复跑：`pytest -q tests/permissions` 应为 78 passed，",
        "  `python scripts/render_matrix.py --check` 应通过。",
        "",
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render the permission matrix document")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)

    data = load_matrix()
    text = render_matrix(data)
    if args.check:
        current = DOC_PATH.read_text(encoding="utf-8") if DOC_PATH.exists() else ""
        if current == text:
            print("matrix doc is up to date:", DOC_PATH.relative_to(ROOT))
            return 0
        print("matrix doc is stale, run: python scripts/render_matrix.py")
        return 1

    target = args.out or DOC_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", target.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
