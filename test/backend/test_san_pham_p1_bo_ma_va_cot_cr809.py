"""duoc-CR-809 P1: bộ mã, cột mới, schema (A2, E3), điền lùi `tab_product` (A12, A13 phần migration) — (S) SQLite.

SQLite so chữ phân biệt hoa thường nên ca phụ thuộc collation MySQL nằm ở `scripts/kiem_san_pham_p1_mysql.py` (M).
"""
from decimal import Decimal

import pytest
from pydantic import ValidationError
from sqlalchemy import text

from app.core import product_codes as pc
from app.core import status_catalog
from app.core.code_sets import __all__ as _code_sets_loaded  # noqa: F401  (nạp mọi bộ mã)
from app.modules.catalog.name_key import normalize_name_key
from app.modules.catalog.schema import UnitCreate, UnitOut, UnitUpdate
from app.modules.catalog.standard_units import STANDARD_UNITS
from app.modules.product.model import Product, ProductBrand
from app.modules.product.schema import ProductBrandCreate, ProductCreate, ProductOut, ProductUpdate
from app.modules.product.search_text import build_product_search_text
from app.modules.supplier.model import Supplier
from app.modules.supplier.schema import SupplierCreate, SupplierOut, SupplierUpdate
from san_pham_p1_factory_cr809 import add_group, add_product, add_unit, fk_db, load_sanpham809, no_sync  # noqa: F401


# ── Bộ mã ──────────────────────────────────────────────────────────────────────
def _values(name: str) -> dict[str, str]:
    cs = status_catalog.get(name)
    return {c.value: c.label for c in cs.codes}


@pytest.mark.parametrize("name,expected", [
    ("item_role", {0, 1, 2, 3, 4, 5}),
    ("product_biz_status", {1, 2, 3}),
    ("product_design_status", {0, 1, 2, 3, 4, 5, 6}),
    ("product_legal_status", {0, 1, 2}),
    ("unit_category", {0, 1, 2, 3, 4, 5, 6}),
    ("stock_condition", {1, 2, 3, 4}),
])
def test_six_code_sets_registered_with_fixed_numbers(name, expected):
    assert {int(v) for v in _values(name)} == expected
    assert all(label for label in _values(name).values())


def test_enum_numbers_do_not_change_meaning():
    assert (pc.ItemRole.PACKAGING, pc.ItemRole.MATERIAL, pc.ItemRole.FINISHED) == (1, 2, 4)
    assert pc.StockCondition.PENDING_CHECK == 4 and pc.StockCondition.RECOVERED == 3
    assert pc.PURCHASING_ITEM_ROLES == (0, 1, 2)
    assert pc.WORSE_BIZ == {3} and pc.WORSE_DESIGN == {5, 6} and pc.WORSE_LEGAL == {1}
    assert pc.PHYSICAL_UNIT_CATEGORIES == {2, 3, 4, 5}


def test_generated_typescript_lists_six_sets():
    from pathlib import Path

    ts = (Path(__file__).resolve().parents[2] / "frontend-v2" / "src" / "shared" / "constants" / "statuses.ts")
    if not ts.exists():   # trong container api không có thư mục frontend-v2
        pytest.skip("không thấy statuses.ts")
    body = ts.read_text(encoding="utf-8")
    for name in ("item_role", "product_biz_status", "product_design_status", "product_legal_status", "unit_category",
                 "stock_condition"):
        assert name in body


# ── Cột, mặc định, nhãn ────────────────────────────────────────────────────────
def test_product_defaults_and_labels(db):
    p = add_product(db, "SP1")
    db.refresh(p)
    assert (p.item_role, p.biz_status, p.design_status, p.legal_status) == (0, 1, 0, 0)
    assert p.is_stock_item is True and p.track_lot is False and p.shelf_life_days is None
    assert p.item_group_id is None and p.stock_unit_id is None and p.brand_id is None and p.legal_name_id is None
    assert (p.trade_name, p.tax_code, p.design_note) == ("", "", "")
    assert p.search_text == "sp1 san pham"      # bộ đồng bộ before_flush dựng từ mã + tên (đợt B)
    assert p.item_role_label == "Chưa phân loại" and p.biz_status_label == "Đang dùng"
    assert p.design_status_label == "Không áp dụng" and p.legal_status_label == "Không áp dụng"


def test_unit_and_supplier_defaults(db):
    u = add_unit(db, "Kg")
    db.refresh(u)
    assert (u.category, u.symbol, u.factor_to_base, u.is_base, u.must_be_whole) == (0, "", None, False, False)
    s = Supplier(code="S1", name="NCC")
    db.add(s)
    db.commit()
    db.refresh(s)
    assert s.is_processor is False and s.is_internal is False


def test_column_lengths_in_model_match_schema_limits():
    assert Product.__table__.c.unit.type.length == 100 and Product.__table__.c.item_group.type.length == 100
    assert Product.__table__.c.search_text.type.length == 1200
    assert ProductBrand.__table__.c.code.type.length == 25


# ── Schema: trần độ dài, không nhận ghi trường cấm (A2, E3) ─────────────────────
def _p(**kw):
    return dict(code="A", name="B", **kw)


@pytest.mark.parametrize("field,n", [("trade_name", 256), ("tax_code", 51), ("design_note", 501), ("unit", 101), ("item_group", 101)])
def test_product_schema_rejects_over_length(field, n):
    with pytest.raises(ValidationError):
        ProductCreate(**_p(**{field: "x" * n}))
    ProductCreate(**_p(**{field: "x" * (n - 1)}))


def test_product_schema_limits_and_forbidden_fields():
    with pytest.raises(ValidationError):
        ProductCreate(**_p(shelf_life_days=36501))
    with pytest.raises(ValidationError):
        ProductCreate(**_p(shelf_life_days=-1))
    with pytest.raises(ValidationError):
        ProductCreate(**_p(item_role=9))
    for model in (ProductCreate, ProductUpdate):
        keys = set(model.model_fields)
        assert not keys & {"legal_name_id", "search_text", "biz_status", "design_status", "legal_status"}
        assert {"item_role", "stock_unit_id", "item_group_id", "brand_id", "trade_name", "is_stock_item"} <= keys


def test_unit_and_brand_schema_limits():
    with pytest.raises(ValidationError):
        UnitCreate(name="x", symbol="s" * 26)
    with pytest.raises(ValidationError):
        ProductBrandCreate(code="c" * 26, name="n")
    with pytest.raises(ValidationError):
        ProductBrandCreate(code="c", name="n" * 101)
    ProductBrandCreate(code="c" * 25, name="n" * 100)


@pytest.mark.parametrize("bad", [Decimal(0), Decimal(-1), Decimal(10**13) + 1, Decimal("1.12345678901"), Decimal(10**14)])
def test_unit_factor_to_base_limits(bad):
    with pytest.raises(ValidationError):
        UnitCreate(name="x", factor_to_base=bad)
    with pytest.raises(ValidationError):
        UnitUpdate(factor_to_base=bad)


def test_unit_factor_to_base_accepts_valid_and_null():
    assert UnitCreate(name="x", factor_to_base=Decimal("0.0000000001")).factor_to_base == Decimal("0.0000000001")
    assert UnitCreate(name="x", factor_to_base=Decimal(10**13)).factor_to_base is not None
    assert UnitCreate(name="x").factor_to_base is None


def test_unit_update_rejects_explicit_null_for_not_null_columns():
    for field in ("category", "symbol", "is_base", "must_be_whole"):
        with pytest.raises(ValidationError):
            UnitUpdate(**{field: None})
    assert UnitUpdate().model_dump(exclude_unset=True) == {}
    with pytest.raises(ValidationError):
        UnitUpdate(category=7)


def test_supplier_update_rejects_null_flags():
    for field in ("is_processor", "is_internal"):
        with pytest.raises(ValidationError):
            SupplierUpdate(**{field: None})


# E3: khóa cũ của Out còn nguyên (danh sách chép cứng), chỉ THÊM
OLD_PRODUCT_OUT = {"code", "name", "invoice_name", "legal_name", "item_group", "unit", "hh_code", "hh_name", "specs",
                   "is_active", "id", "updated_at"}
OLD_UNIT_OUT = {"code", "name", "is_active", "id"}
OLD_SUPPLIER_OUT = {"code", "name", "legal_type", "tax_code", "address", "supplier_type", "contact_person", "phone",
                    "payment_terms", "bank_account", "bank_name", "bank_account_name", "vat", "is_active",
                    "inspection_days", "return_days", "invoice_deadline", "id", "legal_type_label", "updated_at"}


def test_out_schemas_only_add_keys():
    assert OLD_PRODUCT_OUT <= set(ProductOut.model_fields)
    assert OLD_UNIT_OUT <= set(UnitOut.model_fields)
    assert OLD_SUPPLIER_OUT <= set(SupplierOut.model_fields)
    assert "legal_name_id" in ProductOut.model_fields and "search_text" not in ProductOut.model_fields
    assert {"is_processor", "is_internal"} <= set(SupplierCreate.model_fields)


def test_product_out_carries_numbers_and_labels(db):
    p = add_product(db, "SP2", item_role=2, biz_status=2)
    out = ProductOut.model_validate(p).model_dump()
    assert out["item_role"] == 2 and out["item_role_label"] == "Nguyên liệu"
    assert out["biz_status"] == 2 and out["biz_status_label"] == "Tạm ngưng"
    assert out["legal_name_id"] is None and "search_text" not in out


# ── Bản chụp trong migration khớp bản gốc ──────────────────────────────────────
SAMPLES = ["Kg", " kg ", "KG", "Kg  ", "Đôi", "doi", "Lít", "LIT", "Túi/Gói", "à", "Nhãn   Thùng", "", None]


def test_migration_normalize_name_key_matches_app():
    mod = load_sanpham809()
    for s in SAMPLES:
        assert mod.normalize_name_key(s) == normalize_name_key(s)
    assert normalize_name_key("Đ") == normalize_name_key("D") == "d"
    assert normalize_name_key("Kg ") == normalize_name_key("kg")


def test_migration_search_text_matches_app():
    mod = load_sanpham809()
    args = ("HH5036", "Dầu gội Đặc Biệt", "Tên Nhãn", "Tên hóa đơn", "HH-1", "Tên HH")
    assert mod.build_search_text(*args) == build_product_search_text(*args)
    assert mod.build_search_text("A", "", None, "  ", "", "") == "a"
    assert len(build_product_search_text("x" * 600, "y" * 600, "z" * 600, "", "", "")) == 1200


def test_migration_standard_units_match_module():
    mod = load_sanpham809()
    mine = [(s.name, int(s.category), None if s.factor_to_base is None else float(s.factor_to_base), s.is_base,
             s.must_be_whole, tuple(a for a in s.aliases)) for s in STANDARD_UNITS]
    assert mod.STANDARD_UNITS == tuple(mine)


def test_standard_units_follow_design_table():
    by = {s.name: s for s in STANDARD_UNITS}
    for cat in (2, 3, 4, 5):
        bases = [s for s in STANDARD_UNITS if s.category == cat and s.is_base]
        assert len(bases) == 1 and bases[0].factor_to_base == 1
    assert by["Kg"].factor_to_base == 1000 and by["Tấn"].factor_to_base == 1000000 and by["Lít"].factor_to_base == 1000
    assert by["cm"].factor_to_base == 10 and by["m"].factor_to_base == 1000
    assert all(s.must_be_whole for s in STANDARD_UNITS if s.category in (1, 6))
    assert not any(s.is_base or s.factor_to_base is not None for s in STANDARD_UNITS if s.category in (1, 6))
    assert len(STANDARD_UNITS) == len({normalize_name_key(s.name) for s in STANDARD_UNITS}) == 24


# ── Điền lùi (A12, A13) ────────────────────────────────────────────────────────
def _rows(db):
    return {r.code: r for r in db.query(Product).order_by(Product.id).all()}


def _refresh_all(db):
    db.expire_all()
    return _rows(db)


def _run_backfill(db):
    mod = load_sanpham809()
    db.flush()
    stats = mod.backfill_products(db.connection())
    db.commit()
    return stats


def test_backfill_matches_unit_and_group_and_builds_search_text(db, no_sync):
    add_unit(db, "Kg")
    add_unit(db, "Cái")
    add_group(db, "Nhãn Thùng", code="PLO9")
    add_group(db, "NL", code="PLONL")
    add_group(db, "Chai", code="PLO1")
    add_product(db, "P1", name="Dầu Gội", unit="kg ", item_group="nhãn thùng", trade_name="Tên Nhãn")
    add_product(db, "P2", unit="CÁI", item_group="plo1")                # khớp theo MÃ phân loại, chép tên chuẩn
    add_product(db, "P3", unit="Xyz", item_group="Lạ")                 # chữ lạ: giữ chữ, id NULL
    add_product(db, "P4", unit="", item_group=" nl ")                  # NL: loại 2 (khóa so bỏ khoảng trắng)
    add_product(db, "P5", item_group="Chai")
    stats = _run_backfill(db)
    r = _refresh_all(db)
    assert r["P1"].stock_unit_id is not None and r["P1"].unit == "Kg"
    assert r["P1"].item_group == "Nhãn Thùng" and r["P1"].item_group_id is not None
    assert r["P2"].unit == "Cái" and r["P2"].item_group == "Chai" and r["P2"].item_group_id is not None
    assert (r["P3"].stock_unit_id, r["P3"].item_group_id, r["P3"].unit, r["P3"].item_group) == (None, None, "Xyz", "Lạ")
    assert r["P4"].item_role == 2 and r["P4"].item_group_id is not None and r["P4"].stock_unit_id is None
    assert r["P5"].item_role == 0
    assert r["P1"].search_text == "p1 dau goi ten nhan"
    assert all(p.search_text for p in r.values())
    assert stats["products"] == 5 and stats["unit_unmatched"] == 1 and stats["group_unmatched"] == 1
    assert stats["unit_text_changed"] == 2 and stats["group_text_changed"] == 3   # kg, CÁI; nhãn thùng, plo1, " nl "
    assert stats["role_material"] == 1


def test_backfill_biz_status_follows_is_active_and_keeps_suspended(db, no_sync):
    add_product(db, "ON", is_active=True)
    add_product(db, "OFF", is_active=False)                          # biz_status mặc định 1: lệch, phải về 3
    add_product(db, "PAUSE", is_active=True, biz_status=2)           # tạm ngưng vẫn is_active: giữ 2
    stats = _run_backfill(db)
    r = _refresh_all(db)
    assert (r["ON"].biz_status, r["OFF"].biz_status, r["PAUSE"].biz_status) == (1, 3, 2)
    assert stats["biz_fixed"] == 1
    assert db.query(Product).filter(Product.is_active.is_(False), Product.biz_status != 3).count() == 0


def test_backfill_is_idempotent_and_does_not_overwrite_newer_data(db, no_sync):
    add_unit(db, "Kg")
    add_group(db, "NL")
    add_product(db, "A", unit="kg", item_group="NL")
    add_product(db, "B", item_group="NL", item_role=4)               # đã có loại 4: nâng lên 2 chỉ khi khác 2
    _run_backfill(db)
    first = {k: (v.unit, v.stock_unit_id, v.item_role, v.biz_status, v.search_text) for k, v in _refresh_all(db).items()}
    stats = _run_backfill(db)
    second = {k: (v.unit, v.stock_unit_id, v.item_role, v.biz_status, v.search_text) for k, v in _refresh_all(db).items()}
    assert first == second
    assert stats["unit_matched"] == 0 and stats["role_material"] == 0 and stats["search_text_set"] == 0
    assert stats["biz_fixed"] == 0


def test_backfill_a13_every_nl_product_has_role_2(db, no_sync):
    add_group(db, "NL")
    for i in range(5):
        add_product(db, f"N{i}", item_group="NL", item_role=i)
    _run_backfill(db)
    assert db.query(Product).filter(Product.item_group == "NL", Product.item_role != 2).count() == 0


def test_backfill_does_not_touch_matched_rows_text_when_id_already_set(db, no_sync):
    u = add_unit(db, "Kg")
    add_product(db, "X", unit="Kg cũ", stock_unit_id=u.id)           # đã có id: không tra lại, không đổi chữ
    _run_backfill(db)
    assert _refresh_all(db)["X"].unit == "Kg cũ"


def test_backfill_handles_many_rows_in_batches(db, no_sync):
    add_unit(db, "Cái")
    for i in range(25):
        add_product(db, f"M{i:03d}", unit="cái")
    mod = load_sanpham809()
    stats = mod.backfill_products(db.connection(), batch=7)
    db.commit()
    assert stats["unit_matched"] == 25
    assert db.query(Product).filter(Product.stock_unit_id.is_(None)).count() == 0
    assert db.execute(text("SELECT COUNT(*) FROM tab_product WHERE search_text = ''")).scalar() == 0
