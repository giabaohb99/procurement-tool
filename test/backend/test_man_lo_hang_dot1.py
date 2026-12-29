"""Màn Lô hàng đợt 1, ba đường đọc máy chủ (plan doc/erp/kho/plans/261229-man-lo-hang-dot-1, hợp đồng mục 6).

Kiểm: mỗi lô một dòng dù nằm nhiều kho; chọn kho gồm kho con; bốn ô tổng theo bộ lọc; phân trang ở máy chủ; khớp số lô của KB05;
người khác công ty không thấy (404); không trả tiền; Tồn sau của lô đúng ở mọi trang.
"""
from datetime import timedelta

import pytest
from fastapi import HTTPException
from kho_factory import make_doc, post, today
from nhan_hang_factory import build_stock_env, grant, make_user


@pytest.fixture
def env(db):
    from test_kho_ba_cap_cr810 import _system

    env = build_stock_env(db)
    _system(db)
    env.user = make_user(env, "xem_lo")
    grant(env, env.user, "stock", "all", ("read",))
    return env


def _lot(env, lot_no, exp=None, *, usable=True, product=None):
    from app.modules.stock.model import StockLot

    product = product or env.chai
    lot = StockLot(product_id=product.id, product_code=product.code, lot_no=lot_no, exp_date=exp,
                   supplier_id=env.supplier.id, is_usable=usable, created_by=1)
    env.db.add(lot)
    env.db.commit()
    return lot


def _in(env, qty, lot, warehouse=None, company=None):
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": str(qty), "unit_cost": "1000", "lot_id": lot.id}],
                   warehouse_id=(warehouse or env.kho).id, company_id=(company or env.company).id)
    assert post(env, doc).posted
    return doc


def _out(env, qty, lot):
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": str(qty), "lot_id": lot.id}])
    assert post(env, doc).posted
    return doc


def _list(env, **kw):
    from app.modules.stock import lot_list_service

    env.db.expire_all()
    return lot_list_service.lot_list(env.db, env.user, **kw)


def test_moi_lo_mot_dong_du_nam_hai_kho_va_bon_o_tong(env):
    t = today()
    a = _lot(env, "L-A", t + timedelta(days=10))           # sắp hết hạn, hai kho
    b = _lot(env, "L-B", t - timedelta(days=1))            # đã hết hạn
    c = _lot(env, "L-C", None, usable=False)               # chưa ghi hạn, không dùng được
    _in(env, 5, a)
    _in(env, 3, a, warehouse=env.kho_2)
    _in(env, 2, b)
    _in(env, 4, c)
    out = _list(env)
    assert out["total"] == 3 and [i["lot_no"] for i in out["items"]] == ["L-B", "L-A", "L-C"], "hạn gần trước, chưa ghi hạn cuối"
    row_a = next(i for i in out["items"] if i["lot_no"] == "L-A")
    assert row_a["qty"] == 8 and row_a["site_count"] == 2 and sorted(s["qty"] for s in row_a["sites"]) == [3, 5]
    assert out["summary"] == {"in_stock": 3, "expiring": 1, "expired": 1, "unusable": 1}
    assert "value" not in row_a and all("cost" not in k and "value" not in k for k in row_a), "không trả tiền"
    only = _list(env, warehouse_id=env.kho_2.id)
    assert [(i["lot_no"], i["qty"]) for i in only["items"]] == [("L-A", 3)], "Tồn chỉ tính kho đang chọn"
    assert only["summary"]["in_stock"] == 1, "bốn ô tổng theo bộ lọc"
    assert [i["lot_no"] for i in _list(env, state="expired")["items"]] == ["L-B"]
    assert [i["lot_no"] for i in _list(env, state="unusable")["items"]] == ["L-C"]
    assert [i["lot_no"] for i in _list(env, q="l-b")["items"]] == ["L-B"]


def test_lo_het_hang_chi_hien_khi_tick_va_phan_trang_may_chu(env):
    lots = [_lot(env, f"P-{i:02d}", today() + timedelta(days=i + 40)) for i in range(5)]
    for lot in lots:
        _in(env, 1, lot)
    _out(env, 1, lots[0])
    assert _list(env)["total"] == 4
    assert _list(env, include_empty=True)["total"] == 5, "Gồm lô đã hết hàng"
    page2 = _list(env, page=2, page_size=2)
    assert page2["total"] == 4 and [i["lot_no"] for i in page2["items"]] == ["P-03", "P-04"]
    assert _list(env, page_size=1000)["page_size"] == 100, "tối đa 100 một trang"


def test_so_lo_khop_kb05_cung_bo_loc(env):
    from app.core.auth import get_perm_profile
    from app.modules.stock.report_service import ReportContext, build_lots

    a, b = _lot(env, "K-A", today() + timedelta(days=5)), _lot(env, "K-B")
    _in(env, 2, a)
    _in(env, 2, a, warehouse=env.kho_2)
    _in(env, 1, b)
    ctx = ReportContext(env.db, env.user, get_perm_profile(env.db, env.user), {}, False)
    kb05 = {r["lot_id"] for r in build_lots(ctx).rows}
    assert _list(env)["total"] == len(kb05) == 2


def test_nguoi_khac_cong_ty_khong_thay_lo_va_chi_tiet_404(env):
    from app.modules.employee.model import Employee
    from app.modules.stock import lot_list_service

    lot = _lot(env, "B-1")
    emp = Employee(code="NV_ABA", full_name="Người ABA", company_id=env.company_b.id)
    env.db.add(emp)
    env.db.flush()
    other = make_user(env, "aba")
    other.employee_id = emp.id
    env.db.commit()
    grant(env, other, "stock", "company", ("read",))
    lot.created_by = other.id
    env.db.commit()
    assert lot_list_service.visible_lot(env.db, other, lot.id).id == lot.id, "lô tạo dở chưa có sổ: người tạo mở được"
    _in(env, 3, lot)                                         # công ty IDA, ngoài phạm vi người tạo
    env.db.expire_all()
    assert lot_list_service.lot_list(env.db, other)["total"] == 0
    with pytest.raises(HTTPException) as exc:
        lot_list_service.visible_lot(env.db, other, lot.id)
    assert exc.value.status_code == 404
    assert lot_list_service.visible_lot(env.db, env.user, lot.id).id == lot.id


def test_chi_tiet_lo_va_phieu_kho_ton_sau_dung_moi_trang(env):
    from app.modules.stock import lot_list_service

    lot = _lot(env, "M-1", today() + timedelta(days=60))
    _in(env, 10, lot)
    _in(env, 5, lot, warehouse=env.kho_2)
    _out(env, 3, lot)
    env.db.expire_all()
    detail = lot_list_service.lot_detail(env.db, env.user, lot)
    assert detail["qty_total"] == 12 and len(detail["balances"]) == 2 and detail["can_edit"] is False
    assert all("value" not in b for b in detail["balances"])
    full = lot_list_service.lot_moves(env.db, env.user, lot, page=1, page_size=10)
    assert full["total"] == 3 and [i["balance_after"] for i in full["items"]] == [12, 15, 10]
    assert full["items"][0]["qty_out"] == 3 and full["items"][-1]["qty_in"] == 10
    second = lot_list_service.lot_moves(env.db, env.user, lot, page=2, page_size=2)
    assert [i["balance_after"] for i in second["items"]] == [10], "trang 2 vẫn đúng tồn sau"


def test_danh_sach_toi_da_tam_cau(env):
    """Mục 8 điểm 6: danh sách tối đa 8 câu truy vấn (không tăng theo số lô trên trang)."""
    from sqlalchemy import event

    for i in range(6):
        lot = _lot(env, f"Q-{i}", today() + timedelta(days=i + 3))
        _in(env, 1, lot, warehouse=env.kho if i % 2 else env.kho_2)
    _list(env)                                               # làm ấm hồ sơ quyền
    seen = []
    engine = env.db.get_bind()

    def listener(conn, cur, stmt, *a):
        seen.append(stmt)

    event.listen(engine, "before_cursor_execute", listener)
    from app.modules.stock import lot_list_service

    user_id = env.user.id                                    # đọc trước, khỏi tính câu nạp lại tài khoản
    try:
        out = lot_list_service.lot_list(env.db, env.user, page_size=20)
    finally:
        event.remove(engine, "before_cursor_execute", listener)
    selects = [s for s in seen if s.lstrip().upper().startswith("SELECT")]
    assert user_id and out["total"] == 6 and len(selects) <= 8, [s[:60] for s in selects]
