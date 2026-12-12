"""duoc-CR-815 — chặn xóa mã, nhà cung cấp, đơn vị đang có cặp mã (C1, E8 phần cặp mã) và chặn đổi đơn vị tồn của mã còn cặp."""
import openpyxl
import pytest
from fastapi import HTTPException

from app.core import reference_guard
from app.modules.catalog import unit_rules
from app.modules.import_tool import catalog_import, service as import_service
from app.modules.import_tool.model import ImportModule, ImportStatus
from app.modules.inventory.model import Inventory
from app.modules.product import service as product_service
from app.modules.product.model import Product
from app.modules.product_supplier_code import write_service as ws
from app.modules.supplier import service as supplier_service
from app.modules.supplier.model import Supplier
from hdld_factory import client_as  # noqa: F401
from san_pham_p5_factory_cr815 import PENDING, USER, add_pair, fk_db, make_world  # noqa: F401
from test_san_pham_p1_dong_bo_cot_cr809 import _run
from test_san_pham_p1_xoa_va_trang_thai_cr809 import _wb as product_wb

FULL = ("read", "create", "write", "delete", "import")


@pytest.fixture
def w(fk_db):
    return make_world(fk_db)


def blocked(fn, *a, **kw) -> str:
    with pytest.raises(HTTPException) as err:
        fn(*a, **kw)
    assert err.value.status_code == 400, err.value.detail
    return str(err.value.detail)


def supplier_wb(rows, delete=True):
    adapter = catalog_import.ADAPTERS[ImportModule.SUPPLIER]
    wb = openpyxl.Workbook()
    ws_ = wb.active
    ws_.title = adapter["sheet"]
    fields = adapter["fields"]
    for i, f in enumerate(fields, start=1):
        ws_.cell(row=1, column=i, value=f["header"])
    ws_.cell(row=1, column=len(fields) + 1, value="Hành động")
    for ri, row in enumerate(rows, start=2):
        for i, f in enumerate(fields, start=1):
            if f["attr"] in row:
                ws_.cell(row=ri, column=i, value=row[f["attr"]])
        if delete:
            ws_.cell(row=ri, column=len(fields) + 1, value=catalog_import.DELETE_SENTINEL)
    return wb


# ── Mã (C1): mọi trạng thái của cặp đều chặn, câu báo nói *cặp mã nhà cung cấp* ─────────────────
@pytest.mark.parametrize("state", ["pending", "approved", "stopped"])
def test_product_with_pair_in_any_state_cannot_be_deleted_five_paths(w, client_as, world, state):  # noqa: F811
    db, p, s = w.db, w.p, w.s
    pair = add_pair(db, p.cht, s.a, "A-001", approve=state != "pending")
    if state == "stopped":
        ws.stop_pair(db, pair.id, USER)
    code, pid = p.cht.code, p.cht.id
    assert dict(product_service.count_references(db, code)) == {"cặp mã nhà cung cấp": 1}
    assert "cặp mã nhà cung cấp" in blocked(product_service.ensure_deletable, db, p.cht)
    world.grant("a1", "product", "all", actions=FULL)
    c = client_as(world.actor("a1"))
    res = c.delete(f"/api/products/{pid}")                                           # (1) nút xóa
    assert res.status_code == 400 and "cặp mã nhà cung cấp" in res.json()["error"]["message"]
    assert c.delete(f"/api/products?ids={pid}").status_code == 400                    # (2) xóa nhiều
    res = c.post("/api/products/import/csv", files={"file": ("p.csv", f"Mã VTBB/NL,Tên VTBB/NL,Hành động\n{code},x,xóa\n".encode(), "text/csv")})
    assert res.status_code == 200 and db.query(Product).filter_by(code=code).one().biz_status == 3     # (3) CSV: hạ xuống ngưng, không xóa
    b, logs = _run(db, product_wb([{"code": code}], delete=True))                    # (4) Excel xóa dòng
    assert b.deleted_count == 0 and any(lg.category == "delete_blocked" and "cặp mã nhà cung cấp" in lg.message for lg in logs)
    created, _ = _run(db, product_wb([{"code": "P5NEW", "name": "Mới do lô"}]))      # (5) hoàn tác lô: mã do lô tạo nay có cặp
    new = db.query(Product).filter_by(code="P5NEW").one()
    add_pair(db, new, s.a, "N-9")
    res = import_service.revert_batch(db, created, 1)
    assert res["ok"] is False and any(x.startswith("P5NEW:") and "cặp mã nhà cung cấp" in x for x in res["problems"])
    ws.delete_pair(db, db.query(type(pair)).filter_by(product_id=pid).one().id, USER)     # xóa cặp rồi xóa mã: được
    product_service.delete_product(db, pid, USER)
    assert db.query(Product).filter_by(code=code).count() == 0


# ── Nhà cung cấp (E8) ───────────────────────────────────────────────────────────
def test_supplier_with_pair_cannot_be_deleted_button_bulk_csv_excel_revert(w, client_as, world):  # noqa: F811,F841
    db, p, s = w.db, w.p, w.s
    add_pair(db, p.cht, s.b, "B-1")
    code, sid = s.b.code, s.b.id
    assert dict(supplier_service.count_references(db, code)) == {"cặp mã nhà cung cấp": 1}
    world.grant("a1", "supplier", "all", actions=FULL)
    c = client_as(world.actor("a1"))
    res = c.delete(f"/api/suppliers/{sid}")
    assert res.status_code == 400 and "cặp mã nhà cung cấp" in res.json()["error"]["message"]
    assert c.delete(f"/api/suppliers?ids={sid}").status_code == 400
    csv_res = c.post("/api/suppliers/import/csv", files={"file": ("s.csv", f"Mã,Tên,Hành động\n{code},x,xóa\n".encode(), "text/csv")})
    assert csv_res.status_code == 200, csv_res.text
    kept = db.query(Supplier).filter_by(code=code).one()                              # (CSV) không xóa, hạ xuống ngưng dùng
    assert kept.is_active is False
    kept.is_active = True
    db.commit()
    b, logs = _run(db, supplier_wb([{"code": code}]), module=ImportModule.SUPPLIER)
    assert b.deleted_count == 0 and any(lg.category == "delete_blocked" and "cặp mã nhà cung cấp" in lg.message for lg in logs)
    assert db.query(Supplier).filter_by(code=code).count() == 1
    created, _ = _run(db, supplier_wb([{"code": "NCC-P5", "name": "NCC lô (giả)"}], delete=False), module=ImportModule.SUPPLIER)
    new = db.query(Supplier).filter_by(code="NCC-P5").one()
    add_pair(db, p.nap, new, "Z-1")
    res = import_service.revert_batch(db, created, 1)
    assert res["ok"] is False and any(x.startswith("NCC-P5:") for x in res["problems"])


def test_excel_delete_row_of_supplier_with_purchase_order_is_blocked_too(w):
    """Quyết 15 (đổi hành vi cũ): dòng xóa Excel đi qua bộ đếm; nhà cung cấp còn đơn mua hàng (trỏ bằng chữ) không bị xóa lọt."""
    from app.modules.purchase_order.model import PurchaseOrder
    db = w.db
    free = Supplier(code="NCC-FREE", name="Tự do (giả)")
    db.add(free)
    used = Supplier(code="NCC-USED", name="Đã dùng (giả)")
    db.add(used)
    db.commit()
    db.add(PurchaseOrder(code="PO-9", supplier_code="NCC-USED"))
    db.commit()
    b, logs = _run(db, supplier_wb([{"code": "NCC-FREE"}, {"code": "NCC-USED"}]), module=ImportModule.SUPPLIER)
    assert b.status == ImportStatus.DONE and b.deleted_count == 1
    assert db.query(Supplier).filter_by(code="NCC-USED").count() == 1 and db.query(Supplier).filter_by(code="NCC-FREE").count() == 0


# ── Đơn vị ──────────────────────────────────────────────────────────────────────
def test_unit_used_as_supplier_unit_is_protected_and_factor_locked(w):
    db, u = w.db, w.u
    add_pair(db, w.p.nlt, w.s.a, "G", supplier_unit_id=u.gram.id)
    refs = dict(reference_guard.count_references(db, "unit", u.gram))
    assert refs.get("cặp mã nhà cung cấp") == 1
    msg = unit_rules.check_unit_change(db, u.gram, {"name": "Gram", "category": 2, "factor_to_base": 2, "is_base": True})
    assert msg                                                                         # hệ số đơn vị đã dùng bị khóa
    assert dict(reference_guard.count_references(db, "unit", u.lit)) == {}


# ── Chặn đổi đơn vị tồn (quyết 13) ──────────────────────────────────────────────
def test_stock_unit_change_blocked_while_open_pair_then_allowed_when_all_stopped(w):
    db, p, u = w.db, w.p, w.u
    pair = add_pair(db, p.cht, w.s.a, "A")
    p.cht.stock_unit_id, p.cht.unit = u.thung.id, "Thùng"
    msg = blocked(db.commit)
    assert "cặp mã nhà cung cấp" in msg and "CHT9001" in msg
    db.rollback()
    assert db.query(Product).filter_by(code="CHT9001").one().stock_unit_id == u.cai.id
    ws.stop_pair(db, pair.id, USER)
    p.cht.stock_unit_id, p.cht.unit = u.thung.id, "Thùng"
    db.commit()
    assert db.query(Product).filter_by(code="CHT9001").one().stock_unit_id == u.thung.id


def test_empty_to_unit_always_allowed_with_pair(w):
    db, p, u = w.db, w.p, w.u
    add_pair(db, p.vtk, w.s.a, "V")
    p.vtk.stock_unit_id, p.vtk.unit = u.kg.id, "Kg"
    db.commit()
    assert db.query(Product).filter_by(code="VTK9001").one().stock_unit_id == u.kg.id


def test_excel_unit_change_of_code_with_pair_fails_that_row_only(w):
    db, p, u = w.db, w.p, w.u
    add_pair(db, p.cht, w.s.a, "A")
    b, logs = _run(db, product_wb([{"code": "CHT9001", "name": "x", "unit": "Thùng"}, {"code": "NAP9001", "name": "đổi tên", "unit": "Cái"}]))
    assert db.query(Product).filter_by(code="CHT9001").one().stock_unit_id == u.cai.id
    assert db.query(Product).filter_by(code="NAP9001").one().name == "đổi tên"
    assert any("cặp mã nhà cung cấp" in lg.message for lg in logs)


def test_patch_unit_change_via_api_is_400(w, client_as, world):  # noqa: F811
    db, p, u = w.db, w.p, w.u
    add_pair(db, p.cht, w.s.a, "A")
    world.grant("a1", "product", "all", actions=FULL)
    c = client_as(world.actor("a1"))
    res = c.patch(f"/api/products/{p.cht.id}", json={"stock_unit_id": u.thung.id})
    assert res.status_code == 400 and "cặp mã nhà cung cấp" in res.json()["error"]["message"]
