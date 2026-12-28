"""Nút Nhân bản của Yêu cầu và Đơn hàng sản xuất, phần máy chủ (plan điều 58, hợp đồng 8.5).

Ba vai: Kinh doanh (SX_KD), Chuyên viên không có quyền đơn giá (SX_CV), Chuyên viên có đơn giá (SX_CV2); và người khác công ty.
"""
from decimal import Decimal

from app.core.vn_time import vn_today
from app.modules.audit.model import AuditLog
from app.modules.production.model import (
    ProductionOrder,
    ProductionOrderLine,
    ProductionOrderLineRequest,
    ProductionRequest,
    ProductionRequestLine,
)
from hdld_factory import client_as  # noqa: F401
from san_xuat_factory import ORDER_URL, REQ_URL, coordinator, data, sales, sx  # noqa: F401
from test_don_hang_san_xuat_lat_c import _approved_request, _create_order


def _cv2(sx, key="a3"):
    actor = coordinator(sx.world, key)
    sx.world.grant(key, "production_price", "company", actions=("read", "write"))
    return actor


def _messages(sx, entity, oid):
    return [m for (m,) in sx.db.query(AuditLog.message).filter(AuditLog.entity == entity, AuditLog.entity_id == oid)]


def test_kinh_doanh_nhan_ban_yeu_cau_ra_nhap_dung_o_chep_va_o_bo(sx):
    rid, (lid,) = _approved_request(sx)
    src_line = sx.db.get(ProductionRequestLine, lid)
    src_line.label_plan_ref, src_line.semi_plan_ref, src_line.label_approval, src_line.packaging_survey = "N1", "B1", 1, 1
    src_line.note = "ghi chú dòng"
    sx.db.commit()
    c = sx.client_as(sales(sx.world, "a1"))
    res = c.post(f"{REQ_URL}/{rid}/copy")
    assert res.status_code == 201, res.text
    new_id = data(res)["id"]
    sx.db.expire_all()
    new = sx.db.get(ProductionRequest, new_id)
    src = sx.db.get(ProductionRequest, rid)
    assert new.status == 10 and new.request_date == vn_today() and new.code == data(res)["code"]
    assert (new.company_id, new.brand_id) == (src.company_id, src.brand_id)
    (line,) = sx.db.query(ProductionRequestLine).filter_by(request_id=new_id).all()
    assert (line.product_id, line.qty, line.pack_size, line.note) == (src_line.product_id, src_line.qty,
                                                                     src_line.pack_size, "ghi chú dòng")
    assert line.need_date is None and line.label_plan_ref == "" and line.semi_plan_ref == ""
    assert line.label_approval == 0 and line.packaging_survey == 0 and (line.qty_ordered or 0) == 0
    assert any(m.startswith("Nhân bản thành yêu cầu") for m in _messages(sx, "production_request", rid))
    assert any(m.startswith("Nhân bản từ yêu cầu") for m in _messages(sx, "production_request", new_id))
    detail = data(c.get(f"{REQ_URL}/{rid}"))
    assert detail["actions"]["can_copy"] is True and data(c.get(REQ_URL))["can_copy"] is True


def test_nhan_ban_don_khong_gan_yeu_cau_cu_va_chep_don_gia_khi_co_quyen(sx):
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one()
    line.unit_price = Decimal("1000")
    sx.db.commit()
    before = sx.db.get(ProductionRequestLine, lid).qty_ordered
    c = sx.client_as(_cv2(sx))
    res = c.post(f"{ORDER_URL}/{oid}/copy")
    assert res.status_code == 201, res.text
    new_id = data(res)["id"]
    sx.db.expire_all()
    new = sx.db.get(ProductionOrder, new_id)
    assert new.approval_state == 1 and new.order_date == vn_today() and new.sent_date is None
    (nl,) = sx.db.query(ProductionOrderLine).filter_by(order_id=new_id).all()
    assert (nl.product_id, nl.qty_ordered, nl.qty_sample, nl.brand_id) == (line.product_id, line.qty_ordered,
                                                                           line.qty_sample, line.brand_id)
    assert nl.unit_price == Decimal("1000"), "người có quyền đơn giá thì chép đơn giá"
    assert sx.db.query(ProductionOrderLineRequest).filter_by(order_line_id=nl.id).count() == 0, "không gắn yêu cầu cũ"
    assert sx.db.get(ProductionRequestLine, lid).qty_ordered == before, "số đã lên đơn của yêu cầu không đổi"
    assert data(c.get(f"{ORDER_URL}/{oid}"))["actions"]["can_copy"] is True


def test_chuyen_vien_khong_co_quyen_don_gia_thi_o_trong_va_khong_lo_gia(sx):
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one().unit_price = Decimal("1234")
    sx.db.commit()
    cv = coordinator(sx.world, "a2")
    res = sx.client_as(cv).post(f"{ORDER_URL}/{oid}/copy")
    assert res.status_code == 201, res.text
    new_id = data(res)["id"]
    sx.db.expire_all()
    assert sx.db.query(ProductionOrderLine).filter_by(order_id=new_id).one().unit_price is None
    logs = data(sx.client_as(cv).get("/api/audit-logs", params={"entity": "production_order", "entity_id": new_id}))
    assert not any("1234" in (r["message"] or "") for r in logs)


def test_khac_cong_ty_khong_nhan_ban_duoc_va_kinh_doanh_khong_nhan_ban_don(sx):
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    other = coordinator(sx.world, "b1")              # Chuyên viên công ty B, phạm vi công ty
    assert sx.client_as(other).post(f"{ORDER_URL}/{oid}/copy").status_code == 404
    kd = sales(sx.world, "a1")                       # Kinh doanh không có quyền tạo đơn
    res = sx.client_as(kd).post(f"{ORDER_URL}/{oid}/copy")
    assert res.status_code == 403


def test_ma_ngung_dung_van_ra_nhap_noi_gia_cong_khoa_bao_dung_ten(sx):
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    cv2 = _cv2(sx)
    sx.cat.p1.is_active = False
    sx.db.commit()
    assert sx.client_as(cv2).post(f"{ORDER_URL}/{oid}/copy").status_code == 201, "mã ngừng dùng: trang lập vẫn cho, ra nháp"
    sx.cat.ngc.is_active = False
    sx.db.commit()
    res = sx.client_as(cv2).post(f"{ORDER_URL}/{oid}/copy")
    assert res.status_code == 400, res.text
    err = res.json()["error"]
    assert "NGC01" in err["message"] and err["details"]["errors"][0]["field"] == "processor_id"


def test_nhan_ban_don_mot_giao_dich_hong_giua_chung_khong_de_lai_nhap(sx, monkeypatch):
    """Rà Agent 4: lập đơn, ghi thương hiệu / đơn giá / lịch sử trong MỘT giao dịch; hỏng giữa chừng không còn đơn nháp."""
    import pytest

    from app.modules.production import order_service

    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    count = sx.db.query(ProductionOrder).count()
    real = order_service.record

    def broken(db, actor, entity, eid, action, message, **kw):
        if message.startswith("Nhân bản từ"):
            raise RuntimeError("hỏng giữa chừng")
        return real(db, actor, entity, eid, action, message, **kw)

    monkeypatch.setattr(order_service, "record", broken)
    with pytest.raises(RuntimeError):
        order_service.copy_order(sx.db, sx.db.get(ProductionOrder, oid), sx.world.actor("a2").user)
    sx.db.rollback()
    assert sx.db.query(ProductionOrder).count() == count


def test_ban_goc_qua_tran_dong_bao_de_hieu(sx, monkeypatch):
    from app.modules.production import order_service

    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    monkeypatch.setattr(order_service, "COPY_MAX_LINES", 0)
    res = sx.client_as(_cv2(sx)).post(f"{ORDER_URL}/{oid}/copy")
    assert res.status_code == 400 and "không nhân bản được" in res.json()["error"]["message"]


def test_goi_y_quy_cach_thung_mo_cho_nguoi_lap_don(sx):
    """Rà Agent 4 trên dev: trang tạo / sửa đơn gọi /meta/pack-sizes; Kinh doanh (lập yêu cầu) và Chuyên viên (lập đơn) đọc
    được, người không có quyền Sản xuất thì 403."""
    from san_xuat_factory import REQ_URL as URL

    params = {"product_ids": str(sx.cat.p1.id)}
    assert sx.client_as(sales(sx.world, "a1")).get(f"{URL}/meta/pack-sizes", params=params).status_code == 200
    got = sx.client_as(coordinator(sx.world, "a2")).get(f"{URL}/meta/pack-sizes", params=params)
    assert got.status_code == 200 and isinstance(data(got), list)
    none = sx.world.actor("a3")
    assert sx.client_as(none).get(f"{URL}/meta/pack-sizes", params=params).status_code == 403
