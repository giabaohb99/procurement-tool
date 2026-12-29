"""Plan Sản xuất điều 73: *Đã có lịch SX* cần CẢ ngày gửi đơn và ngày dự kiến. Đơn nháp, đơn đang duyệt ghi ngày dự kiến thì
không đổi trạng thái (vẫn lọc ra ở Đang duyệt); đủ duyệt có sẵn ngày dự kiến rồi ghi ngày gửi thì sang thẳng Đã có lịch SX; xóa
ngày gửi thì quay về Chưa gửi đơn. Dữ liệu giả."""
from datetime import timedelta

from app.core.production_codes import ProductionApprovalState, ProductionOrderStatus as S
from app.core.vn_time import vn_today
from san_xuat_factory import ORDER_URL, client_as, data, sx  # noqa: F401
from test_don_hang_san_xuat_lat_c import _approve_order, _approved_request, _create_order, _order


def _dates(c, oid, **body):
    return data(c.patch(f"{ORDER_URL}/{oid}/dates", json=body))


def test_nhap_ghi_ngay_du_kien_khong_doi_trang_thai(sx):
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    c = sx.client_as(sx.world.actor("a2"))
    out = _dates(c, oid, expected_date=(vn_today() + timedelta(days=20)).isoformat())
    assert out["status"] == S.NOT_SENT and out["status_changed"] is None, "trạng thái không đổi thì không báo"
    assert [w["code"] for w in out["warnings"]] == ["no_sent_date"]


def test_dang_duyet_ghi_ngay_du_kien_van_o_dang_duyet(sx):
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    order = _order(sx, oid)
    order.approval_state = int(ProductionApprovalState.APPROVING)
    sx.db.commit()
    c = sx.client_as(sx.world.actor("a2"))
    out = _dates(c, oid, expected_date=(vn_today() + timedelta(days=20)).isoformat())
    assert out["status"] == S.NOT_SENT and out["approval_state"] == ProductionApprovalState.APPROVING
    assert oid in [r["id"] for r in data(c.get(ORDER_URL, params={"approving": 1}))["items"]]


def test_du_duyet_co_ngay_du_kien_ghi_ngay_gui_sang_thang_lich_xoa_thi_quay_ve(sx):
    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    c = sx.client_as(sx.world.actor("a2"))
    _dates(c, oid, expected_date=(vn_today() + timedelta(days=20)).isoformat())
    _approve_order(sx, oid)
    out = _dates(c, oid, sent_date=vn_today().isoformat())
    assert out["status"] == S.SCHEDULED and out["status_changed"]["to_label"] == "Đã có lịch SX"
    out = _dates(c, oid, sent_date=None)
    assert out["status"] == S.NOT_SENT


def test_dat_tay_khong_bi_dung(sx):
    from app.core.production_codes import StatusChangeMode

    _rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    order = _order(sx, oid)
    order.status_mode, order.status = int(StatusChangeMode.MANUAL), int(S.SCHEDULED)
    sx.db.commit()
    out = _dates(sx.client_as(sx.world.actor("a2")), oid, expected_date=(vn_today() + timedelta(days=9)).isoformat())
    assert out["status"] == S.SCHEDULED
