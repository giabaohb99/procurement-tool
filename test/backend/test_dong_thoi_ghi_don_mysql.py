"""Nhiều người cùng lúc trên các đường ghi của đơn (điều kiện xong, mục kiểm nhiều người cùng lúc), MySQL thật:
lên đơn cùng một dòng yêu cầu, tách cùng một đơn, bỏ phần còn lại cùng một dòng, đóng cùng một đơn.

Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1`, `CR810_MYSQL_PASSWORD`, `CR810_MYSQL_HOST`.
"""
import os
import threading
from datetime import date
from decimal import Decimal

import pytest
from fastapi import HTTPException

from test_nhap_kho_dong_thoi_mysql import mysql  # noqa: F401

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


class _Instance:
    updated_by = 0
    finish_reason = ""


def _world(mysql):  # noqa: F811
    """Thế giới mẫu, danh mục, một yêu cầu đã duyệt dòng 5.000; a2 là Chuyên viên, a3 là Quản lý."""
    from types import SimpleNamespace

    from scope_factory import build_world
    from san_xuat_factory import build_catalog

    from app.modules.production import request_approval_bridge as bridge
    from app.modules.production.model import ProductionRequest, ProductionRequestLine

    with mysql() as db:
        world = build_world(db)
        cat = build_catalog(db)
        world.grant("a2", "production_order", "company", actions=("read", "create", "write", "approve"))
        world.grant("a3", "production_order", "all", actions=("read", "create", "write", "approve", "cancel"))
        for key in ("a2", "a3"):
            world.grant(key, "production_request", "company", actions=("read",))
        req = ProductionRequest(company_id=world.co["A"], brand_id=cat.brand.id, request_date=date.today(),
                                requester_id=world.emp["a1"], department_id=world.dept["A.kt"], status=10)
        db.add(req)
        db.flush()
        req.code = f"YCSX{req.id:05d}"
        db.add(ProductionRequestLine(request_id=req.id, line_no=1, product_id=cat.p1.id, product_code=cat.p1.code,
                                     pack_size=100, qty_carton=Decimal(50), qty=Decimal(5000)))
        db.commit()
        bridge._on_approved(db, req.id, _Instance())
        line_id = db.query(ProductionRequestLine.id).filter_by(request_id=req.id).scalar()
        return SimpleNamespace(co=world.co["A"], ngc=cat.ngc.id, p1=cat.p1.id, p2=cat.p2.id, req_id=req.id,
                               req_line=line_id, a2=world.user_id("a2"), a3=world.user_id("a3"))


def _run(mysql, jobs):  # noqa: F811
    """Chạy các việc cùng lúc, mỗi việc một phiên. Trả danh sách (kết quả hoặc lỗi)."""
    barrier = threading.Barrier(len(jobs))
    out = [None] * len(jobs)

    def go(index, job):
        with mysql() as db:
            try:
                barrier.wait(timeout=10)
                out[index] = ("ok", job(db))
            except HTTPException as exc:
                db.rollback()
                out[index] = ("http", exc.status_code)
            except Exception as exc:   # noqa: BLE001
                db.rollback()
                out[index] = ("error", repr(exc))

    threads = [threading.Thread(target=go, args=(i, job)) for i, job in enumerate(jobs)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=120)
    return out


def _user(db, user_id):
    from app.modules.user.model import User

    return db.get(User, user_id)


def _order_body(w, qty, product=None, request_line=True):
    from app.modules.production.schema import OrderIn

    return OrderIn(company_id=w.co, processor_id=w.ngc, order_date=date.today(), note="", lines=[
        {"request_line_id": w.req_line if request_line else None, "product_id": product or w.p1, "qty_ordered": qty}])


def _make_order(mysql, w, lines):  # noqa: F811
    from app.modules.production import order_service
    from app.modules.production.schema import OrderIn

    with mysql() as db:
        order, _, _ = order_service.save_order(db, None, OrderIn(
            company_id=w.co, processor_id=w.ngc, order_date=date.today(), note="", lines=lines), _user(db, w.a2))
        return order.id


def test_hai_nguoi_cung_len_don_mot_dong_yeu_cau(mysql):  # noqa: F811
    """Không chặn, nhưng người sau phải thấy số người trước đã lên: đúng một lượt nhắc vượt số, số đã lên đơn 10.000."""
    from app.modules.production import order_service
    from app.modules.production.model import ProductionRequestLine

    w = _world(mysql)

    def job(db):
        _, warnings, _ = order_service.save_order(db, None, _order_body(w, "5000"), _user(db, w.a2))
        return [x["code"] for x in warnings]

    results = _run(mysql, [job, job])
    assert all(kind == "ok" for kind, _ in results), results
    assert sorted(len(codes) for _, codes in results) == [0, 1], results
    with mysql() as db:
        assert db.get(ProductionRequestLine, w.req_line).qty_ordered == Decimal("10000")


def test_hai_nguoi_cung_bo_phan_con_lai_mot_dong(mysql):  # noqa: F811
    from app.modules.production import order_service
    from app.modules.production.model import ProductionRequestLine

    w = _world(mysql)
    _make_order(mysql, w, [{"request_line_id": w.req_line, "product_id": w.p1, "qty_ordered": "4000"}])

    def job(db):
        order_service.skip_request_line(db, db.get(ProductionRequestLine, w.req_line), "Chỉ cần 4.000", _user(db, w.a2))
        return True

    results = _run(mysql, [job, job])
    assert sorted(kind for kind, _ in results) == ["http", "ok"], results
    with mysql() as db:
        assert db.get(ProductionRequestLine, w.req_line).qty_skipped == Decimal("1000"), "bỏ đúng một lần"


def test_hai_nguoi_cung_dong_mot_don(mysql):  # noqa: F811
    from app.modules.production import order_service
    from app.modules.production.model import ProductionOrder, ProductionOrderLine

    w = _world(mysql)
    oid = _make_order(mysql, w, [{"request_line_id": w.req_line, "product_id": w.p1, "qty_ordered": "5000"}])
    with mysql() as db:
        line = db.query(ProductionOrderLine).filter_by(order_id=oid).one()
        line.qty_received = line.qty_produced = Decimal("1000")
        db.commit()

    def job(db):
        order_service.close_order(db, db.get(ProductionOrder, oid), "Nơi gia công ngừng", _user(db, w.a2))
        return True

    results = _run(mysql, [job, job])
    assert sorted(kind for kind, _ in results) == ["http", "ok"], results


def test_hai_nguoi_cung_tach_mot_don(mysql):  # noqa: F811
    """Ba dòng, hai người tách hai dòng khác nhau sang đơn mới cùng lúc: cả hai được, đơn gốc còn đúng một dòng số 1."""
    from app.modules.production import order_service
    from app.modules.production.model import ProductionOrder, ProductionOrderLine

    w = _world(mysql)
    oid = _make_order(mysql, w, [{"request_line_id": None, "product_id": w.p1, "qty_ordered": "10"},
                                 {"request_line_id": None, "product_id": w.p2, "qty_ordered": "20"},
                                 {"request_line_id": None, "product_id": w.p1, "qty_ordered": "30"}])
    with mysql() as db:
        ids = [r[0] for r in db.query(ProductionOrderLine.id).filter_by(order_id=oid).order_by(ProductionOrderLine.line_no)]

    def job_for(line_id):
        def job(db):
            target = order_service.split_order(db, db.get(ProductionOrder, oid), [line_id], None, _user(db, w.a2))
            return target.id
        return job

    results = _run(mysql, [job_for(ids[1]), job_for(ids[2])])
    assert all(kind == "ok" for kind, _ in results), results
    with mysql() as db:
        left = db.query(ProductionOrderLine).filter_by(order_id=oid).all()
        assert [(ln.id, ln.line_no) for ln in left] == [(ids[0], 1)]
        assert db.get(ProductionOrder, oid).line_count == 1
        for _, target_id in results:
            assert db.get(ProductionOrder, target_id).line_count == 1
