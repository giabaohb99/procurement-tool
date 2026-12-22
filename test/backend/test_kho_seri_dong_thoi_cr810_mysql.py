"""bao-CR-810 — Sổ seri chạy trên MySQL thật: hai phiếu cùng seri mới xác nhận cùng lúc, và so seri không phân biệt hoa thường.

Mặc định BỎ QUA; cách chạy và biến môi trường như `test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py` (thiết kế 08 mục 6.3).
Tạo cả bộ bảng trên DB dùng chung mất vài phút; nhanh hơn (dưới 30 giây) là trỏ `CR810_MYSQL_HOST` vào một container MySQL tạm chạy
trong RAM (`--tmpfs /var/lib/mysql`, `--skip-log-bin --innodb-flush-log-at-trx-commit=0`).
"""
import os

import pytest

from test_chuyen_hai_buoc_dong_thoi_cr810_mysql import CHECKER, MAKER, _both, mysql  # noqa: F401

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


def _world(Session):
    from kho_factory import build_stock_env

    from app.modules.stock import doc_service
    from app.modules.stock.schema import StockDocCreate

    db = Session()
    env = build_stock_env(db)
    base = {"company_id": env.company.id}
    line = {"product_id": env.chai.id, "brand_id": env.ida.id, "unit_cost": "1"}
    reasons, kho, kho_2 = dict(env.reasons), env.kho.id, env.kho_2.id
    db.close()

    def receipt(serials, warehouse_id):
        with Session() as s:
            doc = doc_service.create_doc(s, StockDocCreate(**base, doc_type=1, reason_id=reasons["NHAP_KHAC"], warehouse_id=warehouse_id,
                                                           lines=[{**line, "qty": str(len(serials)), "serial_nos": serials}]).model_dump(), MAKER)
            s.commit()
            return doc.id
    return receipt, kho, kho_2


def _post(doc_id):
    from app.modules.stock import posting_service

    def work(db):
        result = posting_service.post_stock_doc(db, doc_id, CHECKER, acknowledged=True)
        if result.posted:
            db.commit()
        return result.posted
    return work


def test_hai_phieu_cung_seri_moi_xac_nhan_cung_luc(mysql):  # noqa: F811
    """Không phiếu nào lỗi; mỗi số một dòng sổ; phiếu sau chụp đúng trạng thái phiếu trước để lại."""
    from app.modules.stock.model import StockSerial, StockSerialLine

    receipt, kho, kho_2 = _world(mysql)
    first, second = receipt([f"S{i}" for i in range(30)], kho), receipt([f"s{i}" for i in reversed(range(30))], kho_2)
    assert _both(mysql, _post(first), _post(second)) == [True, True]
    with mysql() as db:
        rows = db.query(StockSerial).all()
        assert len(rows) == 30 and len({r.last_doc_id for r in rows}) == 1
        last = rows[0].last_doc_id
        for link in db.query(StockSerialLine).all():
            assert link.serial_id and link.prev_snapshot
        kept = [ln.prev_snapshot["last_doc_id"] for ln in db.query(StockSerialLine).all()]
        assert sorted(set(kept), key=str) == sorted({None, first if last == second else second}, key=str)


def test_seri_khac_hoa_thuong_la_mot_so(mysql):  # noqa: F811
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockSerial

    receipt, kho, _ = _world(mysql)
    with mysql() as db:
        assert _post(receipt(["SN-1"], kho))(db)
    again = receipt(["sn-1"], kho)
    with mysql() as db:
        result = posting_service.post_stock_doc(db, again, CHECKER, acknowledged=False)
        assert [i.message for i in result.warnings if i.rule == 41] == ["sn-1 theo sổ seri đang ở Hà Long"]
        assert _post(again)(db)
        assert db.query(StockSerial).count() == 1
