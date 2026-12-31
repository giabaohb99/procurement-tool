"""duoc-CR-814 đợt B — khóa quyền `bom` khai đủ sổ, mỗi đường thiếu quyền là 403, ma trận hành động, mô tả API, tên database của script (S)."""
import re
from pathlib import Path

import pytest

from app.core.entity_models import model_of
from app.core.permissions import ENTITIES, ENTITY_LABELS
from app.core.scoping import SCOPE_FIELDS
from app.modules.bom.model import Bom
from san_pham_p4_api_cr814 import bom_client, build_sample, client_as, data, fk_db, line, make_bom  # noqa: F401

BACKEND = Path(__file__).resolve().parents[2] / "backend"
if not (BACKEND / "app").exists():
    BACKEND = Path(__file__).resolve().parents[2]                    # trong container api: /app


# ── Khai đủ sổ (them-entity-moi) ────────────────────────────────────────────────
def test_bom_entity_is_declared_in_every_register():
    from app.seed import STD_ROLES, _SYS_ENTITIES
    assert "bom" in ENTITIES and ENTITY_LABELS["bom"] and len(ENTITIES) == 110 == len(SCOPE_FIELDS)  # 110 từ duoc-CR-939 (`allowed_processor`)
    assert SCOPE_FIELDS["bom"] == {"owner": "created_by"}             # lọc theo người lập từ duoc-CR-933
    assert model_of("bom") is Bom
    assert "bom" in _SYS_ENTITIES and "bom" not in STD_ROLES["pur_manager"]["perms"]
    #  duoc-CR-816: bốn vai mẫu `mfg_*` được giữ khóa; ngoài ra chỉ `admin`. So BẰNG tập, `pur_manager` vẫn không.
    assert {key for key, role in STD_ROLES.items() if "bom" in role["perms"]} == {"mfg_manager", "mfg_bom_editor", "mfg_legal", "mfg_bom_viewer",
                                                                           "product_finished_bom_viewer", "product_formula_viewer"}  # duoc-CR-944


def test_admin_role_gets_every_bom_action_from_ensure_admin_role(db):
    from app.modules.role.model import Permission, Role
    from app.seed import ensure_admin_role
    ensure_admin_role(db)
    admin = db.query(Role).filter(Role.code == "admin").one()
    perm = db.query(Permission).filter(Permission.role_id == admin.id, Permission.entity == "bom").one()
    assert all(getattr(perm, f"can_{a}") for a in ("read", "create", "write", "delete", "approve"))


def test_frontend_permission_lists_know_bom():
    root = Path(__file__).resolve().parents[2] / "frontend-v2" / "src"
    if not root.exists():
        pytest.skip("không có frontend-v2 trong môi trường này")
    assert "'bom'" in (root / "core/authorization/permission-types.ts").read_text(encoding="utf-8")
    assert "'bom'" in (root / "modules/system/config/permission-groups.ts").read_text(encoding="utf-8")


# ── Mỗi đường thiếu quyền là 403 ────────────────────────────────────────────────
ROUTES = [("get", "/api/boms", None), ("get", "/api/boms/where-used?component_id=1", None), ("get", "/api/boms/1", None),
          ("post", "/api/boms", {"product_id": 1}), ("patch", "/api/boms/1", {"note": "x"}), ("delete", "/api/boms/1", None),
          ("put", "/api/boms/1/lines", {"items": []}), ("post", "/api/boms/1/revise", None), ("post", "/api/boms/1/activate", None),
          ("post", "/api/boms/1/set-default", None), ("post", "/api/boms/1/retire", {"note": "x"}),
          ("post", "/api/boms/1/explode", {"qty": 1}),
          ("post", "/api/boms/1/materials", {"qty": 1}), ("get", "/api/boms/1/waste-items", None), ("post", "/api/boms/1/waste-items", {"name": "Điện"}),
          ("put", "/api/boms/1/waste-items/1", {"qty": 1}), ("delete", "/api/boms/1/waste-items/1", None), ("post", "/api/boms/1/waste-items/copy", {"source_bom_id": 2}),
          ("post", "/api/boms/1/waste-items/from-set", {"set_id": 1}), ("post", "/api/boms/1/waste-items/remove", {"item_ids": [1]}),
          ]


@pytest.mark.parametrize("method,url,body", ROUTES)
def test_user_with_only_product_read_gets_403_on_every_bom_route(fk_db, world, client_as, method, url, body):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "write", "create", "delete"))
    c = client_as(world.actor("a1"))
    res = getattr(c, method)(url, **({"json": body} if body is not None else {}))
    assert res.status_code == 403, (url, res.status_code)


def test_action_matrix_is_per_verb(fk_db, world, client_as):  # noqa: F811
    s = build_sample(fk_db)
    spare = make_bom(fk_db, s.p.cht, [line(s.p.nlt1, "1", s.u.kg, 9)], base_unit=s.u.cai, activate=False)
    reader = bom_client(world, client_as, actions=("read",), key="a1")
    assert reader.get(f"/api/boms/{s.hh.id}").status_code == 200 and reader.post(f"/api/boms/{s.hh.id}/explode", json={"qty": 1}).status_code == 200
    for method, url, body in (("post", "/api/boms", {"product_id": s.p.cht.id}), ("patch", f"/api/boms/{spare.id}", {"note": "x"}),
                              ("delete", f"/api/boms/{spare.id}", None), ("put", f"/api/boms/{spare.id}/lines", {"items": []}),
                              ("post", f"/api/boms/{s.hh.id}/revise", None), ("post", f"/api/boms/{spare.id}/activate", None),
                              ("post", f"/api/boms/{s.hh.id}/set-default", None), ("post", f"/api/boms/{s.hh.id}/retire", {"note": "x"})):
        assert getattr(reader, method)(url, **({"json": body} if body is not None else {})).status_code == 403, url
    writer = bom_client(world, client_as, actions=("read", "create", "write", "delete"), key="a2")     # không có `approve`
    assert writer.put(f"/api/boms/{spare.id}/lines", json={"items": []}).status_code == 200
    assert writer.post(f"/api/boms/{spare.id}/activate").status_code == 403                               # lên hiệu lực là việc của `approve`
    assert writer.post(f"/api/boms/{s.hh.id}/set-default").status_code == 403
    assert writer.post(f"/api/boms/{s.hh.id}/revise").status_code == 201                                  # lập bản thay là `create`
    assert writer.delete(f"/api/boms/{spare.id}").status_code == 200


# ── Mô tả API ───────────────────────────────────────────────────────────────────
def test_every_bom_route_has_vietnamese_docstring_tag_and_stays_in_its_module(fk_db):  # noqa: F811
    from app.core.route_iter import api_routes
    from app.main import app
    routes = [r for r in api_routes(app) if r.path.startswith("/api/boms") or r.path.endswith("/card")]
    assert len(routes) == 26, [r.path for r in routes]      # nhân bản (duoc-CR-930) + tám đường hao hụt và tính vật tư (duoc-CR-920, 924) + 13 của P4 + in, xuất một bản (duoc-CR-816) + xuất danh sách (duoc-CR-824 BE-5)
    for r in routes:
        doc = (r.endpoint.__doc__ or "").strip()
        assert "bom" in r.tags and len(doc.splitlines()[0]) > 15 and re.search(r"Quyền `(bom|bom_material|bom_formula|bom_where_used|product)\.\w+`", doc), r.path
    paths = [r.path for r in routes if r.methods and "GET" in r.methods and r.path.startswith("/api/boms")]
    assert paths.index("/api/boms/where-used") < paths.index("/api/boms/{bom_id}")                          # khai trước /{id}
    assert paths.index("/api/boms/export") < paths.index("/api/boms/{bom_id}")


# ── Tên database của script kiểm MySQL ──────────────────────────────────────────
def test_script_refuses_real_databases_before_opening_any_connection():
    from scripts.kiem_san_pham_p4_mysql import write_target_error
    for name in ("sp_thu", "procurement", "prod_snap", "", "p4_x", "sp_p3_a", "SP_P4_a"):
        assert write_target_error(name), name
    assert write_target_error("sp_p4_a") is None and write_target_error("rv_p4") is None
