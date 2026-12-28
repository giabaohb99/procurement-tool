"""Đồng bộ số nhận Đơn mua hàng sang kho gặp tranh khóa giữa vòng (A1 giao 28/12, sau lỗi hủy phiếu của Sản xuất).

`po_receipt_sync._run_round` giữ khóa các dòng chờ của nhóm rồi xác nhận / hủy phiếu tự sinh. Nay gọi Kho với `retry=False`:
gặp tranh khóa thì cả vòng lùi và tính lại ở vòng sau, không để hàm Kho lùi rồi tự làm lại khi đã mất khóa dòng chờ. Giả tranh
khóa một lần (như bài của Agent 3 bên Sản xuất); số tồn, sổ kho và dòng chờ phải khớp sau cùng.
"""
from decimal import Decimal

import pytest

from kho_factory import assert_balance_matches_ledger
from nhan_hang_factory import build_stock_env, make_po
from test_thuong_hieu_dong_nhap_luot4_cr810 import _rows, _set_received

D = Decimal


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _flaky(monkeypatch, name):
    """Lần gọi ĐẦU TIÊN của `posting_service.<name>` đụng tranh khóa một lần."""
    from app.modules.stock import posting_service

    real, fired = getattr(posting_service, name), []

    def flaky(*args, **kwargs):
        if not fired:
            fired.append("busy")
            raise posting_service._Retry()
        fired.append("ok")
        return real(*args, **kwargs)

    monkeypatch.setattr(posting_service, name, flaky)
    return fired


def _pending(env):
    from app.modules.stock.model import PoReceiptDelta

    env.db.expire_all()
    return env.db.query(PoReceiptDelta).filter(PoReceiptDelta.state == 1).count()


def test_tang_so_nhan_gap_tranh_khoa_luc_xac_nhan_van_khop(env, monkeypatch):
    po, _, (d1,) = make_po(env)
    fired = _flaky(monkeypatch, "_post_once")
    assert _set_received(env, po, d1, 5) == []
    assert fired[0] == "busy" and "ok" in fired
    assert _rows(env) == [(0, D(5))] and _pending(env) == 0
    assert_balance_matches_ledger(env)


def test_giam_so_nhan_gap_tranh_khoa_luc_huy_phieu_tu_sinh_van_khop(env, monkeypatch):
    po, _, (d1,) = make_po(env)
    assert _set_received(env, po, d1, 5) == []
    assert _rows(env) == [(0, D(5))]
    fired = _flaky(monkeypatch, "_cancel_once")
    assert _set_received(env, po, d1, 3) == []
    assert fired[0] == "busy" and "ok" in fired
    assert _rows(env) == [(0, D(3))] and _pending(env) == 0, "hủy phiếu cũ, nhập lại phần giữ, không lệch"
    assert_balance_matches_ledger(env)
