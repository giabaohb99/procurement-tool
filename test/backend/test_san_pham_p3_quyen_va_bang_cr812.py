"""duoc-CR-812 P3 đợt A: khóa quyền `legal_name`, cấu trúc năm bảng, bộ mã, bước dọn mồ côi của migration, độ dài ô chữ — (S) SQLite.

Ca (M) trên MySQL (khóa ngoài thêm bằng ALTER, CHECK 3819, lên / lùi / lên, dừng giữa chừng) chạy tay trên bản sao `prod_snap`
và ghi ở báo cáo đợt A.
"""
import importlib.util
from pathlib import Path

import pytest
import sqlalchemy as sa
from sqlalchemy import inspect

from app.core import legal_codes as lc
from app.core.permissions import ENTITIES
from app.core.scoping import PUBLIC, SCOPE_FIELDS
from app.modules.legal_name.model import (LegalDocument, LegalName, LegalRecord, LegalRecordParty, LegalRecordScope)
from san_pham_p1_factory_cr809 import MIGRATIONS
from san_pham_p3_factory_cr812 import add_name, add_product, add_record, client_as, fk_db, no_sync  # noqa: F401
from app.core.entity_models import model_of

LEGAL_TABLES = ("tab_legal_name", "tab_legal_record", "tab_legal_record_party", "tab_legal_document", "tab_legal_record_scope")


def _migration():
    path = next(Path(MIGRATIONS).glob("phaply812_*.py"))
    spec = importlib.util.spec_from_file_location("phaply812_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ── Bộ mã ───────────────────────────────────────────────────────────────────────
def test_nine_code_sets_have_exact_design_values():
    expect = {
        "legal_category": {1, 2, 3, 4, 5, 9}, "legal_biz_status": {1, 2, 3, 4, 5}, "legal_ownership": set(range(8)),
        "legal_supply_mode": {0, 1, 2}, "legal_doc_type": set(range(1, 8)), "legal_relation": set(range(5)),
        "legal_party_role": {1, 2, 3, 9}, "legal_expiry_state": set(range(6)), "product_legal_display": set(range(9)),
    }
    from app.core.status_catalog import all_sets
    sets = all_sets()
    for name, values in expect.items():
        code_set = sets[name]
        assert {int(v) for v in code_set.values} == values, name
    assert lc.LegalDocType.CONFORMITY_NOTICE == 5 and lc.NO_EXPIRY_DOC_TYPES == {3, 4}
    assert lc.LEGAL_DOC_TYPE_SET.label_of("5") == "Thông báo tiếp nhận hợp quy"
    assert lc.PRODUCT_LEGAL_DISPLAY_SET.label_of("8") == "Chưa có hồ sơ áp dụng"


def test_statuses_ts_matches_generator():
    """So TOÀN VĂN `statuses.ts` với bộ sinh (rà mã N5). Trong container api không có `frontend-v2/` thì bỏ qua (chạy ở máy hoặc CI)."""
    from scripts.gen_status_ts import out_path, render
    ts = out_path()
    if ts is None or not ts.exists():
        pytest.skip("không có frontend-v2 trong môi trường này")
    assert ts.read_text(encoding="utf-8") == render(), "statuses.ts lệch bộ sinh: chạy python -m scripts.gen_status_ts"


# ── Khóa quyền ──────────────────────────────────────────────────────────────────
def test_legal_name_entity_is_declared_everywhere():
    from app.core.permissions import ENTITY_LABELS
    from app.seed import STD_ROLES, _SYS_ENTITIES
    assert "legal_name" in ENTITIES and ENTITY_LABELS["legal_name"]
    assert SCOPE_FIELDS["legal_name"] is PUBLIC
    assert model_of("legal_name") is None                       # PUBLIC: KHÔNG khai entity_models.py (B3)
    assert "legal_name" in _SYS_ENTITIES
    assert "legal_name" not in STD_ROLES["pur_manager"]["perms"]
    #  duoc-CR-816: bốn vai mẫu `mfg_*` được giữ khóa; ngoài ra chỉ `admin`. So BẰNG tập, `pur_manager` vẫn không.
    assert {key for key, role in STD_ROLES.items() if "legal_name" in role["perms"]} == {
        "mfg_manager", "mfg_bom_editor", "mfg_legal", "mfg_bom_viewer", "product_info_viewer",
        "product_finished_info_viewer"}  # duoc-CR-938


def test_legal_actions_are_in_action_catalog():
    from app.core.action_catalog import ACTION_CATALOG
    codes = {a.code for a in ACTION_CATALOG} if not isinstance(ACTION_CATALOG, dict) else set(ACTION_CATALOG)
    assert {"legal_change", "product_legal_name"} <= codes


ROUTES = [("get", "/api/legal-names", None), ("get", "/api/legal-names/1", None),
          ("post", "/api/legal-names", {"name": "Tên thử L9001"}), ("patch", "/api/legal-names/1", {"note": "x"}),
          ("delete", "/api/legal-names/1", None), ("post", "/api/legal-names/1/records", {}),
          ("patch", "/api/legal-records/1", {"note": "x"}), ("delete", "/api/legal-records/1", None),
          ("put", "/api/legal-records/1/parties", {"items": []}), ("put", "/api/legal-records/1/scopes", {"items": []}),
          ("post", "/api/legal-records/1/documents", {"doc_type": 2}), ("patch", "/api/legal-documents/1", {"note": "x"}),
          ("delete", "/api/legal-documents/1", None),
          ("put", "/api/products/legal-name", {"product_ids": [1], "legal_name_id": None})]


@pytest.mark.parametrize("method,url,body", ROUTES)
def test_every_route_denies_user_with_only_product_read(fk_db, world, client_as, method, url, body):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "write", "create", "delete"))
    c = client_as(world.actor("a1"))
    res = getattr(c, method)(url, **({"json": body} if body is not None else {}))
    assert res.status_code == 403, (url, res.status_code)


def test_action_matrix_is_per_verb(fk_db, world, client_as):  # noqa: F811
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    world.grant("a1", "legal_name", "all", actions=("read",))
    c = client_as(world.actor("a1"))
    assert c.get("/api/legal-names").status_code == 200
    assert c.post("/api/legal-names", json={"name": "Tên thử L9002"}).status_code == 403
    assert c.patch(f"/api/legal-names/{n.id}", json={"note": "x"}).status_code == 403
    assert c.put(f"/api/legal-records/{r.id}/parties", json={"items": []}).status_code == 403
    assert c.delete(f"/api/legal-names/{n.id}").status_code == 403


# ── Cấu trúc bảng ───────────────────────────────────────────────────────────────
def test_models_declare_cascade_and_restrict_as_designed(fk_db):  # noqa: F811
    insp = inspect(fk_db.get_bind())
    fks = {t: {(f["constrained_columns"][0], f["referred_table"]): f["options"].get("ondelete")
               for f in insp.get_foreign_keys(t)} for t in LEGAL_TABLES + ("tab_product",)}
    assert fks["tab_legal_record"][("legal_name_id", "tab_legal_name")] == "CASCADE"
    assert fks["tab_legal_record"][("invoice_in_company_id", "tab_company")] == "RESTRICT"
    for table in ("tab_legal_record_party", "tab_legal_document", "tab_legal_record_scope"):
        assert fks[table][("legal_record_id", "tab_legal_record")] == "CASCADE", table
    for col, ref in (("brand_id", "tab_product_brand"), ("company_id", "tab_company"),
                     ("supplier_id", "tab_supplier"), ("product_id", "tab_product")):
        assert fks["tab_legal_record_scope"][(col, ref)] == "RESTRICT", col
    assert fks["tab_product"][("legal_name_id", "tab_legal_name")] == "RESTRICT"


def test_models_declare_designed_indexes_and_check(fk_db):  # noqa: F811
    insp = inspect(fk_db.get_bind())
    idx = {t: {tuple(i["column_names"]): bool(i["unique"]) for i in insp.get_indexes(t)}
           | {tuple(u["column_names"]): True for u in insp.get_unique_constraints(t)} for t in LEGAL_TABLES}
    assert idx["tab_legal_name"][("code",)] and idx["tab_legal_name"][("name",)] is False and ("category",) in idx["tab_legal_name"]
    assert idx["tab_legal_record"][("legal_name_id",)] is True                     # mỗi pháp lý một hồ sơ (duoc-CR-919)
    assert idx["tab_legal_record"][("source_ref",)] is True
    assert ("legal_record_id", "party_role") in idx["tab_legal_record_party"]
    assert ("valid_to",) in idx["tab_legal_document"] and ("legal_record_id", "doc_type") in idx["tab_legal_document"]
    for col in ("legal_record_id", "brand_id", "company_id", "supplier_id", "product_id"):
        assert (col,) in idx["tab_legal_record_scope"], col
    assert any(c["name"] == "ck_legal_scope_one" for c in insp.get_check_constraints("tab_legal_record_scope"))


def test_multiple_null_source_ref_is_allowed(fk_db):  # noqa: F811
    n = add_name(fk_db)
    add_record(fk_db, n.id, 1)
    add_record(fk_db, n.id, 2)                       # hai hồ sơ nhập tay cùng source_ref NULL
    assert fk_db.query(LegalRecord).count() == 2


def test_migration_index_names_match_models(fk_db):  # noqa: F811
    mig = _migration()
    insp = inspect(fk_db.get_bind())
    for table, wanted in mig._INDEXES.items():
        have = {i["name"] for i in insp.get_indexes(table)} | {u["name"] for u in insp.get_unique_constraints(table)}
        replaced = {"uq_tab_legal_name_name", "ix_tab_legal_record_name_no"}                 # phaply919 đã đổi hai chỉ mục này
        assert {name for name, _cols, _uniq in wanted} - replaced <= have, table
    model_check = next(c["sqltext"] for c in insp.get_check_constraints("tab_legal_record_scope")
                       if c["name"] == "ck_legal_scope_one")
    assert " ".join(model_check.split()) == " ".join(mig._SCOPE_CHECK.split())      # migration và model cùng một biểu thức
    assert mig.revision == "phaply812" and mig.down_revision == "sanpham811"


def test_clear_orphan_legal_name_ids_pure_function(fk_db, no_sync):  # noqa: F811
    mig = _migration()
    n = add_name(fk_db)
    good = add_product(fk_db, "OK", legal_name_id=n.id)
    plain = add_product(fk_db, "PLAIN")
    fk_db.commit()
    fk_db.get_bind().raw_connection().execute("PRAGMA foreign_keys=OFF")      # dựng đúng dữ liệu bẩn mà khóa ngoài sẽ chặn
    add_product(fk_db, "ORPHAN1", legal_name_id=777)
    add_product(fk_db, "ORPHAN2", legal_name_id=778)
    conn = fk_db.connection()
    cleared = mig._clear_orphan_legal_name_ids(conn)
    assert cleared == 2
    rows = dict(conn.execute(sa.text("SELECT code, legal_name_id FROM tab_product")).all())
    assert rows == {"OK": good.legal_name_id, "PLAIN": None, "ORPHAN1": None, "ORPHAN2": None}
    assert mig._clear_orphan_legal_name_ids(conn) == 0           # chạy lại: không còn gì
    assert plain.id


# ── Độ dài, trần danh sách ──────────────────────────────────────────────────────
def test_over_limit_inputs_are_422(fk_db, world, client_as):  # noqa: F811
    world.grant("a1", "legal_name", "all", actions=("read", "create", "write", "delete"))
    c = client_as(world.actor("a1"))
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    assert c.post("/api/legal-names", json={"name": "x" * 256}).status_code == 422
    assert c.post("/api/legal-names", json={"name": "ok", "note": "x" * 501}).status_code == 422
    assert c.post(f"/api/legal-names/{n.id}/records", json={"note": "x" * 501}).status_code == 422
    assert c.post(f"/api/legal-records/{r.id}/documents", json={"doc_type": 2, "doc_no": "x" * 101}).status_code == 422
    assert c.put(f"/api/legal-records/{r.id}/parties", json={"items": [{"party_name": "x"}] * 51}).status_code == 422
    assert c.put(f"/api/legal-records/{r.id}/scopes", json={"items": [{"product_id": 1}] * 201}).status_code == 422
    assert c.get("/api/legal-names", params={"q": "x" * 101}).status_code == 422


def test_models_are_independent_of_product_module_imports():
    """`legal_name/model.py` chỉ import `core`: bộ đồng bộ của sản phẩm nạp nó ở đầu tệp mà không vòng import."""
    import ast
    from app.modules.legal_name import model as legal_model
    src = Path(legal_model.__file__).read_text()
    modules = {n.module for n in ast.walk(ast.parse(src)) if isinstance(n, ast.ImportFrom) and n.module}
    assert all(m.startswith(("app.core", "datetime", "sqlalchemy")) for m in modules), modules
    assert LegalName and LegalDocument and LegalRecordParty and LegalRecordScope


def test_admin_role_gets_every_legal_name_action(db):
    from app.modules.role.model import Permission
    from app.seed import ensure_admin_role
    role = ensure_admin_role(db)
    db.commit()
    row = db.query(Permission).filter(Permission.role_id == role.id, Permission.entity == "legal_name").one()
    assert row.can_read and row.can_create and row.can_write and row.can_delete


# ── Script (M): cổng tên database, chế độ chỉ đọc ───────────────────────────────
@pytest.mark.parametrize("name", ["sp_thu", "procurement", "prod_snap", "", "sp_p2_b", "rv", "dev_p3", "sp_p3"])
def test_mysql_script_refuses_write_on_non_temp_databases(name):
    from scripts.kiem_san_pham_p3_mysql import write_target_error
    assert write_target_error(name)


@pytest.mark.parametrize("name", ["sp_p3_a", "sp_p3_20261211", "rv_p3_snap", "rv_x"])
def test_mysql_script_accepts_only_temp_prefixes(name):
    from scripts.kiem_san_pham_p3_mysql import write_target_error
    assert write_target_error(name) is None


def test_mysql_script_write_mode_exits_before_any_connection(monkeypatch, capsys):
    import scripts.kiem_san_pham_p3_mysql as script

    def boom(*a, **k):
        raise AssertionError("không được mở kết nối khi tên database bị từ chối")

    monkeypatch.setattr(script, "write", boom)
    monkeypatch.setattr(script, "measure", boom)
    assert script.main(["write", "--db", "sp_thu"]) == 2
    assert script.main(["write", "--db", "procurement"]) == 2
    assert "TỪ CHỐI" in capsys.readouterr().out


def test_mysql_script_db_must_match_process_database(monkeypatch):
    import scripts.kiem_san_pham_p3_mysql as script
    from app.core.config import settings
    monkeypatch.setattr(script, "write", lambda *a, **k: pytest.fail("không được chạy"))
    other = "sp_p3_khong_phai_db_cua_tien_trinh"
    assert other != settings.DB_NAME and script.main(["write", "--db", other]) == 2


def test_measure_mode_has_no_write_or_ddl_path():
    """`measure` chỉ SELECT, mở bằng phiên READ ONLY; câu INSERT duy nhất là ca tự kiểm chạy SAU khi đã thấy phiên READ ONLY."""
    import inspect

    import scripts.kiem_san_pham_p3_mysql as script
    src = inspect.getsource(script.measure) + inspect.getsource(script.read_only_engine)
    assert "READ ONLY" in src and "transaction_read_only" in src
    for word in ("alembic", "CREATE ", "ALTER ", "UPDATE ", "DELETE ", "DROP ", "commit()", "create_all"):
        assert word not in src, word
    assert src.count("INSERT") == 1 and src.index("if not ro") < src.index("INSERT")
