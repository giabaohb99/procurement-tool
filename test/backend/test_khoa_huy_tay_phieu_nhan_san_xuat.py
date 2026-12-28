"""Phiếu nhận do Sản xuất sinh không hủy / sửa / nhận tay được (A1 giao 28/12, Agent 6 dựng lại trên 5a52d86b1).

Nhận về giữa hai kho vật lý sinh phiếu GỬI (máy sinh, `is_auto`) và phiếu NHẬN do `receive_once` lập (`is_auto` = false).
Trước đây quản lý kho hủy tay được phiếu nhận: hàng treo ở Đang vận chuyển, kho thiếu mà đơn vẫn ghi đã nhận. Chặn theo
chuỗi nguồn (phiếu nhận trỏ về phiếu gửi máy sinh nguồn 8); đường tự gỡ của Sản xuất (`allow_auto`) vẫn đi được; phiếu
chuyển hai bước lập tay không đổi.
"""
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.core.production_codes import ProductionReceiptState
from app.core.stock_codes import StockDocStatus, StockSourceType
from test_dong_bo_lan_nhap_san_xuat_lat_d import _receipt, _sync, w  # noqa: F401  (fixture thế giới lát d)


def _send_and_receive(w):  # noqa: F811
    from app.modules.stock.model import StockDoc

    _sync(w, _receipt(w))
    home = _receipt(w, kind=4, qty="1000", no=2)
    assert _sync(w, home).state == int(ProductionReceiptState.POSTED)
    send = (w.db.query(StockDoc).filter(StockDoc.source_type == int(StockSourceType.PRODUCTION_ORDER),
                                        StockDoc.dest_warehouse_id.isnot(None)).order_by(StockDoc.id.desc()).first())
    receive = (w.db.query(StockDoc).filter(StockDoc.source_type == int(StockSourceType.STOCK_DOC),
                                           StockDoc.source_id == send.id, StockDoc.status == int(StockDocStatus.POSTED))
               .first())
    assert send.is_auto and receive is not None and not receive.is_auto
    return home, send, receive


def test_chan_huy_tay_phieu_nhan_va_phieu_gui(w):  # noqa: F811
    from app.modules.stock import posting_service

    _home, send, receive = _send_and_receive(w)
    code = w.order.code
    for doc in (receive, send):
        with pytest.raises(HTTPException) as err:
            posting_service.cancel_stock_doc(w.db, doc.id, 999, "hủy tay")
        assert err.value.status_code == 400
        assert err.value.detail == f"Phiếu do Đơn hàng sản xuất {code} sinh ra, muốn sửa thì sửa ở đơn"
        w.db.rollback()


def test_api_tra_can_cancel_false_kem_cau(w):  # noqa: F811
    from app.modules.stock.controller import _cancel_state

    _home, send, receive = _send_and_receive(w)
    for doc in (receive, send):
        assert _cancel_state(w.db, doc, SimpleNamespace(id=999), False) == (
            False, f"Phiếu do Đơn hàng sản xuất {w.order.code} sinh ra, muốn sửa thì sửa ở đơn")


def test_chan_sua_phieu_nhan_da_xac_nhan(w):  # noqa: F811
    from app.modules.stock import doc_service

    _home, _send, receive = _send_and_receive(w)
    with pytest.raises(HTTPException) as err:
        doc_service.update_doc(w.db, receive, {"note": "sửa tay"}, 999)
    assert "Đơn hàng sản xuất" in err.value.detail


def test_khong_nhan_tay_phieu_gui_dang_treo(w, monkeypatch):  # noqa: F811
    """Dữ liệu cũ trên dev: phiếu nhận đã bị hủy tay nên phiếu gửi đang ở Đang vận chuyển. Không cho nhận tay (nút ẩn)."""
    from app.modules.stock import posting_service, scope_guard, transit_service
    import app.core.auth as auth

    _home, send, receive = _send_and_receive(w)
    assert posting_service.cancel_stock_doc(w.db, receive.id, 999, "dữ liệu cũ", allow_auto=True).posted
    w.db.commit()
    monkeypatch.setattr(auth, "user_has_permission", lambda *a, **k: True)
    monkeypatch.setattr(scope_guard, "get_receive_error", lambda *a, **k: None)
    block = transit_service.transit_block(w.db, send, SimpleNamespace(id=999))
    assert block is not None and block["lines"][0]["remaining_qty"] > 0
    assert block["can_receive"] is False


def test_duong_tu_go_cua_san_xuat_van_di_duoc(w):  # noqa: F811
    from test_dong_bo_lan_nhap_san_xuat_lat_d import _edit

    home, _send, _receive = _send_and_receive(w)
    _edit(w, home, is_cancelled=True)
    assert _sync(w, home).state == int(ProductionReceiptState.REMOVED)


def test_chuyen_hai_buoc_lap_tay_van_huy_phieu_nhan_nhu_cu(w):  # noqa: F811
    """Phiếu gửi không do Sản xuất sinh (ở đây giả bằng cách bỏ cờ máy sinh): phiếu nhận của nó không thuộc chuỗi."""
    from app.modules.stock import rules

    _home, send, receive = _send_and_receive(w)
    send.is_auto = False
    w.db.flush()
    assert rules.production_chain_block(w.db, receive) is None
    assert rules.production_chain_block(w.db, send) is None
    w.db.rollback()


def test_chi_tiet_phieu_tra_edit_block(w, monkeypatch):  # noqa: F811
    """Chi tiết phiếu kho trả `edit_block`: câu chặn với phiếu thuộc chuỗi Sản xuất, rỗng với phiếu thường (A1 28/12)."""
    import app.modules.stock.controller as ctl
    from kho_factory import receipt

    monkeypatch.setattr(ctl, "user_has_permission", lambda *a, **k: True)
    monkeypatch.setattr(ctl.scope_guard, "stock_scope_allows", lambda *a, **k: True)
    monkeypatch.setattr(ctl.scope_guard, "is_doc_in_scope", lambda *a, **k: True)
    monkeypatch.setattr(ctl, "_can_see_value", lambda *a, **k: True)
    _home, send, receive = _send_and_receive(w)
    user = SimpleNamespace(id=999, employee_id=None)
    message = f"Phiếu do Đơn hàng sản xuất {w.order.code} sinh ra, muốn sửa thì sửa ở đơn"
    assert ctl._serialize(w.db, receive, user)["edit_block"] == message
    assert ctl._serialize(w.db, send, user)["edit_block"] == message
    plain = receipt(w.env, 10, warehouse_id=w.cty)
    assert ctl._serialize(w.db, plain, user)["edit_block"] == ""
