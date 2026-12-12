"""duoc-CR-815 — cấu trúc bảng, bộ mã, chuẩn hóa mã bên họ, bài canh mã nguồn và migration (A1, A3 đến A5, A8, A14 phần cặp mã).

Đợt A chưa có controller nên phần quyền đọc / ghi (F4) làm ở đợt B.
"""
import ast
import importlib.util
import inspect
import pathlib
import re
from decimal import Decimal

import pytest
from sqlalchemy import inspect as sa_inspect

from app.core import supplier_code_codes as sc
from app.core.action_catalog import is_known_action, label_of_action
from app.modules.product_supplier_code import normalize as nm
from app.modules.product_supplier_code import unit_factor as uf
from app.modules.product_supplier_code.model import ProductSupplierCode as Pair
from san_pham_p5_factory_cr815 import fk_db  # noqa: F401

MODULE_DIR = pathlib.Path(inspect.getsourcefile(nm)).parent
MIGRATION = next(p for p in (pathlib.Path(__file__).resolve().parents[2] / "backend" / "migrations" / "versions",
                             pathlib.Path(__file__).resolve().parents[2] / "migrations" / "versions") if p.exists())


def test_table_fks_indexes_and_generated_columns(fk_db):
    insp = sa_inspect(fk_db.get_bind())
    fks = {(f["constrained_columns"][0], f["referred_table"]): f["options"].get("ondelete") for f in insp.get_foreign_keys(Pair.__tablename__)}
    assert fks == {("product_id", "tab_product"): "RESTRICT", ("supplier_id", "tab_supplier"): "RESTRICT",
                   ("supplier_unit_id", "tab_unit"): "RESTRICT"}
    uniques = {u["name"]: tuple(u["column_names"]) for u in insp.get_unique_constraints(Pair.__tablename__)}
    assert uniques == {"uq_tab_psc_pair": ("supplier_id", "supplier_item_code", "product_id", "stock_condition"),
                       "uq_tab_psc_default": ("product_id", "supplier_id", "stock_condition", "default_slot"),
                       "uq_tab_psc_resolve": ("supplier_id", "supplier_item_code", "stock_condition", "resolve_slot")}
    plain = {i["name"]: tuple(i["column_names"]) for i in insp.get_indexes(Pair.__tablename__) if not i["unique"]}
    assert plain == {"ix_tab_psc_status": ("status",)}                                 # không có chỉ mục (product_id, supplier_id) thừa
    for name in ("default_slot", "resolve_slot"):
        col = Pair.__table__.c[name]
        assert col.computed is not None and col.computed.persisted is False, name
    for audit in ("id", "created_at", "created_by", "updated_at", "updated_by"):
        assert audit in Pair.__table__.c
    assert Pair.__table__.c.supplier_item_code.type.length == 100 and Pair.__table__.c.supplier_item_name.type.length == 255
    assert Pair.__table__.c.note.type.length == 500
    assert Pair.__table__.dialect_options["mysql"]["collate"] == "utf8mb4_unicode_ci"


def test_status_codes_frozen_registered_and_in_generated_typescript():
    assert {x.name: int(x) for x in sc.SupplierCodeStatus} == {"PENDING": 1, "APPROVED": 2, "STOPPED": 3}
    assert sc.PAIR_CONDITIONS == (1, 2, 3) and sc.NOT_STOPPED == (1, 2)
    assert sc.SUPPLIER_CODE_STATUS_SET.label_of("2") == "Đã duyệt"
    from app.core import code_sets  # noqa: F401
    from app.core.status_catalog import all_sets
    assert "supplier_code_status" in all_sets()
    path = next((p / "frontend-v2/src/shared/constants/statuses.ts" for p in pathlib.Path(__file__).resolve().parents
                 if (p / "frontend-v2/src/shared/constants/statuses.ts").exists()), None)
    if path is None:
        pytest.skip("không có frontend-v2 trong môi trường này")
    assert "export const SUPPLIER_CODE_STATUS:" in path.read_text(encoding="utf-8")


def test_action_code_registered():
    assert is_known_action("product_supplier_code")
    assert label_of_action("product_supplier_code") == "Đổi mã theo nhà cung cấp của sản phẩm"


# Bảng đo trên MySQL 8.0 với `utf8mb4_unicode_ci` (rà N2): (a, b, MySQL coi bằng nhau?). Hàm chuẩn hóa phải khớp từng dòng.
COLLATION_TABLE = [
    ("A-001", "a-001", True), ("A-001", "Á-001", True), ("A-001", "Ａ-００１", True), ("A-001", "Ạ-001", True),
    ("O-1", "Ơ-1", True), ("U-1", "Ư-1", True), ("ß", "SS", True), ("A-001", "A-001 ", True), ("A-001", "A-001\xa0", True),
    ("D-1", "Đ-1", False), ("a", "a​", True), ("i", "ı", False), ("A-001", "A-002", False), ("A 1", "A1", False),
]


@pytest.mark.parametrize("a,b,equal", COLLATION_TABLE)
def test_normalize_matches_pinned_collation_table(a, b, equal):
    assert (nm.normalize_item_code(a) == nm.normalize_item_code(b)) is equal


def test_clean_strips_invisible_and_edges_but_keeps_case():
    assert nm.clean_item_code("\xa0 A-b​1 ") == "A-b1"
    assert nm.clean_item_code(None) == "" and nm.normalize_item_code("​ ") == ""


def test_factor_range_boundaries():
    assert uf.check_factor_range(Decimal("999999999999.999999")) == uf.FACTOR_MAX
    for bad in (Decimal(0), Decimal(-1), Decimal("0.0000001"), Decimal("NaN"), Decimal("Infinity"), Decimal("1000000000000")):
        with pytest.raises(Exception):
            uf.check_factor_range(bad)


def test_no_bare_flush_commit_or_bulk_delete_in_module():
    """Quyết 17: mọi đẩy qua `flush_or_conflict`, mọi commit qua `commit_or_conflict`; xóa qua ORM từng dòng (soi cây cú pháp, không soi chữ)."""
    for path in MODULE_DIR.glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr in ("flush", "commit") and isinstance(node.func.value, ast.Name) and node.func.value.id in ("db", "session"):
                    raise AssertionError(f"{path.name}:{node.lineno} gọi {node.func.attr}() trần")
                if node.func.attr == "delete" and isinstance(node.func.value, ast.Call):
                    raise AssertionError(f"{path.name}:{node.lineno} xóa hàng loạt bằng query.delete()")


def test_module_files_stay_under_200_lines():
    for path in MODULE_DIR.glob("*.py"):
        assert len(path.read_text(encoding="utf-8").splitlines()) <= 200, path.name


def test_services_never_read_pair_by_bare_db_get():
    for name in ("write_service.py", "approve_service.py", "write_rules.py"):
        assert not re.search(r"db\.get\(Pair", (MODULE_DIR / name).read_text(encoding="utf-8")), name


# ── Migration ───────────────────────────────────────────────────────────────────
@pytest.fixture(scope="module")
def mig():
    path = next(MIGRATION.glob("mancc815_*.py"))
    spec = importlib.util.spec_from_file_location("mancc815_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, path


def test_migration_revision_chain_and_hygiene(mig):
    module, path = mig
    assert module.revision == "mancc815" and module.down_revision == "dinhmuc814"
    text = path.read_text(encoding="utf-8")
    assert "from app" not in text and "import app" not in text                          # không nhập `app`
    assert "lock_wait_timeout = 60" in text and "mysql_collate=_COLLATION" in text and "utf8mb4_unicode_ci" in text
    assert "MANCC815_DUNG_SAU_BUOC" in text
    assert text.index("lock_wait_timeout") < text.index("_create_table()", text.index("def upgrade"))


# ── Script (M) ──────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("name", ["sp_thu", "procurement", "prod_snap", "", "other_db", "sp_p4_a"])
def test_mysql_script_refuses_real_or_foreign_databases_before_connecting(name):
    from scripts.kiem_san_pham_p5_mysql import write_target_error
    assert write_target_error(name)


@pytest.mark.parametrize("name", ["sp_p5_a", "rv_p5_probe"])
def test_mysql_script_accepts_temporary_databases(name):
    from scripts.kiem_san_pham_p5_mysql import write_target_error
    assert write_target_error(name) is None
