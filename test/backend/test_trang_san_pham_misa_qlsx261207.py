"""Trang thông tin sản phẩm theo mẫu MISA (kế hoạch 261207): trạng thái có danh mục + lịch sử + duyệt, Nhóm VTHH, giá cố định.

Luật đang canh:
- mọi lần đổi trạng thái ghi một dòng lịch sử; trạng thái đích cần duyệt thì mã GIỮ trạng thái cũ tới khi được duyệt;
- mỗi mã một yêu cầu chờ; người gửi không tự duyệt / tự từ chối; chỉ người gửi tự hủy bỏ được;
- `is_active` luôn bằng `allow_use` của trạng thái hiện tại, kể cả khi sửa cờ đó ở danh mục;
- giá cố định không nằm trên `tab_product`: mỗi lần đổi thêm một dòng, giá không đổi thì không ghi;
- Nhóm VTHH ngưng dùng không gắn mới được nhưng mã đã gắn từ trước vẫn giữ;
- sửa trạng thái không đi được qua PATCH sản phẩm.
"""
import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.core.product_codes import ProductStatusChangeSource as Src, ProductStatusChangeState as St
from app.modules.product import service, status_service
from app.modules.product.controller import _block_delete_status, _guard_status_update, _resync_active_flag
from app.modules.product.model import (Product, ProductFixedPrice, ProductGroup, ProductGroupLink, ProductStatus,
                                       ProductStatusChange)
from app.modules.product.schema import ProductCreate, ProductUpdate

U1, U2 = 11, 12


@pytest.fixture
def statuses(db):
    rows = {}
    for code, name, allow, approval, order in [("ACTIVE", "Đang hoạt động", True, False, 1),
                                               ("PAUSED", "Tạm ngưng", False, True, 2),
                                               ("DISCONTINUED", "Ngưng sử dụng", False, True, 3),
                                               ("OTHER", "Khác", False, False, 4)]:
        s = ProductStatus(code=code, name=name, allow_use=allow, requires_approval=approval, sort_order=order)
        db.add(s)
        rows[code] = s
    db.flush()
    return rows


def _create(db, code="HH0001", **extra) -> Product:
    return service.create_product(db, ProductCreate(code=code, name=f"Sản phẩm {code}", **extra), U1)


def _changes(db, product) -> list[ProductStatusChange]:
    return db.query(ProductStatusChange).filter_by(product_id=product.id).order_by(ProductStatusChange.id).all()


# ── Trạng thái ──────────────────────────────────────────────────────────────────
def test_tao_ma_gan_dang_hoat_dong_va_ghi_mot_dong_lich_su(db, statuses):
    p = _create(db)
    assert p.status_id == statuses["ACTIVE"].id and p.is_active is True
    (row,) = _changes(db, p)
    assert (row.state, row.source, row.from_status_id) == (St.APPLIED, Src.CREATE, 0)


def test_doi_sang_trang_thai_can_duyet_thi_giu_trang_thai_cu(db, statuses):
    p = _create(db)
    change = status_service.request_change(db, p, statuses["PAUSED"].id, "Hết mùa vụ", U1)
    db.refresh(p)
    assert change.state == St.PENDING
    assert p.status_id == statuses["ACTIVE"].id and p.is_active is True


def test_moi_ma_chi_mot_yeu_cau_cho(db, statuses):
    p = _create(db)
    status_service.request_change(db, p, statuses["PAUSED"].id, "a", U1)
    with pytest.raises(HTTPException) as e:
        status_service.request_change(db, p, statuses["DISCONTINUED"].id, "b", U1)
    assert e.value.status_code == 409


def test_nguoi_gui_khong_tu_duyet_nguoi_khac_duyet_thi_ap_dung(db, statuses):
    p = _create(db)
    change = status_service.request_change(db, p, statuses["DISCONTINUED"].id, "Ngừng sản xuất", U1)
    with pytest.raises(HTTPException) as e:
        status_service.approve_change(db, change.id, "", U1)
    assert e.value.status_code == 403
    status_service.approve_change(db, change.id, "Đồng ý", U2)
    db.refresh(p)
    assert p.status_id == statuses["DISCONTINUED"].id and p.is_active is False
    with pytest.raises(HTTPException) as e:
        status_service.approve_change(db, change.id, "", U2)
    assert e.value.status_code == 409


def test_trang_thai_khong_can_duyet_doi_ngay(db, statuses):
    p = _create(db)
    change = status_service.request_change(db, p, statuses["OTHER"].id, "Chờ hồ sơ pháp lý", U1)
    db.refresh(p)
    assert change.state == St.APPLIED and change.decided_by == U1
    assert p.status_id == statuses["OTHER"].id and p.is_active is False


@pytest.mark.parametrize("reason", ["", "   "])
def test_doi_trang_thai_bat_buoc_ly_do(db, statuses, reason):
    p = _create(db)
    with pytest.raises(HTTPException) as e:
        status_service.request_change(db, p, statuses["OTHER"].id, reason, U1)
    assert e.value.status_code == 400


def test_khong_doi_sang_chinh_trang_thai_dang_co(db, statuses):
    p = _create(db)
    with pytest.raises(HTTPException):
        status_service.request_change(db, p, statuses["ACTIVE"].id, "x", U1)


def test_tu_choi_bat_buoc_ly_do_va_giu_trang_thai(db, statuses):
    p = _create(db)
    change = status_service.request_change(db, p, statuses["PAUSED"].id, "x", U1)
    with pytest.raises(HTTPException):
        status_service.reject_change(db, change.id, " ", U2)
    status_service.reject_change(db, change.id, "Còn đơn hàng đang chạy", U2)
    db.refresh(p)
    assert p.status_id == statuses["ACTIVE"].id
    assert _changes(db, p)[-1].state == St.REJECTED


def test_chi_nguoi_gui_rut_lai_duoc(db, statuses):
    p = _create(db)
    change = status_service.request_change(db, p, statuses["PAUSED"].id, "x", U1)
    with pytest.raises(HTTPException) as e:
        status_service.cancel_change(db, change.id, U2)
    assert e.value.status_code == 403
    status_service.cancel_change(db, change.id, U1)
    assert status_service.find_pending_change(db, p.id) is None


def test_nap_tep_ghi_ngung_thi_quy_ve_ngung_su_dung_khong_qua_duyet(db, statuses):
    p = _create(db)
    status_service.sync_active_flag(db, p, False, U1, "Nạp tệp danh mục", Src.IMPORT)
    db.flush()
    assert p.status_id == statuses["DISCONTINUED"].id and p.is_active is False
    assert _changes(db, p)[-1].source == Src.IMPORT


def test_sua_co_con_dung_cua_trang_thai_thi_doi_is_active_cua_moi_ma(db, statuses):
    p = _create(db)
    status_service.request_change(db, p, statuses["OTHER"].id, "x", U1)
    other = statuses["OTHER"]
    other.allow_use = True
    _resync_active_flag(db, other, {"allow_use": False}, None)
    db.refresh(p)
    assert p.is_active is True


def test_khong_tat_duoc_trang_thai_dang_hoat_dong(db, statuses):
    with pytest.raises(HTTPException):
        _guard_status_update(db, statuses["ACTIVE"], {"allow_use": False})


def test_khong_xoa_trang_thai_dung_san_hoac_da_co_lich_su(db, statuses):
    with pytest.raises(HTTPException):
        _block_delete_status(db, statuses["PAUSED"])
    extra = ProductStatus(code="WAIT", name="Chờ đăng ký", allow_use=False)
    db.add(extra)
    db.flush()
    _block_delete_status(db, extra)          # chưa ai dùng: xóa được
    p = _create(db)
    status_service.request_change(db, p, extra.id, "x", U1)
    with pytest.raises(HTTPException):
        _block_delete_status(db, extra)


def test_patch_san_pham_khong_mang_trang_thai():
    assert "is_active" not in ProductUpdate.model_fields
    assert "status_id" not in ProductUpdate.model_fields


# ── Ô mới, Nhóm VTHH, giá cố định ───────────────────────────────────────────────
def test_ton_toi_thieu_lon_hon_toi_da_bi_chan_ca_o_schema_lan_o_dich_vu(db, statuses):
    with pytest.raises(ValidationError):
        ProductUpdate(min_stock=10, max_stock=5)
    p = _create(db, max_stock=50)
    with pytest.raises(HTTPException):
        service.update_product(db, p.id, ProductUpdate(min_stock=100), U1)


@pytest.mark.parametrize("field,value", [("vat_rate", 101), ("loss_rate", -1), ("min_stock", -5),
                                         ("fixed_purchase_price", -1), ("description", "x" * 4001)])
def test_gia_tri_ngoai_tran_bi_chan(field, value):
    with pytest.raises(ValidationError):
        ProductUpdate(**{field: value})


def test_o_so_de_trong_la_chua_khai(db, statuses):
    p = _create(db, vat_rate=8)
    service.update_product(db, p.id, ProductUpdate.model_validate({"vat_rate": "", "name": None}), U1)
    db.refresh(p)
    assert p.vat_rate is None and p.name == "Sản phẩm HH0001"


def test_gia_co_dinh_moi_lan_doi_them_mot_dong(db, statuses):
    p = _create(db, fixed_purchase_price=12500)
    service.update_product(db, p.id, ProductUpdate(fixed_purchase_price=12500), U1)   # không đổi: không ghi
    service.update_product(db, p.id, ProductUpdate(fixed_purchase_price=13000), U1)
    service.update_product(db, p.id, ProductUpdate.model_validate({"fixed_purchase_price": ""}), U1)  # bỏ giá
    rows = db.query(ProductFixedPrice).filter_by(product_code=p.code).order_by(ProductFixedPrice.id).all()
    assert [r.price and float(r.price) for r in rows] == [12500, 13000, None]
    assert service.current_fixed_prices(db, [p.code]) == {p.code: None}


def test_nhom_vthh_ngung_dung_khong_gan_moi_nhung_giu_gan_cu(db, statuses):
    a = ProductGroup(code="TP", name="Thành phẩm")
    b = ProductGroup(code="ICARE", name="ICARE")
    db.add_all([a, b])
    db.flush()
    p = _create(db, group_ids=[a.id, b.id])
    b.is_active = False
    db.flush()
    service.update_product(db, p.id, ProductUpdate(group_ids=[a.id, b.id]), U1)   # giữ nhóm cũ đã ngưng: được
    c = ProductGroup(code="OLD", name="Cũ", is_active=False)
    db.add(c)
    db.flush()
    with pytest.raises(HTTPException):
        service.update_product(db, p.id, ProductUpdate(group_ids=[a.id, c.id]), U1)
    service.update_product(db, p.id, ProductUpdate(group_ids=[a.id]), U1)
    assert {g for (g,) in db.query(ProductGroupLink.group_id).filter_by(product_id=p.id)} == {a.id}


def test_dau_ra_kem_ten_trang_thai_nhom_gia_va_yeu_cau_cho(db, statuses):
    g = ProductGroup(code="TP", name="Thành phẩm")
    db.add(g)
    db.flush()
    p = _create(db, group_ids=[g.id], fixed_purchase_price=9000)
    status_service.request_change(db, p, statuses["PAUSED"].id, "Hết hàng", U1)
    legacy = Product(code="NHG0001", name="Nhãn cũ", is_active=False)      # mã do đường khác tạo, chưa gắn trạng thái
    db.add(legacy)
    db.flush()
    rows = service.enrich_products(db, [
        {"id": p.id, "code": p.code, "status_id": p.status_id, "is_active": True},
        {"id": legacy.id, "code": legacy.code, "status_id": 0, "is_active": False},
    ])
    assert rows[0]["status_name"] == "Đang hoạt động"
    assert rows[0]["groups"] == [{"id": g.id, "name": "Thành phẩm"}]
    assert rows[0]["fixed_purchase_price"] == 9000
    assert rows[0]["pending_status_change"]["to_status_name"] == "Tạm ngưng"
    assert rows[1]["status_name"] == "Ngưng sử dụng" and rows[1]["pending_status_change"] is None


def test_xoa_ma_don_bang_phu(db, statuses):
    g = ProductGroup(code="TP", name="Thành phẩm")
    db.add(g)
    db.flush()
    p = _create(db, group_ids=[g.id], fixed_purchase_price=1)
    service.delete_product(db, p.id, U1)
    assert db.query(ProductGroupLink).count() == 0
    assert db.query(ProductStatusChange).count() == 0
    assert db.query(ProductFixedPrice).count() == 0


# ── Yêu cầu chỉnh sửa / Hủy bỏ (08/12/2026) ─────────────────────────────────────
def test_yeu_cau_chinh_sua_tra_ve_nguoi_gui_sua_va_gui_lai(db, statuses):
    p = _create(db)
    first = status_service.request_change(db, p, statuses["PAUSED"].id, "Hết mùa", U1)
    with pytest.raises(HTTPException) as e:
        status_service.return_change(db, first.id, "  ", U2)
    assert e.value.status_code == 400
    with pytest.raises(HTTPException) as e:
        status_service.return_change(db, first.id, "ghi rõ", U1)
    assert e.value.status_code == 403
    status_service.return_change(db, first.id, "Ghi rõ đơn nào còn chạy", U2)
    assert first.state == St.RETURNED and status_service.find_pending_change(db, p.id) is first
    #  người khác không chen yêu cầu mới; người gửi gửi lại được (dòng mới), dòng trả về thành lịch sử
    with pytest.raises(HTTPException) as e:
        status_service.request_change(db, p, statuses["DISCONTINUED"].id, "x", U2)
    assert e.value.status_code == 409
    again = status_service.request_change(db, p, statuses["DISCONTINUED"].id, "Ngưng hẳn, hết đơn", U1)
    assert again.id != first.id and again.state == St.PENDING
    assert status_service.find_pending_change(db, p.id) is again
    with pytest.raises(HTTPException) as e:
        status_service.approve_change(db, first.id, "", U2)       # dòng cũ đã thành lịch sử
    assert e.value.status_code == 409
    status_service.approve_change(db, again.id, "", U2)
    db.refresh(p)
    assert p.status_id == statuses["DISCONTINUED"].id
    assert [c.state for c in _changes(db, p)][-2:] == [St.RETURNED, St.APPLIED]


def test_huy_bo_duoc_ca_yeu_cau_dang_cho_chinh_sua(db, statuses):
    p = _create(db)
    change = status_service.request_change(db, p, statuses["PAUSED"].id, "a", U1)
    status_service.return_change(db, change.id, "sửa lý do", U2)
    status_service.reject_change(db, change.id, "Không cần đổi nữa", U2)
    db.refresh(p)
    assert change.state == St.REJECTED and status_service.find_pending_change(db, p.id) is None
    assert p.status_id == statuses["ACTIVE"].id


def test_nguoi_gui_rut_lai_yeu_cau_dang_cho_chinh_sua(db, statuses):
    p = _create(db)
    change = status_service.request_change(db, p, statuses["PAUSED"].id, "a", U1)
    status_service.return_change(db, change.id, "sửa", U2)
    status_service.cancel_change(db, change.id, U1)
    assert change.state == St.CANCELLED and status_service.find_pending_change(db, p.id) is None
