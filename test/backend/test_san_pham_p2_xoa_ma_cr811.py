"""duoc-CR-811 P2 phần Sản phẩm, đợt B: xóa mã xóa luôn giá trị thuộc tính ở CẢ NĂM ĐƯỜNG (C1 phần thuộc tính) và lệnh soát mồ côi (C26) — (S)."""
import pytest
from sqlalchemy import text

from app.modules.audit.model import AuditLog
from app.modules.import_tool import service as import_service
from app.modules.product.model import Product
from app.modules.product_attribute.model import AttributeValue
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401
from scripts.scan_orphan_attribute_values import scan
from test_san_pham_p1_dong_bo_cot_cr809 import _run
from test_san_pham_p1_xoa_va_trang_thai_cr809 import _client, _csv, _link, _use, _wb
from test_san_pham_p2_tu_dien_cr811 import _attr


def _give(db, pid, attr, n=1):
    db.add(AttributeValue(source_type=1, source_id=pid, attribute_id=attr.id, value_text=f"v{n}"))
    db.commit()


def _vals(db, pid=None, source_type=1):
    q = db.query(AttributeValue).filter_by(source_type=source_type)
    return (q.filter_by(source_id=pid) if pid is not None else q).count()


@pytest.fixture
def attr(fk_db):
    return _attr(fk_db, "Ghi chú", 1, code="ghi_chu")


def test_delete_button_removes_values(fk_db, world, client_as, attr):  # noqa: F811
    c = _client(world, client_as)
    p, keep = add_product(fk_db, "V1"), add_product(fk_db, "V2")
    _give(fk_db, p.id, attr)
    _give(fk_db, keep.id, attr)
    assert c.delete(f"/api/products/{p.id}").status_code == 200
    assert _vals(fk_db, p.id) == 0 and _vals(fk_db, keep.id) == 1                # chỉ giá trị của mã bị xóa
    # nguồn khác (thương hiệu, nguồn 2) trùng số id không bị đụng
    fk_db.add(AttributeValue(source_type=2, source_id=keep.id, attribute_id=attr.id, value_text="x"))
    fk_db.commit()
    assert c.delete(f"/api/products/{keep.id}").status_code == 200
    assert _vals(fk_db, source_type=2) == 1 and _vals(fk_db, source_type=1) == 0


def test_delete_blocked_by_document_keeps_values(fk_db, world, client_as, attr):  # noqa: F811
    c = _client(world, client_as)
    p = add_product(fk_db, "VUSED")
    _give(fk_db, p.id, attr)
    _use(fk_db, "VUSED")
    res = c.delete(f"/api/products/{p.id}")
    assert res.status_code == 400 and "đang được dùng" in res.json()["error"]["message"]
    assert fk_db.query(Product).filter_by(code="VUSED").count() == 1 and _vals(fk_db, p.id) == 1


def test_bulk_delete_removes_values_and_is_all_or_nothing(fk_db, world, client_as, attr):  # noqa: F811
    c = _client(world, client_as)
    a, b, used = add_product(fk_db, "BA"), add_product(fk_db, "BB"), add_product(fk_db, "BUSED")
    for p in (a, b, used):
        _give(fk_db, p.id, attr)
    _use(fk_db, "BUSED")
    assert c.delete(f"/api/products?ids={a.id},{used.id}").status_code == 400
    assert _vals(fk_db, a.id) == 1                                                # từ chối cả lô: giá trị còn nguyên
    assert c.delete(f"/api/products?ids={a.id},{b.id}").status_code == 200
    assert _vals(fk_db, a.id) == 0 and _vals(fk_db, b.id) == 0 and _vals(fk_db, used.id) == 1


def test_csv_delete_row_removes_values_or_keeps_them_for_used_code(fk_db, world, client_as, attr):  # noqa: F811
    c = _client(world, client_as, ("read", "create", "write", "delete", "import"))
    free, used = add_product(fk_db, "CFREE"), add_product(fk_db, "CUSED")
    free_id, used_id = free.id, used.id
    _give(fk_db, free_id, attr)
    _give(fk_db, used_id, attr)
    _use(fk_db, "CUSED")
    assert _csv(c, "Mã VTBB/NL,Tên VTBB/NL,Hành động\nCFREE,Tự do,xóa\nCUSED,Đã dùng,xóa\n").status_code == 200
    assert _vals(fk_db, free_id) == 0 and _vals(fk_db, used_id) == 1             # mã có chứng từ chỉ ngưng dùng, giá trị còn


def test_excel_delete_row_removes_values(fk_db, attr):
    free, used = add_product(fk_db, "XFREE"), add_product(fk_db, "XUSED")
    free_id, used_id = free.id, used.id
    _give(fk_db, free_id, attr)
    _give(fk_db, used_id, attr)
    _use(fk_db, "XUSED")
    _run(fk_db, _wb([{"code": "XFREE"}, {"code": "XUSED"}], delete=True))
    assert _vals(fk_db, free_id) == 0 and _vals(fk_db, used_id) == 1


def test_revert_batch_removes_values_of_codes_it_created(fk_db, attr):
    b, _ = _run(fk_db, _wb([{"code": "RNEW", "name": "Mới do lô"}]))
    created = fk_db.query(Product).filter_by(code="RNEW").one()
    cid = created.id
    _give(fk_db, cid, attr)
    _link(fk_db, cid)
    assert import_service.revert_batch(fk_db, b, 1)["ok"] is True
    assert fk_db.query(Product).filter_by(code="RNEW").count() == 0 and _vals(fk_db, cid) == 0


def test_revert_refused_keeps_values(fk_db, attr):
    b, _ = _run(fk_db, _wb([{"code": "RA", "name": "A"}, {"code": "RB", "name": "B"}]))
    ra = fk_db.query(Product).filter_by(code="RA").one().id
    _give(fk_db, ra, attr)
    _use(fk_db, "RB")
    assert import_service.revert_batch(fk_db, b, 1)["ok"] is False
    assert _vals(fk_db, ra) == 1


def test_delete_with_several_values_removes_all_and_logs_the_code(fk_db, world, client_as, attr):  # noqa: F811
    """Xóa qua vòng ORM (không `query.delete()`) để bộ theo dõi thay đổi thấy từng dòng giá trị khi có ngữ cảnh yêu cầu."""
    c = _client(world, client_as)
    p = add_product(fk_db, "LOG1")
    for i, name in enumerate(("Ghi chú", "Màu", "Cổ")):
        _give(fk_db, p.id, attr if i == 0 else _attr(fk_db, name, 1, code=f"c{i}"), i)
    assert c.delete(f"/api/products/{p.id}").status_code == 200
    assert fk_db.query(AuditLog).filter_by(entity="product", entity_id=p.id, action="delete").count() == 1
    assert _vals(fk_db, p.id) == 0


# ── Lệnh soát mồ côi (C26) ───────────────────────────────────────────────────────
def test_scan_counts_deletes_only_orphans_and_is_clean_after(fk_db, attr):
    alive = add_product(fk_db, "ALIVE")
    _give(fk_db, alive.id, attr)
    assert scan(fk_db) == 0                                                        # sạch
    for ghost in (990001, 990002):                                                 # ghi thẳng SQL: mã không còn
        fk_db.execute(text("INSERT INTO tab_attribute_value (source_type, source_id, attribute_id, value_text, value_option_id, created_by, updated_by) "
                           "VALUES (1, :s, :a, 'ma', 0, 0, 0)"), {"s": ghost, "a": attr.id})
    fk_db.execute(text("INSERT INTO tab_attribute_value (source_type, source_id, attribute_id, value_text, value_option_id, created_by, updated_by) "
                       "VALUES (2, 990003, :a, 'nguồn khác', 0, 0, 0)"), {"a": attr.id})   # nguồn khác: không phải việc của lệnh này
    fk_db.commit()
    assert scan(fk_db) == 2                                                        # chỉ đếm: không đổi gì
    assert fk_db.query(AttributeValue).count() == 4
    assert scan(fk_db, delete_rows=True) == 2
    assert fk_db.query(AttributeValue).count() == 2 and _vals(fk_db, alive.id) == 1 and _vals(fk_db, source_type=2) == 1
    assert scan(fk_db) == 0                                                        # chạy lại sạch
