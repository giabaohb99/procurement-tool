"""Bốn người cùng thêm 1.000 vào một dòng đơn cùng lúc, trên MySQL thật (rà ráp lượt ba của Agent 6): số lần không trùng, số
đã sản xuất đủ 4.000.

Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1`, `CR810_MYSQL_PASSWORD`, `CR810_MYSQL_HOST` (như bài MySQL lát d).
"""
import os
import threading
from decimal import Decimal
from types import SimpleNamespace

import pytest

from test_dong_bo_lan_nhap_dong_thoi_lat_d_mysql import mysql  # noqa: F401

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


def test_bon_nguoi_cung_them_lan_nhap_mot_dong(mysql):  # noqa: F811
    from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world

    from app.modules.production import receipt_service
    from app.modules.production.model import ProductionOrder, ProductionOrderLine, ProductionReceipt
    from app.modules.production.schema import ReceiptBatchIn

    with mysql() as db:
        world = build_world(db)
        order_id, line_id, today = world.order.id, world.line.id, world.today.isoformat()

    barrier = threading.Barrier(4)
    errors = []

    def run():
        with mysql() as db:
            try:
                order = db.get(ProductionOrder, order_id)
                line = db.get(ProductionOrderLine, line_id)
                barrier.wait(timeout=10)
                receipt_service.save_batch(db, order, line, ReceiptBatchIn(
                    create=[{"kind": 1, "doc_date": today, "qty": "1000"}]), SimpleNamespace(id=1, employee_id=0))
            except Exception as exc:   # noqa: BLE001
                errors.append(repr(exc))

    threads = [threading.Thread(target=run) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=60)
    assert errors == []
    with mysql() as db:
        receipts = db.query(ProductionReceipt).filter_by(order_line_id=line_id).all()
        assert sorted(r.receipt_no for r in receipts) == [1, 2, 3, 4]
        assert all(r.state == 2 for r in receipts), [(r.state, r.sync_error) for r in receipts]
        assert db.get(ProductionOrderLine, line_id).qty_produced == Decimal("4000")
