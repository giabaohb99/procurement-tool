"""duoc-CR-809 P1 đợt B: bộ đồng bộ `before_flush` của `tab_product` (C2, C3, C6, A13, B2, thứ tự bộ nghe, đếm truy vấn) — (S) SQLite.

Mọi bài dùng `fk_db` (bật khóa ngoài) để lỗi lọt bộ đồng bộ vẫn nổ ở khóa ngoài. Ca phụ thuộc so chữ của MySQL
(mã viết thường khớp mã hoa, CSV `kg` khớp `Kg`) chỉ thử được ở bản (M): `scripts/kiem_san_pham_p1_mysql.py`.
"""
import io

import openpyxl
import pytest
from fastapi import HTTPException
from sqlalchemy import event
from sqlalchemy.orm import Session

from app.core.logging_codes import SOURCE_SCRIPT
from app.core.request_context import open_context
from app.modules.catalog.model import ItemGroup, Unit, Warehouse
from app.modules.import_tool import catalog_import
from app.modules.import_tool.model import ImportBatch, ImportLog, ImportMode, ImportModule, ImportStatus, LogLevel
from app.modules.inventory.model import Inventory, InventoryMove
from app.modules.product.model import Product
from san_pham_p1_factory_cr809 import add_brand, add_group, add_product, add_unit, fk_db, savepoint_that  # noqa: F401


def _get(db, code) -> Product:
    db.expire_all()
    return db.query(Product).filter(Product.code == code).one()


def _flush_400(db):
    with pytest.raises(HTTPException) as ei:
        db.flush()
    assert ei.value.status_code == 400
    db.rollback()
    return str(ei.value.detail)


# ── biz_status <-> is_active (C2) ──────────────────────────────────────────────
def test_new_product_status_both_directions(fk_db):
    a = add_product(fk_db, "A", is_active=False)
    b = add_product(fk_db, "B", biz_status=3)
    c = add_product(fk_db, "C")
    d = add_product(fk_db, "D", biz_status=2)
    assert (a.biz_status, a.is_active) == (3, False)
    assert (b.biz_status, b.is_active) == (3, False)
    assert (c.biz_status, c.is_active) == (1, True)
    assert (d.biz_status, d.is_active) == (2, True)          # tạm ngưng vẫn is_active


def test_old_path_is_active_drives_biz_status_and_suspended_is_kept(fk_db):
    p = add_product(fk_db, "P", biz_status=2)
    p.is_active = True                                       # PATCH gửi lại is_active=true: không đổi gì, giữ 2
    fk_db.commit()
    assert _get(fk_db, "P").biz_status == 2
    p.is_active = False
    fk_db.commit()
    assert _get(fk_db, "P").biz_status == 3
    p.is_active = True                                       # đang 3 thì true -> 1
    fk_db.commit()
    got = _get(fk_db, "P")
    assert (got.biz_status, got.is_active) == (1, True)


def test_biz_status_change_wins_over_is_active(fk_db):
    p = add_product(fk_db, "P")
    p.biz_status = 3
    fk_db.commit()
    assert _get(fk_db, "P").is_active is False
    p.biz_status = 2
    fk_db.commit()
    assert _get(fk_db, "P").is_active is True


def test_invalid_biz_status_and_item_role_rejected(fk_db):
    add_product(fk_db, "P")
    p = _get(fk_db, "P")
    p.biz_status = 9
    assert "không hợp lệ" in _flush_400(fk_db)
    p = _get(fk_db, "P")
    p.item_role = 77
    assert "không hợp lệ" in _flush_400(fk_db)


# ── code không đổi (C1 phần P1) ────────────────────────────────────────────────
def test_code_of_saved_product_cannot_change(fk_db):
    add_product(fk_db, "KEEP")
    p = _get(fk_db, "KEEP")
    p.code = "THAY"
    assert "mã sản phẩm" in _flush_400(fk_db)
    p = _get(fk_db, "KEEP")
    p.code = "KEEP"                                          # gán lại đúng giá trị cũ thì không phải đổi
    fk_db.commit()


# ── id <-> chữ (C6) ────────────────────────────────────────────────────────────
def test_unit_text_only_resolves_id_and_copies_standard_name(fk_db):
    u = add_unit(fk_db, "Kg")
    p = add_product(fk_db, "P", unit="kg ")
    assert (p.stock_unit_id, p.unit) == (u.id, "Kg")


def test_unit_id_wins_and_copies_name(fk_db):
    u = add_unit(fk_db, "Lít")
    p = add_product(fk_db, "P", stock_unit_id=u.id, unit="rác")
    assert (p.stock_unit_id, p.unit) == (u.id, "Lít")


def test_unit_id_null_clears_text_when_no_stock(fk_db):
    u = add_unit(fk_db, "Kg")
    p = add_product(fk_db, "P", stock_unit_id=u.id)
    p.stock_unit_id = None
    fk_db.commit()
    got = _get(fk_db, "P")
    assert (got.stock_unit_id, got.unit) == (None, "")


def test_unknown_text_keeps_text_and_null_id_and_unknown_id_is_400(fk_db):
    add_unit(fk_db, "Kg")
    p = add_product(fk_db, "P", unit="Xyz", item_group="Lạ")
    assert (p.stock_unit_id, p.unit, p.item_group_id, p.item_group) == (None, "Xyz", None, "Lạ")
    q = _get(fk_db, "P")
    q.stock_unit_id = 9999
    assert "đơn vị tính" in _flush_400(fk_db)
    q = _get(fk_db, "P")
    q.item_group_id = 9999
    assert "phân loại" in _flush_400(fk_db)


def test_group_resolves_by_name_then_by_code(fk_db):
    g = add_group(fk_db, "Nhãn Thùng", code="PLO9")
    a = add_product(fk_db, "A", item_group="nhan thung")
    b = add_product(fk_db, "B", item_group="plo9")           # gõ MÃ phân loại: id điền, chữ thành tên
    assert (a.item_group_id, a.item_group) == (g.id, "Nhãn Thùng")
    assert (b.item_group_id, b.item_group) == (g.id, "Nhãn Thùng")


def test_brand_must_exist(fk_db):
    brand = add_brand(fk_db)
    assert add_product(fk_db, "OK", brand_id=brand.id).brand_id == brand.id
    p = add_product(fk_db, "P2")
    p.brand_id = 999
    assert "thương hiệu" in _flush_400(fk_db)


# ── Luật 3: đơn vị tồn (C3) ────────────────────────────────────────────────────
def _stocked(db, move_only=False):
    kg, cai = add_unit(db, "Kg"), add_unit(db, "Cái")
    p = add_product(db, "S", stock_unit_id=kg.id)
    if move_only:
        db.add(InventoryMove(product_code="S", warehouse_code="K1", qty=1))
    else:
        db.add(Inventory(product_code="S", warehouse_code="K1", qty=1))
    db.commit()
    return kg, cai, p


@pytest.mark.parametrize("move_only", [False, True])
def test_unit_change_blocked_when_stock_or_moves_exist(fk_db, move_only):
    kg, cai, _ = _stocked(fk_db, move_only)
    p = _get(fk_db, "S")
    p.stock_unit_id = cai.id
    assert "đã có tồn hoặc biến động kho" in _flush_400(fk_db)
    p = _get(fk_db, "S")
    p.unit = "Cái"                                           # đường cũ chỉ gửi chữ: cũng bị chặn
    assert "đã có tồn" in _flush_400(fk_db)
    p = _get(fk_db, "S")
    p.stock_unit_id = None                                   # về trống cũng là đổi
    assert "đã có tồn" in _flush_400(fk_db)
    p = _get(fk_db, "S")
    p.unit = ""
    assert "đã có tồn" in _flush_400(fk_db)


def test_unit_change_allowed_for_same_unit_and_from_empty(fk_db):
    kg, cai, _ = _stocked(fk_db)
    p = _get(fk_db, "S")
    p.unit = "kg"                                            # khác hoa thường, cùng đơn vị: được
    fk_db.commit()
    assert _get(fk_db, "S").unit == "Kg"
    add_product(fk_db, "E")                                  # chưa có đơn vị: trống sang có luôn được dù có biến động
    fk_db.add(InventoryMove(product_code="E", warehouse_code="K1", qty=1))
    fk_db.commit()
    e = _get(fk_db, "E")
    e.stock_unit_id = cai.id
    fk_db.commit()
    assert _get(fk_db, "E").unit == "Cái"


# ── NL thì loại 2 (A13) và chặn đổi tên NL ─────────────────────────────────────
def test_nl_group_forces_item_role_2_on_create_and_update(fk_db):
    add_group(fk_db, "NL", code="PLONL")
    add_group(fk_db, "Chai", code="PLO1")
    n = add_product(fk_db, "N", item_group=" nl ", item_role=4)
    assert n.item_role == 2
    c = add_product(fk_db, "C", item_group="Chai", item_role=1)
    assert c.item_role == 1
    c.item_group = "NL"
    fk_db.commit()
    assert _get(fk_db, "C").item_role == 2
    assert fk_db.query(Product).filter(Product.item_group == "NL", Product.item_role != 2).count() == 0


def test_nl_group_cannot_be_renamed_nor_other_renamed_to_nl(fk_db):
    nl = add_group(fk_db, "NL", code="PLONL")
    other = add_group(fk_db, "Chai", code="PLO1")
    nl.name = "Nguyên liệu"
    assert "phân loại NL" in _flush_400(fk_db)
    other = fk_db.get(ItemGroup, other.id)
    other.name = "nl"
    assert "phân loại NL" in _flush_400(fk_db)
    fk_db.get(ItemGroup, other.id).name = "Chai thủy tinh"   # đổi tên thường vẫn được
    fk_db.commit()


# ── Lan tên xuống mã (C6) ──────────────────────────────────────────────────────
def test_renaming_unit_and_group_propagates_to_products(fk_db):
    u = add_unit(fk_db, "Kg")
    g = add_group(fk_db, "Chai", code="PLO1")
    add_product(fk_db, "A", stock_unit_id=u.id, item_group_id=g.id)
    add_product(fk_db, "B", unit="Kg")
    add_product(fk_db, "OTHER", unit="Xyz")
    fk_db.get(Unit, u.id).name = "Ký"
    fk_db.get(ItemGroup, g.id).name = "Chai nhựa"
    fk_db.commit()
    assert (_get(fk_db, "A").unit, _get(fk_db, "A").item_group) == ("Ký", "Chai nhựa")
    assert _get(fk_db, "B").unit == "Ký"
    assert _get(fk_db, "OTHER").unit == "Xyz"
    assert fk_db.query(Product).filter(Product.stock_unit_id.isnot(None)).count() == 2


# ── search_text ────────────────────────────────────────────────────────────────
def test_search_text_rebuilt_when_a_source_column_changes(fk_db):
    p = add_product(fk_db, "NHG5036", name="Nhãn Hộp", hh_code="HH1")
    assert p.search_text == "nhg5036 nhan hop hh1"
    p.trade_name = "Dầu Gội Đặc Biệt"
    fk_db.commit()
    assert _get(fk_db, "NHG5036").search_text == "nhg5036 nhan hop dau goi dac biet hh1"
    p.specs = "không đổi chuỗi tìm"
    fk_db.commit()
    assert "khong doi" not in _get(fk_db, "NHG5036").search_text


# ── Thứ tự bộ nghe và nhật ký thay đổi (N1) ────────────────────────────────────
def test_sync_listener_registered_before_change_tracker():
    from app.core import change_tracker
    from app.modules.product import sync_rules
    funcs = list(Session.dispatch.before_flush._clslevel[Session])
    assert sync_rules._before_flush in funcs and change_tracker._before_flush in funcs
    assert funcs.index(sync_rules._before_flush) < funcs.index(change_tracker._before_flush)


def test_change_log_sees_columns_derived_by_sync(fk_db):
    u = add_unit(fk_db, "Kg")
    add_product(fk_db, "P")
    p = _get(fk_db, "P")
    with open_context(SOURCE_SCRIPT, user_id=1) as ctx:
        p.unit = "kg"                                        # chỉ gửi chữ; id do bộ đồng bộ suy ra
        fk_db.flush()
        fields = {c.field for c in ctx.changes if c.table_name == "tab_product"}
        fk_db.rollback()                                     # bỏ bộ đệm: không ghi nhật ký thật khi đóng ngữ cảnh
    assert {"unit", "stock_unit_id"} <= fields
    assert u.id


class _Counter:
    def __init__(self, db):
        self.sql: list[str] = []
        self.engine = db.get_bind()

    def __enter__(self):
        event.listen(self.engine, "before_cursor_execute", self._on)
        return self

    def __exit__(self, *exc):
        event.remove(self.engine, "before_cursor_execute", self._on)

    def _on(self, conn, cursor, statement, *a):
        self.sql.append(statement)

    def selects(self, table):
        return [s for s in self.sql if s.lstrip().upper().startswith("SELECT") and f"FROM {table}" in s]


def test_unrelated_flush_runs_no_sync_queries(db):
    with _Counter(db) as c:
        db.add(Warehouse(code="K9", name="Kho"))
        db.flush()
    assert [s for s in c.sql if s.lstrip().upper().startswith("SELECT")] == []


def test_batch_of_products_builds_lookup_once(fk_db):
    add_unit(fk_db, "Kg")
    add_group(fk_db, "Chai", code="PLO1")
    fk_db.info.pop("product_sync_lookup", None)
    with _Counter(fk_db) as c:
        for i in range(50):
            fk_db.add(Product(code=f"B{i:02d}", name="x", unit="kg", item_group="chai"))
            fk_db.flush()                                    # nhập Excel flush từng dòng
    assert len(c.selects("tab_unit")) == 1 and len(c.selects("tab_item_group")) == 1
    assert fk_db.query(Product).filter(Product.stock_unit_id.isnot(None), Product.item_group_id.isnot(None)).count() == 50


def test_excel_batch_builds_lookup_once_despite_row_savepoints(fk_db):
    """Rà mã 3.2: mỗi dòng Excel bọc `begin_nested()`; nhả savepoint không được làm rơi bảng tra (20 dòng, 1 lần dựng)."""
    savepoint_that(fk_db)
    add_unit(fk_db, "Kg")
    fk_db.info.pop("product_sync_lookup", None)
    rows = [{"code": f"EX{i:02d}", "name": "Mã Excel", "unit": "Kg"} for i in range(20)]
    with _Counter(fk_db) as c:
        b, _ = _run(fk_db, _product_wb(rows))
    assert b.created_count == 20
    assert len(c.selects("tab_unit")) == 1, len(c.selects("tab_unit"))
    assert fk_db.query(Product).filter(Product.code.like("EX%"), Product.stock_unit_id.isnot(None)).count() == 20


def test_lookup_cache_dropped_on_rolled_back_savepoint_and_on_root_end(fk_db):
    add_unit(fk_db, "Kg")
    fk_db.add(Product(code="Q1", name="x", unit="kg"))
    fk_db.flush()
    assert "product_sync_lookup" in fk_db.info
    sp = fk_db.begin_nested()
    sp.commit()
    assert "product_sync_lookup" in fk_db.info                # nhả savepoint: giữ
    sp = fk_db.begin_nested()
    sp.rollback()
    assert "product_sync_lookup" not in fk_db.info            # lùi savepoint: bỏ cho chắc
    fk_db.add(Product(code="Q2", name="x", unit="kg"))
    fk_db.flush()
    assert "product_sync_lookup" in fk_db.info
    fk_db.rollback()
    assert "product_sync_lookup" not in fk_db.info            # giao dịch gốc kết thúc: bỏ


def test_lookup_cache_dropped_on_commit(fk_db):
    add_unit(fk_db, "Kg")
    add_product(fk_db, "P", unit="kg")
    assert "product_sync_lookup" not in fk_db.info           # commit đã bỏ bảng tra
    fk_db.add(Product(code="Q", name="x", unit="kg"))
    fk_db.flush()
    assert "product_sync_lookup" in fk_db.info
    fk_db.commit()
    assert "product_sync_lookup" not in fk_db.info


# ── Hàm tự tạo mã tối thiểu từ đơn nhập (đường 4) ──────────────────────────────
def test_minimal_product_from_order_import_gets_ids(fk_db):
    g = add_group(fk_db, "Thùng", code="PLO2")
    u = add_unit(fk_db, "Cái")
    fk_db.add(Product(code="AUTO1", name="AUTO1", item_group="Thùng", unit="Cái", is_active=True, created_by=1, updated_by=1))
    fk_db.flush()
    got = fk_db.query(Product).filter_by(code="AUTO1").one()
    assert (got.item_group_id, got.stock_unit_id) == (g.id, u.id)


# ── Nhập Excel danh mục: lỗi từng dòng (B2) ────────────────────────────────────
def _product_wb(rows):
    adapter = catalog_import.ADAPTERS[ImportModule.PRODUCT]
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = adapter["sheet"]
    for i, f in enumerate(adapter["fields"], start=1):
        ws.cell(row=1, column=i, value=f["header"])
    for ri, row in enumerate(rows, start=2):
        for i, f in enumerate(adapter["fields"], start=1):
            if f["attr"] in row:
                ws.cell(row=ri, column=i, value=row[f["attr"]])
    return wb


def _run(db, wb, module=ImportModule.PRODUCT, apply=True):
    b = ImportBatch(module=module, mode=ImportMode.APPLY if apply else ImportMode.DRY_RUN, filename="t.xlsx", file_id=0,
                    status=ImportStatus.QUEUED, created_by=1, updated_by=1)
    db.add(b)
    db.commit()
    catalog_import.run(db, b, wb, apply=apply)
    db.refresh(b)
    logs = db.query(ImportLog).filter(ImportLog.batch_id == b.id).all()
    return b, logs


def _excel_fixture(db):
    kg, cai = add_unit(db, "Kg"), add_unit(db, "Cái")
    add_product(db, "THI0002", name="Thùng", stock_unit_id=kg.id)
    db.add(Inventory(product_code="THI0002", warehouse_code="K1", qty=3))
    add_product(db, "SAFE1", name="An toàn")
    db.commit()
    return [
        {"code": "SAFE1", "name": "An toàn đổi tên", "unit": "Cái"},
        {"code": "THI0002", "name": "Thùng", "unit": "Cái"},          # đổi đơn vị tồn của mã có tồn (mã viết thường: ca M)
        {"code": "NEW1", "name": "Mới", "unit": "Kg"},
        {"code": "SAFE1", "name": "An toàn", "unit": "Kg"},
    ]


@pytest.mark.parametrize("apply", [True, False])
def test_excel_row_rejected_by_sync_does_not_fail_batch(fk_db, apply):
    savepoint_that(fk_db)                                     # không có thì RELEASE savepoint COMMIT luôn: lượt xem trước rò, bài xanh giả
    rows = _excel_fixture(fk_db)[:3]
    b, logs = _run(fk_db, _product_wb(rows), apply=apply)
    assert b.status == ImportStatus.DONE                      # lô không FAILED, kể cả lượt xem trước
    rejected = [lg for lg in logs if lg.category == "sync_rejected"]
    assert len(rejected) == 1 and "THI0002".lower() in rejected[0].message.lower() and rejected[0].level == LogLevel.ERROR
    assert b.skipped_count == 1 and b.created_count == 1 and b.updated_count == 1
    if apply:
        assert _get(fk_db, "SAFE1").name == "An toàn đổi tên" and _get(fk_db, "NEW1").unit == "Kg"
        assert _get(fk_db, "THI0002").unit == "Kg"            # dòng bị từ chối không ghi gì
    else:
        assert fk_db.query(Product).filter_by(code="NEW1").count() == 0
        assert _get(fk_db, "SAFE1").name == "An toàn"         # dòng SỬA hợp lệ của lượt xem trước cũng không ghi
        assert _get(fk_db, "THI0002").unit == "Kg"


def test_excel_update_never_rewrites_dedupe_key(fk_db):
    add_product(fk_db, "THI0002", name="Thùng")
    # Trên SQLite so chữ phân biệt hoa thường nên dòng `thi0002` đi nhánh TẠO; kiểm trực tiếp: nhánh sửa bỏ khóa `code`.
    b, _ = _run(fk_db, _product_wb([{"code": "THI0002", "name": "Thùng mới"}]))
    got = _get(fk_db, "THI0002")
    assert got.name == "Thùng mới" and b.updated_count == 1
    change = fk_db.query(__import__("app.modules.import_tool.model", fromlist=["ImportChange"]).ImportChange).filter_by(batch_id=b.id).one()
    assert "code" not in __import__("json").loads(change.snapshot)["cols"]


def test_excel_unit_rules_and_nl_group_rename_are_row_errors(fk_db):
    kg = add_unit(fk_db, "Kg")
    add_unit(fk_db, "Cái", "CAI")
    nl = add_group(fk_db, "NL", code="PLONL")
    wb = openpyxl.Workbook()
    ws = wb.active
    adapter = catalog_import.ADAPTERS[ImportModule.UNIT]
    ws.title = adapter["sheet"]
    for i, f in enumerate(adapter["fields"], start=1):
        ws.cell(row=1, column=i, value=f["header"])
    for ri, (code, name) in enumerate([(kg.code, "Cái"), ("NEWU", "kg"), ("OKU", "Mét")], start=2):
        ws.cell(row=ri, column=1, value=code)
        ws.cell(row=ri, column=2, value=name)
    b, logs = _run(fk_db, wb, ImportModule.UNIT)
    assert b.status == ImportStatus.DONE
    assert len([lg for lg in logs if lg.category == "rule_rejected"]) == 2     # đổi tên thành tên đã có; tên trùng khóa so
    assert b.created_count == 1 and {u.name for u in fk_db.query(Unit).all()} == {"Kg", "Cái", "Mét"}

    gwb = openpyxl.Workbook()
    gws = gwb.active
    gad = catalog_import.ADAPTERS[ImportModule.ITEM_GROUP]
    gws.title = gad["sheet"]
    for i, f in enumerate(gad["fields"], start=1):
        gws.cell(row=1, column=i, value=f["header"])
    gws.cell(row=2, column=1, value=nl.code)
    gws.cell(row=2, column=2, value="Nguyên liệu")
    b2, logs2 = _run(fk_db, gwb, ImportModule.ITEM_GROUP)
    assert [lg.category for lg in logs2 if lg.level == LogLevel.ERROR] == ["rule_rejected"]
    assert fk_db.get(ItemGroup, nl.id).name == "NL"
