"""Hợp đồng 0.9 trên MySQL thật (ONLY_FULL_GROUP_BY, câu con tương quan): gói chi tiết yêu cầu (đồng bộ từ đơn), danh sách yêu
cầu (ngày dự kiến), gói đơn và popup dòng đơn chạy được và ra đúng số. Mặc định BỎ QUA; chạy khi đặt `CR810_MYSQL=1`,
`CR810_MYSQL_PASSWORD`, `CR810_MYSQL_HOST`.
"""
import os
from datetime import timedelta

import pytest
from test_dong_thoi_ghi_don_mysql import _make_order, _world
from test_nhap_kho_dong_thoi_mysql import mysql  # noqa: F401

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


def test_doc_goi_yeu_cau_va_don_tren_mysql(mysql):  # noqa: F811
    from app.modules.production import order_query, receipt_service, request_query
    from app.modules.production.model import ProductionOrder, ProductionOrderLine, ProductionRequest

    w = _world(mysql)
    oid = _make_order(mysql, w, [{"request_line_id": w.req_line, "product_id": w.p1, "qty_ordered": "3000",
                                  "label_approval": 1, "label_plan_ref": "NH-12"}])
    with mysql() as db:
        order = db.get(ProductionOrder, oid)
        line = db.query(ProductionOrderLine).filter_by(order_id=oid).one()
        req = db.get(ProductionRequest, w.req_id)
        assert (line.label_approval, line.label_plan_ref) == (1, "NH-12"), "người lập đơn có quyền ghi thì ghi luôn bốn ô"
        order.expected_date = order.order_date + timedelta(days=40)
        db.commit()
        detail = request_query.detail(db, req, lambda lines: {}, can_open_order=True)
        synced = detail["lines"][0]
        assert synced["order_count"] == 1 and synced["label_approval_text"] == "Đã duyệt"
        assert synced["label_plan_text"] == f"{order.code}: NH-12" and synced["orders"][0]["order_id"] == oid
        items = request_query._list_items(db, [req])
        assert items[0]["expected_date"] == order.expected_date
        out = order_query.detail(db, order, lambda lines: {})
        assert out["lines"][0]["request_info"]["request_code"] == req.code and out["last_return_date"] is None
        found = receipt_service.line_base(db, order, line.id)
        assert found[1]["label_plan_ref"] == "NH-12" and found[1]["request_info"]["request_kind"] == 1
