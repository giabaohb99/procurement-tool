"""Lộ đơn giá gia công ở thẻ Lịch sử thao tác (rà của Agent 2, A1): người thiếu `production_price.read` không thấy số tiền ở
nhật ký của đơn, kể cả dòng đã ghi trước đây (che lúc đọc); vẫn thấy ai sửa lúc nào. Người có quyền thấy đủ."""
from app.core import change_log_read_policy as pol
from app.modules.audit.model import AuditLog
from hdld_factory import client_as  # noqa: F401
from san_xuat_factory import coordinator, data, sx  # noqa: F401
from test_don_hang_san_xuat_lat_c import _approved_request, _create_order

PRICE_LINE = "Đơn giá gia công dòng 1 (SP1): (trống) -> 1000"


def test_nguoi_thieu_quyen_don_gia_khong_thay_so_tien_o_nhat_ky_don(sx):
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    #  Dòng nhật ký kiểu cũ đã nằm trong bảng (ghi trước bản sửa): phải che lúc đọc.
    sx.db.add(AuditLog(entity="production_order", entity_id=oid, action="update", message=PRICE_LINE, created_by=0))
    sx.db.commit()
    cv = coordinator(sx.world, "a2")                       # SX_CV: không có production_price
    cv2 = coordinator(sx.world, "a3")
    sx.world.grant("a3", "production_price", "company", actions=("read", "write"))   # SX_CV2
    params = {"entity": "production_order", "entity_id": oid}

    hidden = data(sx.client_as(cv).get("/api/audit-logs", params=params))
    row = next(r for r in hidden if r["message"].startswith("Sửa đơn giá gia công"))
    assert "1000" not in row["message"] and row["by"] is not None and row["at"]
    assert not any("1000" in (r["message"] or "") for r in hidden)
    assert data(sx.client_as(cv).get("/api/audit-logs", params={**params, "search": "1000"})) == []

    shown = data(sx.client_as(cv2).get("/api/audit-logs", params=params))
    assert any(r["message"] == PRICE_LINE for r in shown), "người có production_price.read thấy đủ"


def test_dong_thay_doi_don_gia_bi_che_gia_tri_khi_thieu_quyen():
    row = {"table_name": "tab_production_order_line", "op": 2, "field": "unit_price", "before_value": None,
           "after_value": "1000.0000", "snapshot_json": None, "is_masked": False}
    out = pol.mask_change_row(dict(row), frozenset())
    assert out["after_value"] is None and out["is_masked"]
    assert pol.mask_change_row(dict(row), frozenset({("production_price", "read")}))["after_value"] == "1000.0000"
    assert pol.audit_message_for_viewer("update", "Sửa đơn: ghi chú", frozenset()) == "Sửa đơn: ghi chú", \
        "câu khác không bị đụng"


def test_the_cong_no_chi_cho_quyen_don_gia(sx):
    """Hướng A (A1 chốt 26/12): thẻ Công nợ trên đơn chỉ cho người có `production_price.read`; người khác 403."""
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    cv = coordinator(sx.world, "a2")
    assert sx.client_as(cv).get(f"/api/production-orders/{oid}/payables").status_code == 403
    assert sx.client_as(cv).get(f"/api/production-orders/{oid}/payment-request-prefill").status_code == 403
    cv2 = coordinator(sx.world, "a3")
    sx.world.grant("a3", "production_price", "company", actions=("read", "write"))
    card = data(sx.client_as(cv2).get(f"/api/production-orders/{oid}/payables"))
    assert "unit_price" in card["lines"][0] and card["can_create_payment_request"] is False


def test_put_don_ghi_don_gia_cung_bi_che_o_nhat_ky(sx):
    """Rà Agent 3 (hợp đồng 0.9): PUT đơn nháp ghi đơn giá thì câu lịch sử đúng khuôn *Đơn giá gia công dòng ...* để bị che."""
    from test_don_hang_san_xuat_lat_c import _order_body

    from app.modules.production.model import ProductionOrderLine

    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    line_id = sx.db.query(ProductionOrderLine.id).filter_by(order_id=oid).scalar()
    cv2 = coordinator(sx.world, "a3")
    sx.world.grant("a3", "production_price", "company", actions=("read", "write"))
    body = _order_body(sx, [lid], "5000")
    body["lines"][0].update({"id": line_id, "unit_price": "1234"})
    data(sx.client_as(cv2).put(f"/api/production-orders/{oid}", json=body))
    params = {"entity": "production_order", "entity_id": oid}
    shown = data(sx.client_as(cv2).get("/api/audit-logs", params=params))
    assert any(r["message"] == "Đơn giá gia công dòng 1 (SXA01): (trống) -> 1.234" for r in shown)
    hidden = data(sx.client_as(coordinator(sx.world, "a2")).get("/api/audit-logs", params=params))
    assert not any("1.234" in (r["message"] or "") or "1234" in (r["message"] or "") for r in hidden)


OLD_COMBINED = "Dòng 1 (SXA01): Đơn giá gia công: (trống) → 1.234; Dự trù nhãn: (trống) → NH-12"


def test_cau_gia_kieu_cu_gop_nhieu_thay_doi_chi_che_doan_gia(sx):
    """Câu lịch sử đã ghi trên dev trước eca5d17bf (A1 29/12): che đoạn đơn giá, phần còn lại vẫn đọc được; ô tìm không ra."""
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    sx.db.add(AuditLog(entity="production_order", entity_id=oid, action="update", message=OLD_COMBINED, created_by=0))
    sx.db.commit()
    cv = coordinator(sx.world, "a2")
    cv2 = coordinator(sx.world, "a3")
    sx.world.grant("a3", "production_price", "company", actions=("read", "write"))
    params = {"entity": "production_order", "entity_id": oid}
    hidden = data(sx.client_as(cv).get("/api/audit-logs", params=params))
    row = next(r for r in hidden if r["message"].startswith("Dòng 1 (SXA01)"))
    assert row["message"] == ("Dòng 1 (SXA01): Đơn giá gia công: (không đủ quyền xem số tiền); Dự trù nhãn: (trống) → "
                              "NH-12")
    assert data(sx.client_as(cv).get("/api/audit-logs", params={**params, "search": "1.234"})) == []
    shown = data(sx.client_as(cv2).get("/api/audit-logs", params=params))
    assert any(r["message"] == OLD_COMBINED for r in shown)
    assert pol.audit_message_for_viewer("update", "Đơn giá gia công: 5 → 6", frozenset()) == \
        "Đơn giá gia công: (không đủ quyền xem số tiền)"


def test_khoan_cong_no_tra_id_phieu_nhap(sx):
    """Agent 6, A1 30/12: mỗi khoản trả `stock_doc_id`, `receipt_id`, `order_line_id` để màn bấm mở phiếu nhập."""
    from decimal import Decimal

    from app.modules.production import payable_service
    from app.modules.production.model import ProductionOrder, ProductionOrderLine, ProductionReceipt

    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one()
    line.unit_price = Decimal("1000")
    receipt = ProductionReceipt(order_id=oid, order_line_id=line.id, receipt_no=1, kind=1, doc_date=line.created_at.date(),
                                qty=Decimal("10"), posted_qty=Decimal("10"), state=2)
    sx.db.add(receipt)
    sx.db.flush()
    payable_service.sync_payables(sx.db, [line.id])
    sx.db.commit()
    card = payable_service.card(sx.db, sx.db.get(ProductionOrder, oid))
    entry = card["entries"][0]
    assert (entry["receipt_id"], entry["order_line_id"]) == (receipt.id, line.id) and "stock_doc_id" in entry
