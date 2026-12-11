# 自检记录

- 日期：2026-12-11（Asia/Shanghai）
- 环境：Windows（`platform.platform()` 见 `evidence/env.log`）、Python 3.11.16（项目 `.venv`）、uv 0.12.5
- 依赖版本（实测，详见 `evidence/pip-freeze.log`）：FastAPI 0.167.0、SQLAlchemy 2.1.10、Starlette 1.10.0、pytest 8.4.2、PyYAML 6.0.4、httpx 0.29.0、uvicorn 0.56.0、ruff 0.17.7
- 全部日志为 UTF-8（无 BOM），由 `evidence/` 下文件保存

## 一、命令与结果

| # | 命令 | 结果 | 退出码 | 日志 |
| --- | --- | --- | --- | --- |
| 1 | `pytest tests/permissions -v -o addopts=` | 78 passed, 1 warning in 6.44s | 0 | `evidence/pytest-permissions.log` |
| 2 | `pytest -v -o addopts=` | 141 passed, 1 warning in 11.83s | 0 | `evidence/pytest-full.log` |
| 3 | `pytest tests/permissions --collect-only -o addopts=` | 78 tests collected in 0.10s | 0 | `evidence/pytest-collect-permissions.log` |
| 4 | `pytest --collect-only -o addopts=` | 141 tests collected in 0.13s | 0 | `evidence/pytest-collect.log` |
| 5 | `python -m scripts.render_matrix --check` | matrix doc is up to date | 0 | `evidence/render-matrix-check.log` |
| 6 | `ruff check .` | All checks passed! | 0 | `evidence/ruff.log` |
| 7 | `python -m scripts.smoke_check` | failures 0 / total 9 | 0 | `evidence/smoke-check.log` |
| 8 | `python -m compileall -q spacelease scripts tests` | COMPILEALL-OK | 0 | `evidence/compileall.log` |

pytest 的 1 条 warning 为 Starlette 对 `httpx` TestClient 的弃用提示，不影响用例结果；CI 中同样会显示但不失败。

## 二、验收标准对应

| 验收标准 | 覆盖方式 | 证据 |
| --- | --- | --- |
| 1. 权限矩阵覆盖 6 个角色与全部关键接口 | `tests/permissions/matrix.yaml` 定义 6 角色 × 13 接口 = 78 格；`test_space_permissions.py` 按矩阵逐格参数化；`tests/scope/test_matrix_complete.py` 校验角色数、接口数、总格数与期望值合法性；`docs/permission-matrix.md` 由矩阵渲染并由 CI 比对 | 78 passed；141 passed；render check 通过 |
| 2. 跨会所访问返回 404 或空结果 | `tests/scope/test_cross_site.py` 覆盖跨所租约/工位/单元的详情、更新、删除、创建（含用外所单元新建工位 404），列表只返回本所，`X-Site-Id` 不符 403 `SITE_MISMATCH`；`smoke_check.py` 中 B 会所账号读取 A 会所租约返回 404 | 141 passed；smoke 9/9 |
| 3. 全部测试在 CI 中通过 | `.github/workflows/ci.yml` 在 Python 3.11 上依次跑矩阵一致性检查、`pytest -q`、`ruff check .`；本地已用同一组命令全部通过 | 本地日志见上；CI run 48789059305 结论 success（Actions 页面） |

## 三、口径说明

- `empty` 表示“允许但结果为空”：例如运营主管读取 L1 的历史（L1 无历史记录），断言 200 且 `items == []`。
- 角色级拒绝与范围外不可见是两类不同结果：前者 403（`FORBIDDEN` / `BACKEND_ONLY`），后者 404（`NOT_FOUND`），测试分别断言 `detail.code`，避免只看状态码。
- 跨会所用例同时校验响应体与同会所内“不存在”一致，防止通过错误文案枚举对象。
- 演示数据全部虚构：会所、企业、员工、会员、租约均为测试用假数据，不含真实客户信息或密钥。
