"""Plan Sản xuất điều 70 (hợp đồng 6.7 bản 0.7, 6.5): hộp đổi trạng thái, lý do chỉ bắt buộc với ba trạng thái, nhớ trạng
thái tự động lúc đặt tay, danh sách người phụ trách. Dữ liệu giả."""
from datetime import date, timedelta

from app.core.production_codes import ProductionOrderStatus as S
from san_xuat_factory import ORDER_URL, client_as, coordinator, data, field_errors, manager, sx  # noqa: F401, F811
from test_don_hang_san_xuat_lat_c import _approve_order, _approved_request, _create_order


def _order_id(sx):
    _, (lid,) = _approved_request(sx)
    return _create_order(sx, [lid])["id"]


def test_ly_do_chi_bat_buoc_voi_tam_ngung_cho_phuong_an_huy(sx):
    oid = _order_id(sx)
    a2 = sx.client_as(sx.world.actor("a2"))
    out = data(a2.post(f"{ORDER_URL}/{oid}/status", json={"status": int(S.LABEL_CHECK), "reason": ""}))
    assert out["status"] == S.LABEL_CHECK, "Kiểm tra nhãn không cần lý do"
    for status in (S.PAUSED, S.WAIT_PLAN):
        assert field_errors(a2.post(f"{ORDER_URL}/{oid}/status", json={"status": int(status), "reason": " "})) == ["reason"]
    a3 = sx.client_as(manager(sx.world, "a3"))
    assert field_errors(a3.post(f"{ORDER_URL}/{oid}/status", json={"status": int(S.CANCELLED), "reason": ""})) == [
        "reason"]


def test_nho_trang_thai_tu_dong_luc_dat_tay_va_nhac_khi_da_sang_buoc(sx):
    oid = _order_id(sx)
    a2 = sx.client_as(sx.world.actor("a2"))
    view = data(a2.get(f"{ORDER_URL}/{oid}"))
    assert view["manual_auto_status"] is None and view["auto_moved"] is False
    data(a2.post(f"{ORDER_URL}/{oid}/status", json={"status": int(S.LABEL_CHECK)}))
    view = data(a2.get(f"{ORDER_URL}/{oid}"))
    assert view["manual_auto_status"] == S.NOT_SENT and view["manual_auto_status_label"] and view["auto_moved"] is False
    _approve_order(sx, oid)
    data(a2.patch(f"{ORDER_URL}/{oid}/dates", json={"sent_date": date.today().isoformat()}))
    view = data(a2.get(f"{ORDER_URL}/{oid}"))
    assert view["status"] == S.LABEL_CHECK, "máy không tự đè trạng thái đặt tay"
    assert view["auto_status"] != S.NOT_SENT and view["auto_moved"] is True
    data(a2.post(f"{ORDER_URL}/{oid}/status/auto"))
    view = data(a2.get(f"{ORDER_URL}/{oid}"))
    assert view["manual_auto_status"] is None and view["auto_moved"] is False


def test_hop_doi_trang_thai_nhom_cau_giai_thich_va_hop_voi_don(sx):
    oid = _order_id(sx)
    a2 = sx.client_as(sx.world.actor("a2"))
    box = data(a2.get(f"{ORDER_URL}/{oid}/status-options"))
    assert [g["code"] for g in box["groups"]] == ["blocked", "at_processor", "arrived"]
    items = {i["code"]: i for g in box["groups"] for i in g["items"]}
    assert len(items) == 11 and all(i["hint"] for i in items.values())
    assert S.NOT_SENT not in items and S.COMPLETED not in items and S.CANCELLED not in items, "máy tự đặt và hủy tách riêng"
    assert items[S.PAUSED]["reason_required"] and items[S.WAIT_PLAN]["reason_required"]
    assert not items[S.LABEL_CHECK]["reason_required"]
    fit = {code for code, i in items.items() if i["suitable"]}
    assert fit == {S.PAUSED, S.LABEL_CHECK, S.LABEL_SIGN}, "đơn chưa gửi, chưa làm gì"
    assert box["hidden_count"] == 8 and box["auto_status"] == S.NOT_SENT and box["auto_status_label"]
    assert box["can_cancel"] is False and box["cancel"]["code"] == S.CANCELLED
    a3 = sx.client_as(manager(sx.world, "a3"))
    assert data(a3.get(f"{ORDER_URL}/{oid}/status-options"))["can_cancel"] is True
    #  Trạng thái đang đặt tay luôn hiện, kể cả không hợp.
    data(a2.post(f"{ORDER_URL}/{oid}/status", json={"status": int(S.READY_DELIVERY)}))
    items = {i["code"]: i for g in data(a2.get(f"{ORDER_URL}/{oid}/status-options"))["groups"] for i in g["items"]}
    assert items[S.READY_DELIVERY]["suitable"] is True
    meta = {m["code"]: m for m in data(a2.get(f"{ORDER_URL}/meta/statuses"))}
    assert meta[S.WIP]["group_code"] == "at_processor" and meta[S.PAUSED]["reason_required"] is True
    assert meta[S.NOT_SENT]["group_code"] == "auto" and meta[S.CANCELLED]["group_code"] == "final"


def test_hop_voi_don_theo_so_lieu_cac_dong(sx):
    from app.modules.production.model import ProductionOrder, ProductionOrderLine

    oid = _order_id(sx)
    order = sx.db.get(ProductionOrder, oid)
    order.sent_date = date.today() - timedelta(days=3)
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one()
    line.qty_produced, line.qty_received, line.qty_invoiced = 3000, 1000, 0
    sx.db.commit()
    box = data(sx.client_as(sx.world.actor("a2")).get(f"{ORDER_URL}/{oid}/status-options"))
    fit = {i["code"] for g in box["groups"] for i in g["items"] if i["suitable"]}
    assert {S.WAIT_PLAN, S.WAIT_INVOICE, S.WIP, S.READY_STOCK, S.LEFTOVER_AT_PROCESSOR, S.WAIT_TEST,
            S.READY_DELIVERY} <= fit
    assert S.WAIT_MATERIAL not in fit, "đã sản xuất được thì không còn chờ nguyên liệu"


def test_danh_sach_nguoi_phu_trach_theo_quyen_ghi_cong_ty_cua_don(sx):
    oid = _order_id(sx)
    coordinator(sx.world, "b1")            # Chuyên viên công ty B: không phủ đơn công ty A
    manager(sx.world, "a3")                # Quản lý mọi công ty
    a2 = sx.client_as(sx.world.actor("a2"))
    people = data(a2.get(f"{ORDER_URL}/{oid}/owner-options"))
    ids = {p["id"] for p in people}
    assert sx.world.emp["a2"] in ids and sx.world.emp["a3"] in ids and sx.world.emp["b1"] not in ids
    assert all(p["name"] for p in people)


def test_l14_chi_quan_ly_doi_nguoi_phu_trach_co_lich_su_va_chan_don_da_dong(sx):
    from app.modules.audit.model import AuditLog
    from app.modules.production.model import ProductionOrder

    oid = _order_id(sx)
    coordinator(sx.world, "b1")
    a2 = sx.client_as(sx.world.actor("a2"))
    a3 = sx.client_as(manager(sx.world, "a3"))
    sx.db.commit()   # lượt 400 bên dưới rollback phiên; vai vừa cấp phải nằm hẳn trong DB
    target = sx.world.emp["a3"]
    assert a2.patch(f"{ORDER_URL}/{oid}", json={"owner_id": target}).status_code == 403, "Chuyên viên chỉ xem"
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["actions"]["can_edit_owner"] is False
    assert data(a3.get(f"{ORDER_URL}/{oid}"))["actions"]["can_edit_owner"] is True
    assert field_errors(a3.patch(f"{ORDER_URL}/{oid}", json={"owner_id": sx.world.emp["b1"]})) == ["owner_id"], \
        "người không có quyền ghi đơn của công ty A"
    data(a3.patch(f"{ORDER_URL}/{oid}", json={"owner_id": target}))
    assert sx.db.get(ProductionOrder, oid).owner_id == target
    log = (sx.db.query(AuditLog).filter(AuditLog.entity == "production_order", AuditLog.entity_id == oid,
                                        AuditLog.message.like("%người phụ trách%->%")).one())
    assert "Nhân sự a3" in log.message
    data(a2.patch(f"{ORDER_URL}/{oid}", json={"owner_id": target, "note": "gửi lại đúng người cũ"})), \
        "gửi lại người cũ không tính là đổi"
    order = sx.db.get(ProductionOrder, oid)
    order.closed_at = order.created_at
    sx.db.commit()
    assert a3.patch(f"{ORDER_URL}/{oid}", json={"owner_id": sx.world.emp["a2"]}).status_code == 409
    old_day = (date.today() - timedelta(days=1)).isoformat()
    before = sx.db.get(ProductionOrder, oid).order_date
    data(a3.patch(f"{ORDER_URL}/{oid}", json={"order_date": old_day}))
    sx.db.expire_all()
    assert sx.db.get(ProductionOrder, oid).order_date == before, "L24: ngày đơn gửi lên bị bỏ qua"
    data(a3.patch(f"{ORDER_URL}/{oid}", json={"note": "Ghi chú sau khi đóng"}))


def test_ngay_gui_truoc_ngay_don_chi_nhac_va_so_ngay_tre_khong_am(sx):
    from app.modules.production.model import ProductionOrder

    oid = _order_id(sx)
    _approve_order(sx, oid)
    a2 = sx.client_as(sx.world.actor("a2"))
    early = (date.today() - timedelta(days=2)).isoformat()
    out = data(a2.patch(f"{ORDER_URL}/{oid}/dates", json={"sent_date": early}))
    assert [w["code"] for w in out["warnings"]] == ["sent_before_order"]
    sx.db.expire_all()
    order = sx.db.get(ProductionOrder, oid)
    assert order.sent_date.isoformat() == early and order.send_delay_days == 0
    future = (date.today() + timedelta(days=1)).isoformat()
    assert field_errors(a2.patch(f"{ORDER_URL}/{oid}/dates", json={"sent_date": future})) == ["sent_date"], \
        "chặn khác về ngày giữ nguyên"
