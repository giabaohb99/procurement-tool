"""4 và 24 người cùng thêm 1.000 vào một dòng đơn cùng lúc, trên MySQL thật (rà ráp lượt ba của Agent 6): số lần không trùng,
số đã sản xuất trên dòng và đơn bằng tổng sổ kho.

Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1`, `CR810_MYSQL_PASSWORD`, `CR810_MYSQL_HOST` (như bài MySQL lát d).
"""
import os
import threading
from decimal import Decimal
from types import SimpleNamespace

import pytest

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


@pytest.fixture
def mysql():
    """Database MySQL riêng cho mỗi bài, hồ kết nối đủ cho 24 luồng cùng giữ phiên."""
    import uuid
    from urllib.parse import quote_plus

    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    import app.main  # noqa: F401
    from app.core.base_model import Base

    host = os.environ.get("CR810_MYSQL_HOST", "db")
    password = quote_plus(os.environ["CR810_MYSQL_PASSWORD"])
    name = f"sx_ddt_{uuid.uuid4().int % 10**8}"
    root = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/?charset=utf8mb4", pool_pre_ping=True)
    with root.begin() as conn:
        conn.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    engine = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/{name}?charset=utf8mb4", pool_pre_ping=True,
                           pool_size=30, max_overflow=10)
    try:
        Base.metadata.create_all(engine)
        yield sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    finally:
        engine.dispose()
        with root.begin() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{name}`"))
        root.dispose()


@pytest.mark.parametrize("people", [4, 24])
def test_nhieu_nguoi_cung_them_lan_nhap_mot_dong(mysql, people):
    from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world

    from app.modules.production import receipt_service
    from app.modules.production.model import ProductionOrder, ProductionOrderLine, ProductionReceipt
    from app.modules.production.schema import ReceiptBatchIn

    with mysql() as db:
        world = build_world(db)
        world.env.supplier.vat = 0
        world.line.unit_price = Decimal("1000")   # công nợ nơi gia công đi cùng (plan điều 25, 49)
        db.commit()
        order_id, line_id, today = world.order.id, world.line.id, world.today.isoformat()

    barrier = threading.Barrier(people)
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

    threads = [threading.Thread(target=run) for _ in range(people)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=240)
    assert errors == []
    with mysql() as db:
        from sqlalchemy import func

        from app.modules.stock.model import StockBalance

        receipts = db.query(ProductionReceipt).filter_by(order_line_id=line_id).all()
        assert sorted(r.receipt_no for r in receipts) == list(range(1, people + 1)), "số lần không trùng"
        assert all(r.state == 2 for r in receipts), [(r.state, r.sync_error) for r in receipts]
        line = db.get(ProductionOrderLine, line_id)
        in_ledger = db.query(func.coalesce(func.sum(StockBalance.qty), 0)).filter(
            StockBalance.product_id == line.product_id).scalar()
        assert line.qty_produced == Decimal(1000 * people) == Decimal(in_ledger), "số trên đơn bằng tổng sổ kho"
        assert db.get(ProductionOrder, order_id).qty_produced_total == Decimal(1000 * people)
        from app.modules.payable.model import Payable

        payables = db.query(Payable).filter(Payable.source_type == "production").all()
        assert len(payables) == people and sum(float(p.total) for p in payables) == 1000 * 1000 * people
