"""Khóa cùng chiều (rà nhiều người cùng lúc của Agent 4, NL02 và NL05; MySQL thật): tách đơn trong lúc ghi sổ lần nhập cùng
dòng không ra khóa chéo; đóng đơn trong lúc lưu lần nhập thì lần nhập không lọt vào đơn đã đóng. Bài dựng của Agent 4, đổi điểm
móc sang `lock_order_tree` (tách, sửa, đóng, mở lại, đổi trạng thái khóa dòng đơn trước đầu đơn)."""
import os
import threading
import time
from decimal import Decimal
from types import SimpleNamespace

import pytest
from test_nhap_kho_dong_thoi_mysql import mysql  # noqa: F401

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="mysql")


def _world2(mysql):  # noqa: F811
    from app.modules.production.model import ProductionOrderLine
    from test_dong_bo_lan_nhap_san_xuat_lat_d import _receipt, build_world

    with mysql() as db:
        w = build_world(db)
        line2 = ProductionOrderLine(order_id=w.order.id, line_no=2, product_id=w.line.product_id,
                                    product_code=w.line.product_code, brand_id=w.line.brand_id,
                                    unit_id=w.line.unit_id, pack_size=1, qty_ordered=Decimal(100))
        db.add(line2)
        db.commit()
        rid = _receipt(w).id
        return w.order.id, w.line.id, rid


def test_tach_don_trong_luc_ghi_so_lan_nhap_cung_dong(mysql, monkeypatch):  # noqa: F811
    from app.modules.production import order_service, order_status
    from app.modules.production.model import ProductionOrder
    from app.modules.production.receipt_sync import sync_receipt

    oid, lid, rid = _world2(mysql)
    held_line, split_locked = threading.Event(), threading.Event()
    real_refresh, real_lock = order_status.refresh_order, order_service.lock_order_tree
    fired = []

    def refresh(db, order, **kw):
        if threading.current_thread().name == "sync" and not fired:
            fired.append(1)
            held_line.set()
            split_locked.wait(10)
        return real_refresh(db, order, **kw)

    def lock(db, ids):
        real_lock(db, ids)
        if threading.current_thread().name == "split":
            held_line.wait(10)
            split_locked.set()

    monkeypatch.setattr(order_status, "refresh_order", refresh)
    monkeypatch.setattr(order_service, "lock_order_tree", lock)
    out = {}

    def run_sync():
        with mysql() as db:
            try:
                out["sync"] = sync_receipt(db, rid, 1)
            except Exception as exc:  # noqa: BLE001
                out["sync"] = repr(exc)

    def run_split():
        with mysql() as db:
            try:
                out["split"] = order_service.split_order(db, db.get(ProductionOrder, oid), [lid], None,
                                                         SimpleNamespace(id=1, employee_id=None)).id
            except Exception as exc:  # noqa: BLE001
                out["split"] = repr(exc)

    t1 = threading.Thread(target=run_sync, name="sync")
    t2 = threading.Thread(target=run_split, name="split")
    t1.start()
    time.sleep(0.05)
    t2.start()
    t1.join(120)
    t2.join(120)
    print("KET QUA", out)
    assert "OperationalError" not in str(out.get("split")), out


def test_dong_don_trong_luc_luu_lan_nhap(mysql, monkeypatch):  # noqa: F811
    """Dong don cung luc nguoi khac luu lan nhap: lan nhap khong duoc lot vao don da dong."""
    from app.modules.production import order_service, receipt_service
    from app.modules.production.model import (
        ProductionOrder,
        ProductionOrderLine,
        ProductionReceipt,
    )
    from app.modules.production.receipt_sync import sync_receipt
    from app.modules.production.schema import ReceiptBatchIn

    oid, lid, rid = _world2(mysql)
    with mysql() as db:
        sync_receipt(db, rid, 1)      # 3.000 thanh pham
        from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world  # noqa: F401
        line = db.get(ProductionOrderLine, lid)
        today = db.get(ProductionReceipt, rid).doc_date.isoformat()
        order = db.get(ProductionOrder, oid)
        res = receipt_service.save_batch(db, order, line, ReceiptBatchIn(create=[{"kind": 4, "doc_date": today,
                                                                                    "qty": "1000"}]),
                                         SimpleNamespace(id=1, employee_id=None))
        assert res["summary"]["failed"] == 0, res

    loaded = threading.Event()
    real_ensure = order_service.ensure_open

    def ensure(order):
        real_ensure(order)
        if threading.current_thread().name == "save":
            loaded.set()
            time.sleep(1.0)   # dong don chen vao giua luc kiem va luc khoa dong

    monkeypatch.setattr(order_service, "ensure_open", ensure)
    out = {}

    def run_save():
        with mysql() as db:
            try:
                order = db.get(ProductionOrder, oid)
                line = db.get(ProductionOrderLine, lid)
                out["save"] = receipt_service.save_batch(db, order, line, ReceiptBatchIn(
                    create=[{"kind": 4, "doc_date": today, "qty": "500"}]), SimpleNamespace(id=1, employee_id=None))["summary"]
            except Exception as exc:  # noqa: BLE001
                out["save"] = repr(exc)

    def run_close():
        loaded.wait(10)
        with mysql() as db:
            try:
                out["close"] = order_service.close_order(db, db.get(ProductionOrder, oid), "Ngung",
                                                         SimpleNamespace(id=1, employee_id=None))
            except Exception as exc:  # noqa: BLE001
                out["close"] = repr(exc)

    t1 = threading.Thread(target=run_save, name="save")
    t2 = threading.Thread(target=run_close, name="close")
    t1.start()
    t2.start()
    t1.join(120)
    t2.join(120)
    with mysql() as db:
        order = db.get(ProductionOrder, oid)
        n = db.query(ProductionReceipt).filter_by(order_line_id=lid, kind=4, is_cancelled=False).count()
        print("KET QUA", out, "closed_at", order.closed_at, "so lan nhan ve", n)
        assert not (order.closed_at is not None and n == 2), "lan nhap lot vao don da dong"
