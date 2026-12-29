"""Plan Sản xuất điều 61: L08 (máy đặt ngày lập yêu cầu), L09 (ngày sẵn kho trước ngày lập chỉ nhắc), L13 (hạ số đặt dưới số
đã nhận về chỉ nhắc, số còn lại không âm). Dữ liệu giả."""
from datetime import timedelta

from app.core.vn_time import vn_today
from app.modules.production.model import ProductionOrderLine
from san_xuat_factory import (ORDER_URL, REQ_URL, client_as, data, request_body, request_row, sales,  # noqa: F401, F811
                              sx)
from test_don_hang_san_xuat_lat_c import _approved_request, _create_order


def test_l08_ngay_lap_la_hom_nay_bo_qua_ngay_gui_len_giu_khi_sua(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat)
    body["request_date"] = (vn_today() - timedelta(days=30)).isoformat()
    out = data(c.post(REQ_URL, json=body))
    assert out["request_date"] == vn_today().isoformat(), "ngày lùi gửi lên bị bỏ qua"
    req = request_row(sx.db, out["id"])
    req.request_date = vn_today() - timedelta(days=2)   # như yêu cầu lập từ hôm kia
    sx.db.commit()
    body["request_date"] = vn_today().isoformat()
    body["content_version"] = req.content_version
    out = data(c.put(f"{REQ_URL}/{out['id']}", json=body))
    assert out["request_date"] == (vn_today() - timedelta(days=2)).isoformat(), "sửa thì giữ ngày cũ"


def test_l09_ngay_san_kho_truoc_ngay_lap_chi_nhac(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat)
    body["lines"][0]["need_date"] = (vn_today() - timedelta(days=1)).isoformat()
    res = c.post(REQ_URL, json=body)
    out = data(res)
    warnings = res.json()["data"].get("warnings") or []
    assert out["id"] and [(w["code"], w["field"]) for w in warnings] == [("need_before_request", "lines[1].need_date")]


def test_l13_ha_so_dat_duoi_so_da_nhan_ve_chi_nhac_va_so_con_lai_khong_am(sx):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid], qty="5000")["id"]
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one()
    line.qty_received = 3000
    line.qty_produced = 3000
    sx.db.commit()
    a2 = sx.client_as(sx.world.actor("a2"))
    res = a2.patch(f"{ORDER_URL}/{oid}/lines/{line.id}", json={"qty_ordered": "1000"})
    out = data(res)
    assert [w["code"] for w in out["warnings"]] == ["ordered_below_received"]
    sx.db.expire_all()
    assert sx.db.get(ProductionOrderLine, line.id).qty_ordered == 1000, "không chặn"
    popup = data(a2.get(f"{ORDER_URL}/{oid}/lines/{line.id}"))
    assert popup["qty_remaining"] == "0.000" or float(popup["qty_remaining"]) == 0, "không hiện số âm"
    out = data(a2.patch(f"{ORDER_URL}/{oid}/lines/{line.id}", json={"qty_ordered": "4000"}))
    assert out["warnings"] == []


def test_l24_ngay_don_la_hom_nay_bo_qua_ngay_gui_len_giu_khi_sua(sx):
    from test_don_hang_san_xuat_lat_c import _order, _order_body

    from san_xuat_factory import coordinator

    _, (lid,) = _approved_request(sx)
    body = _order_body(sx, [lid])
    body["order_date"] = (vn_today() - timedelta(days=20)).isoformat()
    a2 = sx.client_as(coordinator(sx.world, "a2"))
    oid = data(a2.post(ORDER_URL, json=body))["id"]
    assert _order(sx, oid).order_date == vn_today(), "ngày lùi gửi lên bị bỏ qua"
    order = _order(sx, oid)
    order.order_date = vn_today() - timedelta(days=3)
    sx.db.commit()
    body.pop("order_date")
    body["content_version"] = order.content_version
    data(a2.put(f"{ORDER_URL}/{oid}", json=body))
    assert _order(sx, oid).order_date == vn_today() - timedelta(days=3), "sửa cả đơn giữ ngày cũ"


def test_l08_than_khong_gui_ngay_lap_van_lap_duoc(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat)
    body.pop("request_date")
    assert data(c.post(REQ_URL, json=body))["request_date"] == vn_today().isoformat()
