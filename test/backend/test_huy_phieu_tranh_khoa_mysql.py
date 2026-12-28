"""Hủy phiếu Kho gặp tranh khóa giữa lượt đồng bộ lần nhập (Agent 6 dựng lại 28/12), trên MySQL thật.

Trước đây `cancel_stock_doc` lùi cả giao dịch rồi tự làm lại CHỈ phần hủy, cuốn mất các bước trước của lượt: đơn ghi 0 mà kho
còn 200. Nay hủy trong lượt dùng `retry=False`, lượt đồng bộ làm lại từ đầu. Hai ca: bỏ lần nhập, bỏ lần nhận về.
Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1`, `CR810_MYSQL_PASSWORD`, `CR810_MYSQL_HOST`.
"""
import os
from decimal import Decimal as D
from types import SimpleNamespace

import pytest
from test_nhap_kho_dong_thoi_mysql import mysql  # noqa: F401

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")
USER = SimpleNamespace(id=1, employee_id=0)


def _batch(db, w, **body):
    from app.modules.production import receipt_service
    from app.modules.production.model import ProductionOrder, ProductionOrderLine
    from app.modules.production.schema import ReceiptBatchIn

    db.expire_all()
    return receipt_service.save_batch(db, db.get(ProductionOrder, w.order_id), db.get(ProductionOrderLine, w.line_id),
                                      ReceiptBatchIn(**body), USER)


def _on_hand(db, w, warehouse_id):
    from app.modules.stock.model import StockBalance
    from sqlalchemy import func

    db.expire_all()
    return D(str(db.query(func.coalesce(func.sum(StockBalance.qty), 0))
                 .filter(StockBalance.warehouse_id == warehouse_id, StockBalance.product_id == w.product_id).scalar()))


def _world(mysql):  # noqa: F811
    from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world

    with mysql() as db:
        w = build_world(db)
        return SimpleNamespace(order_id=w.order.id, line_id=w.line.id, today=w.today.isoformat(), ngc=w.ngc, cty=w.cty,
                               product_id=w.env.chai.id)


def _flaky_second_cancel(monkeypatch):
    """Giả tranh khóa MỘT lần ở lần hủy thứ hai của lượt (sau khi lần hủy đầu đã chạy trong cùng giao dịch)."""
    from app.modules.stock import posting_service

    real, fired = posting_service._cancel_once, []

    def flaky(*args, **kwargs):
        if len(fired) == 1:
            fired.append("busy")
            raise posting_service._Retry()
        fired.append("ok")
        return real(*args, **kwargs)

    monkeypatch.setattr(posting_service, "_cancel_once", flaky)
    monkeypatch.setattr("app.modules.production.receipt_sync.time.sleep", lambda *_: None)
    return fired


def _receipt_id(db, w, kind):
    from app.modules.production.model import ProductionReceipt

    return db.query(ProductionReceipt.id).filter_by(order_line_id=w.line_id, kind=kind).scalar()


def test_bo_lan_nhap_gap_tranh_khoa_khong_lech_so(mysql, monkeypatch):  # noqa: F811
    from app.modules.production.model import ProductionOrderLine

    w = _world(mysql)
    with mysql() as db:
        _batch(db, w, create=[{"kind": 1, "doc_date": w.today, "qty": "1000"}])
        rid = _receipt_id(db, w, 1)
        _batch(db, w, update=[{"id": rid, "qty": "1200"}])
        assert _on_hand(db, w, w.ngc) == D("1200")
    fired = _flaky_second_cancel(monkeypatch)
    with mysql() as db:
        out = _batch(db, w, cancel=[rid])
        assert "busy" in fired and out["summary"]["failed"] == 0, out
        db.expire_all()
        assert db.get(ProductionOrderLine, w.line_id).qty_produced == 0
        assert _on_hand(db, w, w.ngc) == 0, "sổ kho khớp đơn: không còn 200 lẻ"


def test_bo_lan_nhan_ve_gap_tranh_khoa_khong_lech_so(mysql, monkeypatch):  # noqa: F811
    from app.modules.production.model import ProductionOrderLine

    w = _world(mysql)
    with mysql() as db:
        _batch(db, w, create=[{"kind": 1, "doc_date": w.today, "qty": "2000"},
                              {"kind": 4, "doc_date": w.today, "qty": "1000"}])
        rid = _receipt_id(db, w, 4)
        _batch(db, w, update=[{"id": rid, "qty": "1200"}])
        assert (_on_hand(db, w, w.ngc), _on_hand(db, w, w.cty)) == (D("800"), D("1200"))
    fired = _flaky_second_cancel(monkeypatch)
    with mysql() as db:
        out = _batch(db, w, cancel=[rid])
        assert "busy" in fired and out["summary"]["failed"] == 0, out
        db.expire_all()
        assert db.get(ProductionOrderLine, w.line_id).qty_received == 0
        assert (_on_hand(db, w, w.ngc), _on_hand(db, w, w.cty)) == (D("2000"), D("0")), "hàng về lại nơi gia công đủ"
