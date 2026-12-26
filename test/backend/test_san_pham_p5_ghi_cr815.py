"""duoc-CR-815 — luật ghi cặp mã nhà cung cấp: thêm, sửa, hệ số, mặc định, ngưng, mở lại, xóa, nhật ký (C22)."""
from decimal import Decimal

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from app.modules.audit.model import AuditLog
from app.modules.product_supplier_code import approve_service as ap
from app.modules.product_supplier_code import write_rules as wr
from app.modules.product_supplier_code import write_service as ws
from app.modules.product_supplier_code.model import ProductSupplierCode as Pair
from san_pham_p5_factory_cr815 import APPROVED, PENDING, STOPPED, USER, add_pair, fk_db, make_world, raw_pair  # noqa: F401


@pytest.fixture
def w(fk_db):
    return make_world(fk_db)


def fails(fn, *a, status=400, **kw) -> str:
    with pytest.raises(HTTPException) as err:
        fn(*a, **kw)
    assert err.value.status_code == status, err.value.detail
    return str(err.value.detail)


def body(w, code="A-001", **over):
    return {"product_id": w.p.cht.id, "supplier_id": w.s.a.id, "supplier_item_code": code, **over}


def audit(db, product_id):
    return db.query(AuditLog).filter_by(entity="product", entity_id=product_id, action="product_supplier_code").all()


# ── Thêm, mặc định, trùng ───────────────────────────────────────────────────────
def test_first_pair_of_set_is_default_second_is_not_other_condition_has_own(w):
    first = ws.create_pair(w.db, body(w, "A-001"), USER).pair
    second = ws.create_pair(w.db, body(w, "A-002"), USER).pair
    other = ws.create_pair(w.db, body(w, "A-001-L", stock_condition=2), USER).pair
    assert (first.is_default, second.is_default, other.is_default) == (True, False, True)
    assert first.status == PENDING and first.conversion_factor == Decimal(1)


@pytest.mark.parametrize("dup", ["A-001", "a-001", " A-001 ", "Á-001", "A​-001", "Ａ-００１"])
def test_duplicate_after_normalizing_is_400(w, dup):
    ws.create_pair(w.db, body(w, "A-001"), USER)
    assert "đã có" in fails(ws.create_pair, w.db, body(w, dup), USER)


def test_d_and_d_stroke_are_two_codes(w):
    ws.create_pair(w.db, body(w, "D-1"), USER)
    ws.create_pair(w.db, body(w, "Đ-1"), USER)


@pytest.mark.parametrize("code", ["", "   ", "\u200b"])
def test_blank_supplier_code_is_refused_on_create_and_on_clearing(w, code):
    """duoc-CR-914 (L6): gồm cả mã chỉ có ký tự vô hình; thiếu hẳn khóa cũng bị chặn."""
    assert "không được để trống" in fails(ws.create_pair, w.db, body(w, code), USER)
    no_key = body(w)
    del no_key["supplier_item_code"]
    assert "không được để trống" in fails(ws.create_pair, w.db, no_key, USER)
    pid = ws.create_pair(w.db, body(w), USER).pair.id
    assert "không được để trống" in fails(ws.update_pair, w.db, pid, {"supplier_item_code": code}, USER)


def test_old_pair_without_code_can_still_edit_other_fields(w):
    row = Pair(product_id=w.p.cht.id, supplier_id=w.s.a.id, supplier_item_code="", status=int(PENDING), stock_condition=1)
    w.db.add(row)
    w.db.commit()
    done = ws.update_pair(w.db, row.id, {"supplier_item_code": "", "note": "đợi họ gửi mã"}, USER)
    assert done.pair.note == "đợi họ gửi mã"
    assert ws.update_pair(w.db, row.id, {"supplier_item_code": "A-9"}, USER).pair.supplier_item_code == "A-9"


def test_create_validation(w):
    fails(ws.create_pair, w.db, body(w, stock_condition=4), USER)
    fails(ws.create_pair, w.db, body(w, stock_condition=0), USER)
    fails(ws.create_pair, w.db, {**body(w), "product_id": w.p.old.id}, USER)                 # mã ngưng
    fails(ws.create_pair, w.db, {**body(w), "supplier_id": w.s.off.id}, USER)                # nhà cung cấp ngưng
    fails(ws.create_pair, w.db, {**body(w), "product_id": 99999}, USER)
    fails(ws.create_pair, w.db, body(w, supplier_unit_id=99999), USER)
    fails(ws.create_pair, w.db, body(w, status=2), USER)                                      # không nhận trạng thái
    fails(ws.create_pair, w.db, body(w, is_default=True), USER)
    fails(ws.create_pair, w.db, {"supplier_id": w.s.a.id}, USER)
    fails(ws.create_pair, w.db, body(w, "x" * 101), USER)
    fails(ws.create_pair, w.db, body(w, note="n" * 501), USER)
    assert w.db.query(Pair).count() == 0


def test_processor_flag_not_required(w):
    assert w.s.a.is_processor is False
    assert ws.create_pair(w.db, body(w), USER).pair.id


# ── Hệ số (quyết 12) ────────────────────────────────────────────────────────────
def test_auto_factor_same_physical_group_and_warning_when_differs(w):
    nl = {"product_id": w.p.nlt.id, "supplier_id": w.s.a.id}                 # đơn vị tồn Kg
    r = ws.create_pair(w.db, {**nl, "supplier_item_code": "G", "supplier_unit_id": w.u.gram.id}, USER)
    assert r.pair.conversion_factor == Decimal("0.001") and r.warnings == []
    r = ws.create_pair(w.db, {**nl, "supplier_item_code": "T", "supplier_unit_id": w.u.tan.id}, USER)
    assert r.pair.conversion_factor == Decimal(1000)
    r = ws.create_pair(w.db, {**nl, "supplier_item_code": "T2", "supplier_unit_id": w.u.tan.id, "conversion_factor": "999"}, USER)
    assert r.pair.conversion_factor == Decimal(999) and [x["code"] for x in r.warnings] == ["factor_differs_from_units"]
    same = ws.create_pair(w.db, {**nl, "supplier_item_code": "K", "supplier_unit_id": w.u.kg.id}, USER)
    assert same.pair.conversion_factor == Decimal(1)


def test_count_group_not_auto_and_no_stock_unit_warns(w):
    r = ws.create_pair(w.db, body(w, supplier_unit_id=w.u.thung.id, conversion_factor="24"), USER)
    assert r.pair.conversion_factor == Decimal(24) and r.warnings == []
    r = ws.create_pair(w.db, {"product_id": w.p.vtk.id, "supplier_id": w.s.a.id, "supplier_item_code": "V"}, USER)
    assert [x["code"] for x in r.warnings] == ["product_no_stock_unit"]


def test_auto_factor_rounds_to_zero_is_400(w):
    huge = w.u.gram.__class__(code="Cự", name="Cự", is_active=True, category=2, factor_to_base=10 ** 9)
    w.db.add(huge)
    w.db.commit()
    w.p.nlt.stock_unit_id = huge.id
    w.db.commit()
    assert "chọn đơn vị khác" in fails(ws.create_pair, w.db, {"product_id": w.p.nlt.id, "supplier_id": w.s.a.id,
                                                                "supplier_item_code": "A-1", "supplier_unit_id": w.u.gram.id}, USER)


@pytest.mark.parametrize("bad", [0, -1, "0.0000001", "NaN", "Infinity", "1000000000000", "abc", True])
def test_factor_range_400(w, bad):
    fails(ws.create_pair, w.db, body(w, conversion_factor=bad), USER)


def test_factor_max_value_ok(w):
    """Ở SQLite `Numeric` đi qua float nên số lưu bị làm tròn; ở đây chỉ chứng minh giá trị lớn nhất của cột được nhận."""
    assert ws.create_pair(w.db, body(w, conversion_factor="999999999999.999999"), USER).pair.id


# ── Sửa ─────────────────────────────────────────────────────────────────────────
def test_edit_key_field_of_approved_pair_returns_to_pending_other_fields_keep(w):
    pair = add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    pid = pair.id
    r = ws.update_pair(w.db, pid, {"supplier_item_name": "Tên họ", "note": "ghi"}, USER)
    assert r.pair.status == APPROVED and r.pair.approved_by == USER
    for change in ({"supplier_item_code": "A-009"}, {"conversion_factor": "2"}, {"supplier_unit_id": w.u.thung.id}):
        again = add_pair(w.db, w.p.nap, w.s.b, "N-1", approve=True)
        r = ws.update_pair(w.db, again.id, change, USER)
        assert r.pair.status == PENDING and r.pair.approved_at is None and r.pair.approved_by is None and "chờ duyệt" in r.message
        w.db.delete(r.pair)
        w.db.commit()


def test_edit_same_values_writes_nothing_and_logs_nothing(w):
    pair = add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    pid, product_id = pair.id, pair.product_id
    before = len(audit(w.db, product_id))
    r = ws.update_pair(w.db, pid, {"supplier_item_code": "A-001", "conversion_factor": "1", "note": ""}, USER)
    assert r.changed is False and len(audit(w.db, product_id)) == before and r.pair.status == APPROVED


def test_edit_code_duplicate_and_unknown_fields(w):
    add_pair(w.db, w.p.cht, w.s.a, "A-001")
    two = add_pair(w.db, w.p.cht, w.s.a, "A-002")
    assert "đã có" in fails(ws.update_pair, w.db, two.id, {"supplier_item_code": "a-001"}, USER)
    for key in ("product_id", "supplier_id", "stock_condition", "status", "is_default"):
        fails(ws.update_pair, w.db, two.id, {key: 1}, USER)
    fails(ws.update_pair, w.db, 99999, {"note": "x"}, USER, status=404)


def test_old_pair_of_now_stopped_product_still_saves_with_warning(w):
    pair = add_pair(w.db, w.p.nap, w.s.a, "N-1")
    w.p.nap.is_active = False
    w.db.commit()
    r = ws.update_pair(w.db, pair.id, {"note": "ghi chú"}, USER)
    assert r.pair.note == "ghi chú" and "product_stopped" in [x["code"] for x in r.warnings]


def test_edit_unit_recomputes_factor_when_not_sent(w):
    pair = add_pair(w.db, w.p.nlt, w.s.a, "G")
    r = ws.update_pair(w.db, pair.id, {"supplier_unit_id": w.u.gram.id}, USER)
    assert r.pair.conversion_factor == Decimal("0.001")


# ── Mặc định, ngưng, mở lại, xóa ────────────────────────────────────────────────
def test_set_default_moves_flag_even_when_new_pair_has_smaller_id(w):
    low = raw_pair(w.db, w.p.cht, w.s.a, "L", status=PENDING, is_default=False)
    high = raw_pair(w.db, w.p.cht, w.s.a, "H", status=PENDING, is_default=True)
    ws.set_default(w.db, low.id, USER)
    w.db.refresh(high)
    assert low.is_default and not high.is_default
    assert ws.set_default(w.db, low.id, USER).changed is False


def test_set_default_of_stopped_pair_400(w):
    pair = add_pair(w.db, w.p.cht, w.s.a, "A")
    ws.stop_pair(w.db, pair.id, USER)
    fails(ws.set_default, w.db, pair.id, USER)


def test_stop_default_promotes_approved_before_pending_then_none(w):
    first = add_pair(w.db, w.p.cht, w.s.a, "A-1")
    pending_low = add_pair(w.db, w.p.cht, w.s.a, "A-2")
    approved_high = add_pair(w.db, w.p.cht, w.s.a, "A-3", approve=True)
    ws.stop_pair(w.db, first.id, USER)
    w.db.refresh(pending_low)
    assert approved_high.is_default and not pending_low.is_default and not first.is_default
    ws.delete_pair(w.db, approved_high.id, USER)                         # xóa dòng mặc định: dòng kế tiếp nhận
    w.db.refresh(pending_low)
    assert pending_low.is_default
    ws.stop_pair(w.db, pending_low.id, USER)
    assert w.db.query(Pair).filter(Pair.is_default.is_(True)).count() == 0


def test_stop_note_prefix_and_length_limits(w):
    pair = add_pair(w.db, w.p.cht, w.s.a, "A", note="n" * 500)
    assert "dài quá 500" in fails(ws.stop_pair, w.db, pair.id, USER, "lý do")
    assert w.db.get(Pair, pair.id).status == PENDING and w.db.get(Pair, pair.id).note == "n" * 500
    assert ws.stop_pair(w.db, pair.id, USER).pair.status == STOPPED
    short = add_pair(w.db, w.p.cht, w.s.a, "B", note="cũ")
    assert ws.stop_pair(w.db, short.id, USER, "hết hàng").pair.note == "Ngưng: hết hàng\ncũ"
    other = add_pair(w.db, w.p.cht, w.s.a, "C")
    fails(ws.stop_pair, w.db, other.id, USER, "x" * 201)
    fails(ws.stop_pair, w.db, short.id, USER)                           # đã ngưng


def test_reopen_returns_to_pending_and_checks_product_supplier(w):
    pair = add_pair(w.db, w.p.nap, w.s.a, "N", approve=True)
    ws.stop_pair(w.db, pair.id, USER)
    r = ws.reopen_pair(w.db, pair.id, USER)
    assert r.pair.status == PENDING and r.pair.approved_at is None and r.pair.is_default is True
    fails(ws.reopen_pair, w.db, pair.id, USER)                          # không phải ngưng
    ws.stop_pair(w.db, pair.id, USER)
    w.s.a.is_active = False
    w.db.commit()
    fails(ws.reopen_pair, w.db, pair.id, USER)


def test_delete_any_status_and_second_default_in_db_refused(w):
    a = add_pair(w.db, w.p.cht, w.s.a, "A", approve=True)
    ws.delete_pair(w.db, a.id, USER)
    assert w.db.query(Pair).count() == 0
    raw_pair(w.db, w.p.cht, w.s.a, "X", status=PENDING, is_default=True)
    from sqlalchemy.exc import IntegrityError
    with pytest.raises(IntegrityError):
        raw_pair(w.db, w.p.cht, w.s.a, "Y", status=PENDING, is_default=True)
    w.db.rollback()


def test_default_promotion_flag_conflict_is_400_not_500(w, monkeypatch):
    """`flush_or_conflict` bắt khóa duy nhất ở bước đổi cờ: dựng ORM thẳng để vấp (chèn hai cờ cùng bộ)."""
    a = add_pair(w.db, w.p.cht, w.s.a, "A")
    b = add_pair(w.db, w.p.cht, w.s.a, "B")
    monkeypatch.setattr(wr, "lock_pair_and_set", lambda db, pid: (db.get(Pair, pid), []))      # bỏ qua đọc khóa bộ: cờ cũ không bị xóa
    fails(ws.set_default, w.db, b.id, USER)
    assert w.db.get(Pair, a.id).is_default and not w.db.get(Pair, b.id).is_default       # phiên đã rollback


# ── Nhật ký ─────────────────────────────────────────────────────────────────────
def test_one_audit_row_per_action_at_product_level(w):
    pid = w.p.cht.id
    pair = ws.create_pair(w.db, body(w), USER).pair
    ws.update_pair(w.db, pair.id, {"note": "x"}, USER)
    ws.set_default(w.db, pair.id, USER)                                  # đã mặc định: không ghi
    ws.stop_pair(w.db, pair.id, USER)
    ws.reopen_pair(w.db, pair.id, USER)
    ws.delete_pair(w.db, pair.id, USER)
    rows = audit(w.db, pid)
    assert len(rows) == 5 and rows[0].message.startswith("Thêm cặp mã NGC9001: A-001")


def test_audit_failure_after_commit_does_not_break_request(w, monkeypatch, caplog):
    from app.modules.product_supplier_code import journal

    def boom(*a, **k):
        raise RuntimeError("log hỏng")
    monkeypatch.setattr(journal, "record", boom)
    r = ws.create_pair(w.db, body(w), USER)
    assert r.pair.id and w.db.query(Pair).count() == 1 and "Không ghi được nhật ký" in caplog.text


def test_change_log_does_not_mask_this_table(w):
    """Quyết 19: cặp mã không có công thức, không có tiền nên không che cột nào ở nhật ký thay đổi."""
    from app.core import change_tracker
    assert "tab_product_supplier_code" not in change_tracker._table_field_denylist()
