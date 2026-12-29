"""Lô hàng đợt 1, điều kiện xong 5: hai người cùng lưu phiếu nhập với một số lô MỚI chỉ ra một lô (MySQL thật).

Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1`, mật khẩu ở `CR810_MYSQL_PASSWORD`.
"""
import os
import threading

import pytest

from test_dong_bo_lan_nhap_dong_thoi_lat_d_mysql import mysql  # noqa: F401  (fixture MySQL tạm)

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


@pytest.mark.parametrize("round_no", range(3))
def test_hai_nguoi_cung_luu_mot_so_lo_moi_chi_mot_lo(mysql, round_no):  # noqa: F811
    from kho_factory import build_stock_env

    from app.modules.stock import doc_service
    from app.modules.stock.model import StockDocLine, StockLot
    from app.modules.stock.schema import StockDocCreate

    with mysql() as db:
        env = build_stock_env(db)
        body = {"doc_type": 1, "company_id": env.company.id, "warehouse_id": env.kho.id,
                "reason_id": env.reasons["NHAP_KHAC"], "partner_id": env.supplier.id,
                "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "10", "lot_no": "L-DUA-01"}]}
        product_id = env.chai.id

    barrier = threading.Barrier(2)
    docs, errors = [], []

    def run():
        with mysql() as db:
            try:
                data = StockDocCreate(**body).model_dump()
                barrier.wait(timeout=10)
                doc = doc_service.create_doc(db, data, 1)
                db.commit()
                docs.append(doc.id)
            except Exception as exc:  # noqa: BLE001
                errors.append(repr(exc))

    threads = [threading.Thread(target=run) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=60)

    assert not errors, errors
    with mysql() as db:
        lots = db.query(StockLot).filter(StockLot.product_id == product_id).all()
        assert len(lots) == 1, [lot.lot_no for lot in lots]
        line_lots = {lot_id for (lot_id,) in db.query(StockDocLine.lot_id).filter(StockDocLine.doc_id.in_(docs))}
        assert len(docs) == 2 and line_lots == {lots[0].id}
