"""duoc-CR-809 P1 đợt B: `ensure_standard_units` bản ORM, seed (đơn vị nạp trước mã mẫu), script dựng lại `search_text`,
bài canh SQL thô lên `tab_product` — (S) SQLite."""
import re
from pathlib import Path

import pytest

from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.name_key import normalize_name_key
from app.modules.catalog.standard_units import STANDARD_UNITS, ensure_standard_units
from app.modules.product.model import Product
from san_pham_p1_factory_cr809 import add_group, add_product, add_unit, fk_db  # noqa: F401

BACKEND = next(p for p in (Path(__file__).resolve().parents[2] / "backend", Path("/app")) if (p / "app").exists())


def test_ensure_standard_units_on_empty_table_inserts_all_24(db):
    res = ensure_standard_units(db)
    db.commit()
    assert res == {"assigned": 0, "inserted": 24}
    by = {u.name: u for u in db.query(Unit).all()}
    assert len(by) == 24 and by["Kg"].factor_to_base == 1000 and by["Gram"].is_base and by["Cái"].must_be_whole
    assert all(u.created_by == 0 and u.is_active for u in by.values())
    for cat in (2, 3, 4, 5):
        assert len([u for u in by.values() if u.category == cat and u.is_base]) == 1


def test_ensure_standard_units_assigns_matches_alias_and_is_idempotent(db):
    add_unit(db, "kg", "K1")
    add_unit(db, "gr", "G1")                                  # chỉ có cách viết khác: gán thuộc tính chuẩn, không chèn Gram
    edited = add_unit(db, "Lít", "L1", category=5)            # người dùng đã sửa nhóm: không đè
    res = ensure_standard_units(db)
    db.commit()
    assert res["assigned"] == 2 and res["inserted"] == 21
    names = {u.name for u in db.query(Unit).all()}
    assert "Gram" not in names and "gr" in names and len(names) == 24
    db.refresh(edited)
    assert edited.category == 5
    assert ensure_standard_units(db) == {"assigned": 0, "inserted": 0}


def test_ensure_standard_units_avoids_code_collision(db):
    add_unit(db, "Cái moi", "Chai")                           # mã `Chai` đã bị chiếm
    ensure_standard_units(db)
    db.commit()
    chai = db.query(Unit).filter_by(name="Chai").one()
    assert chai.code == "CHAI1" and db.query(Unit).count() == 25     # bao-CR-810: mã viết liền, trùng thì thêm số


def test_ensure_standard_units_matches_migration_table():
    from san_pham_p1_factory_cr809 import load_sanpham809
    mod = load_sanpham809()
    assert [(s.name, s.category, s.factor_to_base, s.is_base, s.must_be_whole) for s in STANDARD_UNITS] == \
           [(s[0], s[1], s[2], s[3], s[4]) for s in mod.STANDARD_UNITS]


def test_seed_loads_units_and_groups_before_sample_products():
    src = (BACKEND / "app" / "seed.py").read_text(encoding="utf-8")
    assert src.index('_load("units.json"') < src.index("for code, name, group, unit in (SAMPLE_PRODUCTS")
    assert src.index('_load("item_groups.json"') < src.index("for code, name, group, unit in (SAMPLE_PRODUCTS")
    assert "ensure_standard_units(db)" in src


def test_sample_products_get_ids_when_units_and_groups_exist_first(fk_db):
    """Mô phỏng thứ tự seed mới: đơn vị + phân loại trước, mã mẫu sau → mã có id."""
    db = fk_db
    ensure_standard_units(db)
    add_group(db, "Thùng", code="PLO2")
    db.commit()
    db.add(Product(code="MAU1", name="Mẫu", item_group="Thùng", unit="Cái", is_active=True))
    db.commit()
    got = db.query(Product).filter_by(code="MAU1").one()
    assert got.stock_unit_id is not None and got.item_group_id is not None


def test_rebuild_search_text_script_only_writes_changed_rows(db):
    from scripts.rebuild_product_search_text import rebuild
    add_product(db, "A", name="Dầu Gội", trade_name="Nhãn X")
    add_product(db, "B", name="Sữa")
    db.query(Product).filter_by(code="A").update({"search_text": "cũ"}, synchronize_session=False)
    db.commit()
    assert rebuild(db, dry_run=True) == {"products": 2, "changed": 1}
    assert db.query(Product).filter_by(code="A").one().search_text == "cũ"
    assert rebuild(db) == {"products": 2, "changed": 1}
    assert db.query(Product).filter_by(code="A").one().search_text == "a dau goi nhan x"
    assert rebuild(db) == {"products": 2, "changed": 0}


# ── Bài canh soi mã: không đường ghi nào đi vòng bộ đồng bộ ─────────────────────
_RAW_PATTERNS = [
    r"\bupdate\(\s*Product\b", r"\binsert\(\s*Product\b", r"\bdelete\(\s*Product\b",
    r"query\(\s*Product\s*\)[^\n]*\.(update|delete)\(", r"bulk_(insert|update)_mappings\(\s*Product\b",
    r"UPDATE\s+tab_product\s", r"INSERT\s+INTO\s+tab_product\s",
]
# SQL thô có chủ đích: script sửa hóa đơn, migration, hai kịch bản kiểm MySQL (chạy trên database tạm trong giao dịch hoàn tác,
# từ chối `procurement` / `prod_snap`; kịch bản đợt C cần ghi chữ `unit` lệch tên mà bộ đồng bộ không cho tạo qua ORM)
_ALLOWED = {"update_invoice_name.py", "sanpham809_san_pham_p1.py", "kiem_san_pham_p1_mysql.py",
            "kiem_san_pham_p1_dot_c_mysql.py",
            #  duoc-CR-812: kịch bản (M) của P3 chèn 6.000 mã tổng hợp bằng SQL trần để đo D8 (chỉ chạy trên database `sp_p3_*` / `rv_*`)
            "kiem_san_pham_p3_mysql_ca.py",
            #  duoc-CR-823: kịch bản đo tốc độ dựng 30.000 / 60.000 mã giả bằng SQL trần vào database tạm `rv_perf_*` (từ chối `procurement`)
            "kiem_toc_do_san_pham_cr823_du_lieu.py"}


def test_no_code_writes_tab_product_around_the_orm():
    offenders = []
    roots = [BACKEND / "app", BACKEND / "scripts"]
    for root in roots:
        for path in root.rglob("*.py"):
            if path.name in _ALLOWED:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for pat in _RAW_PATTERNS:
                if re.search(pat, text, flags=re.IGNORECASE if "tab_product" in pat else 0):
                    offenders.append(f"{path.relative_to(BACKEND)}: {pat}")
    assert offenders == [], offenders
