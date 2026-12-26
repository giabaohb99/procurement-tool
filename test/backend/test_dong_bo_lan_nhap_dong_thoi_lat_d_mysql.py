"""Lát d — hai lượt *Làm lại* cùng một lần nhập chạy cùng lúc trên MySQL thật: chỉ được một phiếu.

Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1` (cùng biến với bài đồng thời của Kho), mật khẩu ở `CR810_MYSQL_PASSWORD`.
"""
import os
import threading
import uuid
from decimal import Decimal
from urllib.parse import quote_plus

import pytest

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


@pytest.fixture
def mysql():
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    import app.main  # noqa: F401
    from app.core.base_model import Base

    host = os.environ.get("CR810_MYSQL_HOST", "db")
    password = quote_plus(os.environ["CR810_MYSQL_PASSWORD"])
    name = f"sx_dua_{uuid.uuid4().int % 10**8}"
    root = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/?charset=utf8mb4", pool_pre_ping=True)
    with root.begin() as conn:
        conn.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    engine = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/{name}?charset=utf8mb4", pool_pre_ping=True,
                           pool_size=5)
    try:
        Base.metadata.create_all(engine)
        yield sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    finally:
        engine.dispose()
        with root.begin() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{name}`"))
        root.dispose()


@pytest.mark.parametrize("round_no", range(3))
def test_hai_luot_lam_lai_cung_luc_chi_mot_phieu(mysql, round_no):
    from test_dong_bo_lan_nhap_san_xuat_lat_d import _docs, _receipt, build_world

    from app.core.production_codes import ProductionReceiptState
    from app.modules.production.receipt_sync import sync_receipt

    with mysql() as db:
        world = build_world(db)
        receipt_id = _receipt(world).id

    barrier = threading.Barrier(2)
    results, errors = [], []

    def run():
        with mysql() as db:
            try:
                barrier.wait(timeout=10)
                results.append(sync_receipt(db, receipt_id, 1))
            except Exception as error:  # noqa: BLE001
                errors.append(repr(error))

    threads = [threading.Thread(target=run) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=90)

    assert not errors, errors
    assert any(r.state == int(ProductionReceiptState.POSTED) for r in results), results
    with mysql() as db:
        from types import SimpleNamespace

        from app.modules.production.model import ProductionReceipt

        receipt = db.get(ProductionReceipt, receipt_id)
        assert len(_docs(SimpleNamespace(db=db), receipt)) == 1
        assert receipt.posted_qty == Decimal("3000")


@pytest.mark.parametrize("round_no", range(4))
def test_hai_don_khac_nhau_luu_cung_luc_khong_khoa_cheo(mysql, round_no):
    """Agent 6 đo 26/12: hai lần nhập MỚI của hai đơn khác nhau ghi sổ cùng lúc từng khóa chéo 1213 (lọt ra 500, lần nhập
    kẹt state 1). Phải: không lỗi, cả hai khớp sổ, mỗi lần nhập đúng một phiếu."""
    from test_dong_bo_lan_nhap_san_xuat_lat_d import _docs, _receipt, build_world

    from app.core.production_codes import ProductionReceiptState
    from app.modules.production.model import ProductionOrder, ProductionOrderLine, ProductionReceipt
    from app.modules.production.receipt_sync import sync_receipt

    with mysql() as db:
        world = build_world(db)
        other = ProductionOrder(company_id=world.order.company_id, processor_id=world.order.processor_id,
                                order_date=world.today)
        db.add(other)
        db.flush()
        other.code = f"DHSX{other.id:05d}"
        line2 = ProductionOrderLine(order_id=other.id, line_no=1, product_id=world.line.product_id,
                                    product_code=world.line.product_code, brand_id=world.line.brand_id,
                                    unit_id=world.line.unit_id, pack_size=1, qty_ordered=Decimal("5000"))
        db.add(line2)
        db.commit()
        first = _receipt(world).id
        second = ProductionReceipt(order_id=other.id, order_line_id=line2.id, receipt_no=1, kind=1,
                                   doc_date=world.today, qty=Decimal("700"), to_warehouse_id=world.ngc,
                                   state=int(ProductionReceiptState.PENDING))
        db.add(second)
        db.commit()
        ids = [first, second.id]

    barrier = threading.Barrier(2)
    results, errors = {}, []

    def run(receipt_id):
        with mysql() as db:
            try:
                barrier.wait(timeout=10)
                results[receipt_id] = sync_receipt(db, receipt_id, 1)
            except Exception as error:  # noqa: BLE001
                errors.append(repr(error))

    threads = [threading.Thread(target=run, args=(rid,)) for rid in ids]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=90)

    assert not errors, errors
    assert all(r.state == int(ProductionReceiptState.POSTED) for r in results.values()), results
    with mysql() as db:
        from types import SimpleNamespace

        for rid in ids:
            assert len(_docs(SimpleNamespace(db=db), db.get(ProductionReceipt, rid))) == 1
