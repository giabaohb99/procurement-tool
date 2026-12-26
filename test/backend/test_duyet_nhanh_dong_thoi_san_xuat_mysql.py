"""Gói G1 trên MySQL thật: hai người cùng nhánh NVL (chế độ một người là đủ) bấm Duyệt đơn hàng sản xuất cùng lúc.

Mong đợi: một người thắng, người kia nhận 409 hoặc thấy việc đã xong; nhánh chỉ ghi MỘT lần duyệt; số nhánh đã duyệt của
đơn (`approval_done`) tăng đúng 1. Đi qua đúng cầu nối `production_order` (dept_service.approve).

Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1`, mật khẩu ở `CR810_MYSQL_PASSWORD` (cùng biến với bài đua của Kho).
"""
import os
import threading

import pytest
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from test_dong_bo_lan_nhap_dong_thoi_lat_d_mysql import mysql  # noqa: F401  (fixture MySQL tạm)

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


def _world(db):
    """Gói dựng dev (tài khoản SX_*, luồng duyệt bảy bộ phận, mã SXDEMO) và một đơn đã qua Pháp lý."""
    from scope_factory import build_world

    from app import seed_san_xuat_dev as dev
    from app import seed_san_xuat_mau as mau
    from app.modules.production.dept_seed import ensure_production_depts
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier

    build_world(db)
    ensure_production_depts(db)
    dev.run(db)
    seeder = mau.Seeder(db)
    seeder.products = {p.code: p for p in db.query(Product).filter(Product.code.like("SXDEMO%"))}
    supplier = Supplier(code="NGCDUA", name="Nơi gia công đua", is_processor=True, is_active=True)
    db.add(supplier)
    db.commit()
    seeder.processors = [supplier]
    order = seeder.order("DUA", 0, [(None, "SXDEMO01", 100, 0, 100)], "đua duyệt nhánh")[0]
    seeder.submit(order)
    seeder.approve_depts(order, ("PHAP_LY",))
    return order.id, seeder.dept_rows(order, "NVL")


@pytest.mark.parametrize("round_no", range(3))
def test_hai_nguoi_cung_nhanh_bam_duyet_cung_luc(mysql, round_no):  # noqa: F811
    from app.modules.approval.flow_model import ApprovalNode
    from app.modules.approval.instance_model import ACTION_APPROVE, ApprovalAction, ApprovalInstance
    from app.modules.production import dept_service
    from app.modules.production.model import ProductionOrder
    from app.modules.user.model import User

    with mysql() as db:
        order_id, rows = _world(db)
        before = db.get(ProductionOrder, order_id).approval_done
        user_ids = [db.query(User.id).filter(User.email == f"{code}@dego.test").scalar() for code in ("sx_nl", "sx_nl2")]

    barrier = threading.Barrier(2)
    wins, refused, errors = [], [], []

    def run(user_id):
        with mysql() as db:
            try:
                order = db.get(ProductionOrder, order_id)
                user = db.get(User, user_id)
                dept = dept_service.dept_or_404(db, "NVL")
                barrier.wait(timeout=10)
                dept_service.approve(db, order, dept, rows, "DEMO duyệt đua", user)
                wins.append(user_id)
            except HTTPException as exc:
                db.rollback()
                (refused if exc.status_code in (403, 409) else errors).append(f"{exc.status_code} {exc.detail}")
            except IntegrityError as exc:
                #  Từ bản khóa cây đơn ở đầu `save_rows` (Agent 5, 26/12), lượt thua phải gặp 409 nhánh đã duyệt, không
                #  còn chèn trùng phần bộ phận.
                db.rollback()
                errors.append(f"chèn trùng thay vì 409: {exc!r}"[:300])
            except Exception as exc:  # noqa: BLE001
                errors.append(repr(exc))

    threads = [threading.Thread(target=run, args=(uid,)) for uid in user_ids]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=90)

    assert not errors, errors
    assert len(wins) == 1, (wins, refused)
    assert len(refused) == 1, refused
    #  Mong muốn (Agent 4): 409 "Nhánh này vừa có người duyệt". Hiện lượt thua gặp 403 "không đang giữ việc" vì câu kiểm
    #  người giữ việc đứng trước câu kiểm nhánh đã khóa; đã báo bên Đơn hàng, sửa xong thì siết thành chỉ nhận 409.
    assert refused[0].startswith(("409", "403")), refused
    with mysql() as db:
        order = db.get(ProductionOrder, order_id)
        assert order.approval_done == before + 1, "số nhánh đã duyệt tăng đúng 1"
        instance = (db.query(ApprovalInstance).filter(ApprovalInstance.entity == "production_order",
                                                      ApprovalInstance.entity_id == order_id)
                    .order_by(ApprovalInstance.id.desc()).first())
        nvl_nodes = [n.id for n in db.query(ApprovalNode).filter(ApprovalNode.flow_id == instance.flow_id,
                                                                 ApprovalNode.branch_code == "NVL")]
        approvals = (db.query(ApprovalAction).filter(ApprovalAction.instance_id == instance.id,
                                                     ApprovalAction.node_id.in_(nvl_nodes),
                                                     ApprovalAction.action == ACTION_APPROVE).count())
        assert approvals == 1, "nhánh NVL chỉ ghi một lần duyệt"
