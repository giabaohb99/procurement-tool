"""Plan điều 61 L25 trên MySQL thật: hai người cùng bấm Lưu (hoặc Gửi duyệt) một phiếu với cùng `content_version` đã đọc thì đúng một
lượt qua, lượt kia 409; không lượt nào 500, không khóa chéo. Mặc định BỎ QUA; chạy khi đặt `CR810_MYSQL=1`,
`CR810_MYSQL_PASSWORD`, `CR810_MYSQL_HOST`.
"""
import os
from decimal import Decimal

import pytest
from test_dong_thoi_ghi_don_mysql import _make_order, _order_body, _user, _world
from test_nhap_kho_dong_thoi_mysql import mysql  # noqa: F401
from test_nhieu_luong_con_lai_san_xuat_mysql import _run

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


def _order_seen(mysql, oid):  # noqa: F811
    from app.modules.production.model import ProductionOrder

    with mysql() as db:
        return db.get(ProductionOrder, oid).content_version


def test_hai_nguoi_cung_luu_mot_don_cung_ban_doc(mysql):  # noqa: F811
    from app.modules.production import order_service
    from app.modules.production.model import ProductionOrderLine

    w = _world(mysql)
    oid = _make_order(mysql, w, [{"request_line_id": None, "product_id": w.p1, "qty_ordered": "10"}])
    seen = _order_seen(mysql, oid)

    def job(qty):
        def run(db):
            from app.modules.production.model import ProductionOrder

            body = _order_body(w, qty, request_line=False)
            body.content_version = seen
            order_service.save_order(db, db.get(ProductionOrder, oid), body, _user(db, w.a2))
            return qty
        return run

    out = _run(mysql, [job("20"), job("30")])
    assert sorted(kind for kind, _ in out) == ["4xx", "ok"], out
    assert [v for kind, v in out if kind == "4xx"] == [409]
    winner = next(v for kind, v in out if kind == "ok")
    with mysql() as db:
        (line,) = db.query(ProductionOrderLine).filter_by(order_id=oid).all()
        assert line.qty_ordered == Decimal(winner), "đơn giữ đúng bản của lượt qua"
    assert _order_seen(mysql, oid) == seen + 1


def test_mot_nguoi_luu_mot_nguoi_gui_duyet_cung_ban_doc(mysql):  # noqa: F811
    from app.modules.production import order_service
    from app.modules.production.model import ProductionOrder

    w = _world(mysql)
    oid = _make_order(mysql, w, [{"request_line_id": None, "product_id": w.p1, "qty_ordered": "10"}])
    seen = _order_seen(mysql, oid)

    def save(db):
        body = _order_body(w, "40", request_line=False)
        body.content_version = seen
        order_service.save_order(db, db.get(ProductionOrder, oid), body, _user(db, w.a2))
        return "save"

    def submit(db):
        order_service.submit_order(db, db.get(ProductionOrder, oid), _user(db, w.a2), seen)
        return "submit"

    out = _run(mysql, [save, submit])
    #  Thế giới này chưa khai luồng duyệt: Gửi duyệt trả `no_flow`, không đổi gì, nên nếu nó chạy trước thì lượt Lưu sau vẫn
    #  đúng số và qua. Lưu chạy trước thì số tăng và Gửi duyệt nhận 409. Không lượt nào được 500 hay khóa chéo.
    kinds = {name: kind for name, kind in zip(("save", "submit"), (k for k, _ in out))}
    assert "error" not in kinds.values(), out
    assert kinds["save"] == "ok", out
    assert kinds["submit"] == "ok" or out[1] == ("4xx", 409), out
    assert _order_seen(mysql, oid) == seen + 1
