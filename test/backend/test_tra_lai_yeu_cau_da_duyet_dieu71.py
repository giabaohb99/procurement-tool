"""Plan Sản xuất điều 71 (hợp đồng 5.6 bản 0.7): Trưởng phòng Kinh doanh trả lại yêu cầu đã duyệt, chưa lên đơn; đã có đơn
chưa hủy thì không được. Dữ liệu giả."""
from app.core.production_codes import ProductionRequestStatus as RS
from app.modules.audit.model import AuditLog
from san_xuat_factory import (REQ_URL, ORDER_URL, client_as, data, field_errors, lines_of, manager,  # noqa: F401, F811
                              request_row, sx)
from test_don_hang_san_xuat_lat_c import _approved_request, _create_order


def _head(sx):
    """Trưởng phòng KD: duyệt yêu cầu của phòng (vai mẫu `mfg_sales_head`)."""
    sx.world.grant("a2", "production_request", "dept", actions=("read", "approve"))
    sx.db.commit()
    return sx.client_as(sx.world.actor("a2"))


def test_tra_lai_yeu_cau_da_duyet_chua_len_don(sx):
    rid, (lid,) = _approved_request(sx)
    head = _head(sx)
    view = data(head.get(f"{REQ_URL}/{rid}"))
    assert view["actions"]["can_return_approved"] is True
    assert lines_of(sx.db, rid)[0].is_open, "trước khi trả lại: dòng ở thẻ Chờ lên đơn"
    assert field_errors(head.post(f"{REQ_URL}/{rid}/return-approved", json={"reason": " "})) == ["reason"]
    out = data(head.post(f"{REQ_URL}/{rid}/return-approved", json={"reason": "Sai số lượng, sửa lại"}))
    assert out["status"] == RS.RETURNED and out["actions"]["can_return_approved"] is False
    sx.db.expire_all()
    assert request_row(sx.db, rid).decision_reason == "Sai số lượng, sửa lại"
    assert not lines_of(sx.db, rid)[0].is_open, "dòng rời thẻ Chờ lên đơn"
    assert sx.db.query(AuditLog).filter(AuditLog.entity == "production_request", AuditLog.entity_id == rid,
                                        AuditLog.action == "return").count() == 1
    assert head.post(f"{REQ_URL}/{rid}/return-approved", json={"reason": "lần hai"}).status_code == 409


def test_da_co_don_chua_huy_thi_khong_tra_lai_huy_don_xong_thi_duoc(sx):
    rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    head = _head(sx)
    assert data(head.get(f"{REQ_URL}/{rid}"))["actions"]["can_return_approved"] is False
    res = head.post(f"{REQ_URL}/{rid}/return-approved", json={"reason": "Đổi ý"})
    assert res.status_code == 409
    a3 = sx.client_as(manager(sx.world, "a3"))
    data(a3.post(f"{ORDER_URL}/{oid}/status", json={"status": 180, "reason": "Khách hủy"}))
    assert request_row(sx.db, rid).status == RS.APPROVED, "hủy đơn chưa nhận gì: yêu cầu về đã duyệt"
    data(head.post(f"{REQ_URL}/{rid}/return-approved", json={"reason": "Đổi ý"}))


def test_kinh_doanh_khong_co_duyet_thi_khong_tra_lai(sx):
    rid, _ = _approved_request(sx)
    a1 = sx.client_as(sx.world.actor("a1"))
    assert data(a1.get(f"{REQ_URL}/{rid}"))["actions"]["can_return_approved"] is False
    assert a1.post(f"{REQ_URL}/{rid}/return-approved", json={"reason": "x"}).status_code == 403
