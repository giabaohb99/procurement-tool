"""Các ca nhiều người cùng lúc còn thiếu của phiếu kiểm 6.3 (NL02, NL04, NL05 mở lại, NL06) và dãy T44, trên MySQL thật.

Mỗi ca: không lượt nào ra 500 hay khóa chéo lọt ra ngoài; số trên dòng đơn, đơn, dòng yêu cầu khớp gốc sau cùng.
Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1`, `CR810_MYSQL_PASSWORD`, `CR810_MYSQL_HOST`.
"""
import os
import threading
from decimal import Decimal as D
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from test_dong_thoi_ghi_don_mysql import _make_order, _order_body, _user, _world
from test_nhap_kho_dong_thoi_mysql import mysql  # noqa: F401

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")
USER = SimpleNamespace(id=1, employee_id=0)


def _run(mysql, jobs):  # noqa: F811
    """Như bài ghi đơn nhưng gom cả lỗi theo ô (`FieldErrors`) vào nhóm 4xx: đó là câu báo có nghĩa, không phải 500."""
    from app.modules.production.common import FieldErrors

    barrier = threading.Barrier(len(jobs))
    out = [None] * len(jobs)

    def go(index, job):
        with mysql() as db:
            try:
                barrier.wait(timeout=10)
                out[index] = ("ok", job(db))
            except (HTTPException, FieldErrors) as exc:
                db.rollback()
                out[index] = ("4xx", getattr(exc, "status_code", 400))
            except Exception as exc:   # noqa: BLE001
                db.rollback()
                out[index] = ("error", repr(exc))

    threads = [threading.Thread(target=go, args=(i, job)) for i, job in enumerate(jobs)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=180)
    return out


def _request_line_consistent(db, line_id):
    """Số đã lên đơn của dòng yêu cầu bằng tổng mối nối còn sống; số còn chờ không âm."""
    from app.modules.production.model import (
        ProductionOrder,
        ProductionOrderLine,
        ProductionOrderLineRequest,
        ProductionRequestLine,
    )
    from app.modules.production.recompute import waiting_qty
    from sqlalchemy import func

    db.expire_all()
    line = db.get(ProductionRequestLine, line_id)
    linked = (db.query(func.coalesce(func.sum(ProductionOrderLineRequest.qty), 0))
              .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
              .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
              .filter(ProductionOrderLineRequest.request_line_id == line_id, ProductionOrder.status != 180).scalar())
    assert D(str(linked)) == (line.qty_ordered or D(0)), (linked, line.qty_ordered)
    assert waiting_qty(line) >= 0
    return line


def test_nl02_hai_nguoi_cung_tach_mot_dong_sang_hai_don(mysql):  # noqa: F811
    from app.modules.production import order_service
    from app.modules.production.model import ProductionOrder, ProductionOrderLine

    w = _world(mysql)
    oid = _make_order(mysql, w, [{"request_line_id": None, "product_id": w.p1, "qty_ordered": "10"},
                                 {"request_line_id": None, "product_id": w.p2, "qty_ordered": "20"},
                                 {"request_line_id": None, "product_id": w.p1, "qty_ordered": "30"}])
    with mysql() as db:
        ids = [r[0] for r in db.query(ProductionOrderLine.id).filter_by(order_id=oid).order_by(ProductionOrderLine.line_no)]

    def job(db):
        return order_service.split_order(db, db.get(ProductionOrder, oid), [ids[1]], None, _user(db, w.a2)).id

    results = _run(mysql, [job, job])
    assert sorted(kind for kind, _ in results) == ["4xx", "ok"], results
    with mysql() as db:
        owners = [r[0] for r in db.query(ProductionOrderLine.order_id).filter(ProductionOrderLine.id == ids[1])]
        assert len(owners) == 1 and owners[0] != oid, "dòng nằm đúng một đơn, không nhân đôi"
        assert db.get(ProductionOrder, oid).line_count == 2


def test_nl04_bo_phan_con_lai_trong_luc_nguoi_khac_len_don(mysql):  # noqa: F811
    from app.modules.production import order_service
    from app.modules.production.model import ProductionRequestLine

    w = _world(mysql)
    _make_order(mysql, w, [{"request_line_id": w.req_line, "product_id": w.p1, "qty_ordered": "4000"}])

    def skip(db):
        return order_service.skip_request_line(db, db.get(ProductionRequestLine, w.req_line), "Chỉ cần 4.000",
                                               _user(db, w.a3))

    def create(db):
        return order_service.save_order(db, None, _order_body(w, "1000"), _user(db, w.a2))[0].id

    results = _run(mysql, [skip, create])
    assert all(kind in ("ok", "4xx") for kind, _ in results), results
    with mysql() as db:
        _request_line_consistent(db, w.req_line)


def test_nl04_hoan_lai_trong_luc_nguoi_khac_len_don(mysql):  # noqa: F811
    from app.modules.production import order_service
    from app.modules.production.model import ProductionRequestLine

    w = _world(mysql)
    _make_order(mysql, w, [{"request_line_id": w.req_line, "product_id": w.p1, "qty_ordered": "4000"}])
    with mysql() as db:
        order_service.skip_request_line(db, db.get(ProductionRequestLine, w.req_line), "Chỉ cần 4.000", _user(db, w.a3))

    def restore(db):
        return order_service.restore_request_line(db, db.get(ProductionRequestLine, w.req_line), _user(db, w.a3))

    def create(db):
        return order_service.save_order(db, None, _order_body(w, "500"), _user(db, w.a2))[0].id

    results = _run(mysql, [restore, create])
    assert all(kind in ("ok", "4xx") for kind, _ in results), results
    with mysql() as db:
        _request_line_consistent(db, w.req_line)


def _receipt_world(mysql):  # noqa: F811
    from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world

    with mysql() as db:
        w = build_world(db)
        return SimpleNamespace(order_id=w.order.id, line_id=w.line.id, today=w.today.isoformat(), ngc=w.ngc, cty=w.cty,
                               product_id=w.env.chai.id)


def _batch(db, rw, **body):
    from app.modules.production import receipt_service
    from app.modules.production.model import ProductionOrder, ProductionOrderLine
    from app.modules.production.schema import ReceiptBatchIn

    db.expire_all()
    return receipt_service.save_batch(db, db.get(ProductionOrder, rw.order_id), db.get(ProductionOrderLine, rw.line_id),
                                      ReceiptBatchIn(**body), USER)


def _line_matches_receipts(db, rw):
    """Bốn số của dòng bằng cộng `posted_qty` của các lần nhập (thiết kế mục 6)."""
    from app.modules.production.model import ProductionOrderLine, ProductionReceipt

    db.expire_all()
    line = db.get(ProductionOrderLine, rw.line_id)
    rows = db.query(ProductionReceipt).filter_by(order_line_id=rw.line_id).all()
    total = {k: sum((r.posted_qty or D(0)) for r in rows if r.kind == k) for k in range(1, 6)}
    assert line.qty_produced == total[1] + total[2] + total[3], (line.qty_produced, total)
    assert line.qty_received == total[4] - total[5], (line.qty_received, total)
    assert line.qty_returned == total[5]
    return line


def _on_hand(db, rw, warehouse_id):
    from app.modules.stock.model import StockBalance
    from sqlalchemy import func

    db.expire_all()
    return D(str(db.query(func.coalesce(func.sum(StockBalance.qty), 0))
                 .filter(StockBalance.warehouse_id == warehouse_id, StockBalance.product_id == rw.product_id).scalar()))


def test_nl05_mo_lai_don_trong_luc_luu_lan_nhap(mysql):  # noqa: F811
    from app.modules.production import order_service
    from app.modules.production.model import ProductionOrder

    rw = _receipt_world(mysql)
    with mysql() as db:
        _batch(db, rw, create=[{"kind": 1, "doc_date": rw.today, "qty": "1000"},
                               {"kind": 4, "doc_date": rw.today, "qty": "1000"}])
        order_service.close_order(db, db.get(ProductionOrder, rw.order_id), "Đủ", USER)

    def reopen(db):
        return order_service.reopen_order(db, db.get(ProductionOrder, rw.order_id), USER)

    def save(db):
        return _batch(db, rw, create=[{"kind": 1, "doc_date": rw.today, "qty": "10"}])["summary"]

    results = _run(mysql, [reopen, save])
    assert all(kind in ("ok", "4xx") for kind, _ in results), results
    assert results[0][0] == "ok"
    with mysql() as db:
        _line_matches_receipts(db, rw)


def test_nl06_nhan_ve_va_tra_hang_cung_luc_mot_dong(mysql):  # noqa: F811
    rw = _receipt_world(mysql)
    with mysql() as db:
        _batch(db, rw, create=[{"kind": 1, "doc_date": rw.today, "qty": "3000"},
                               {"kind": 4, "doc_date": rw.today, "qty": "2000"}])

    def bring_home(db):
        return _batch(db, rw, create=[{"kind": 4, "doc_date": rw.today, "qty": "500"}])["summary"]

    def give_back(db):
        return _batch(db, rw, create=[{"kind": 5, "doc_date": rw.today, "qty": "300"}])["summary"]

    results = _run(mysql, [bring_home, give_back])
    assert all(kind == "ok" for kind, _ in results), results
    with mysql() as db:
        line = _line_matches_receipts(db, rw)
        assert line.qty_received == D("2200") and line.qty_returned == D("300")
        assert _on_hand(db, rw, rw.ngc) == D("800") and _on_hand(db, rw, rw.cty) == D("2200")


def test_t44_day_3000_20_60_2000_100_tren_mysql(mysql):  # noqa: F811
    """T44: nhập thành phẩm 3.000, mẫu 20, dư 60, nhận về 2.000, trả lại 100; sau từng bước so tồn hai kho và số của dòng, đơn."""
    from app.modules.production.model import ProductionOrder

    rw = _receipt_world(mysql)
    steps = [(1, "3000", (D("3000"), D("0"))), (2, "20", (D("3020"), D("0"))), (3, "60", (D("3080"), D("0"))),
             (4, "2000", (D("1080"), D("2000"))), (5, "100", (D("1180"), D("1900")))]
    for kind, qty, (ngc_want, cty_want) in steps:
        with mysql() as db:
            out = _batch(db, rw, create=[{"kind": kind, "doc_date": rw.today, "qty": qty}])
            assert out["summary"]["failed"] == 0, out
            line = _line_matches_receipts(db, rw)
            assert (_on_hand(db, rw, rw.ngc), _on_hand(db, rw, rw.cty)) == (ngc_want, cty_want), (kind, qty)
            order = db.get(ProductionOrder, rw.order_id)
            assert order.qty_produced_total == line.qty_produced and order.qty_received_total == line.qty_received
    with mysql() as db:
        line = _line_matches_receipts(db, rw)
        assert (line.qty_produced, line.qty_received, line.qty_returned) == (D("3080"), D("1900"), D("100"))


def test_hai_nguoi_cung_luu_giam_nhan_ve_va_them_tra_hang(mysql):  # noqa: F811
    """Ca Agent 4 (28/12) với hai người: kho công ty có sẵn 1.000 cùng mã của đơn khác; đơn nhập 600, nhận về 400, trả 100.
    Người A giảm nhận về còn 150, người B thêm trả 200: riêng từng người thì được, cùng lúc thì đúng một người bị chặn,
    và Đã nhận về không âm."""
    from app.modules.production.model import ProductionReceipt
    from kho_factory import receipt as stock_receipt
    from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world

    with mysql() as db:
        w = build_world(db)
        stock_receipt(w.env, "1000", warehouse_id=w.cty)
        rw = SimpleNamespace(order_id=w.order.id, line_id=w.line.id, today=w.today.isoformat(), ngc=w.ngc, cty=w.cty,
                             product_id=w.env.chai.id)
    with mysql() as db:
        _batch(db, rw, create=[{"kind": 1, "doc_date": rw.today, "qty": "600"},
                               {"kind": 4, "doc_date": rw.today, "qty": "400"},
                               {"kind": 5, "doc_date": rw.today, "qty": "100"}])
        home_id = db.query(ProductionReceipt.id).filter_by(order_line_id=rw.line_id, kind=4).scalar()

    def reduce_home(db):
        return _batch(db, rw, update=[{"id": home_id, "qty": "150"}])["summary"]

    def add_return(db):
        return _batch(db, rw, create=[{"kind": 5, "doc_date": rw.today, "qty": "200"}])["summary"]

    results = _run(mysql, [reduce_home, add_return])
    assert sorted(kind for kind, _ in results) == ["4xx", "ok"], results
    with mysql() as db:
        line = _line_matches_receipts(db, rw)
        assert line.qty_received >= 0 and line.qty_returned <= line.qty_received + line.qty_returned
