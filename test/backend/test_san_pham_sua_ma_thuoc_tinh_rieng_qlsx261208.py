"""Trang sản phẩm, đợt sửa ngày 08/12/2026 (kế hoạch 261207): Quản trị hệ thống sửa mã, thuộc tính riêng của từng mã.

Luật đang canh:
- chỉ Quản trị hệ thống đổi được mã; người khác gửi đúng mã cũ (biểu mẫu luôn gửi đủ ô) thì không sao;
- mã mới không trùng mã khác, so không phân biệt hoa thường;
- mã đã phát sinh dữ liệu vẫn đổi được (người chủ chốt 08/12/2026): mọi bảng nối về mã đổi theo trong cùng giao dịch;
  mã mới còn dữ liệu sót của mã đã xóa thì chặn;
- trang sản phẩm thêm được thuộc tính ngoài loại mã (kể cả mã chưa gắn loại), gửi rỗng là gỡ; khai mã mới vẫn chặt như cũ.
"""
import pytest
from fastapi import HTTPException

from app.core.item_master_codes import AttributeDataType as T, ItemCodeRule as R, ItemKind as K
from app.modules.item_master import service as im
from app.modules.item_master.model import Attribute, CodeTypeAttribute, ItemCodeType, ProductAttribute, SupplierItemMap
from app.modules.item_master.schema import ProductAttributeValueIn
from app.modules.product import code_service, service
from app.modules.product.model import Product, ProductFixedPrice
from app.modules.product.schema import ProductCreate, ProductUpdate
from app.modules.role.model import Role
from app.modules.user.model import UserRole

ADMIN, STAFF = 21, 22


@pytest.fixture
def admin(db):
    role = Role(code="admin", name="Quản trị hệ thống")
    db.add(role)
    db.flush()
    db.add(UserRole(user_id=ADMIN, role_id=role.id))
    db.flush()
    return ADMIN


def _create(db, code="HH0001", **extra) -> Product:
    return service.create_product(db, ProductCreate(code=code, name=f"Sản phẩm {code}", **extra), ADMIN)


# ── Sửa mã ──────────────────────────────────────────────────────────────────────
def test_quan_tri_doi_ma_va_gia_co_dinh_di_theo(db, admin):
    p = _create(db, fixed_purchase_price=12500)
    service.update_product(db, p.id, ProductUpdate(code="HH0009"), ADMIN)
    assert p.code == "HH0009"
    assert {r.product_code for r in db.query(ProductFixedPrice).all()} == {"HH0009"}


def test_nguoi_khong_phai_quan_tri_bi_chan(db, admin):
    p = _create(db)
    with pytest.raises(HTTPException) as exc:
        service.update_product(db, p.id, ProductUpdate(code="HH0009"), STAFF)
    assert exc.value.status_code == 403
    assert code_service.get_code_edit_state(db, p, STAFF)["allowed"] is False


def test_gui_dung_ma_cu_thi_khong_tinh_la_doi(db, admin):
    p = _create(db)
    service.update_product(db, p.id, ProductUpdate(code="HH0001", name="Tên mới"), STAFF)
    assert (p.code, p.name) == ("HH0001", "Tên mới")


@pytest.mark.parametrize("new_code", ["HH0002", "hh0002", " HH0002 "])
def test_ma_moi_trung_ma_khac_bi_chan(db, admin, new_code):
    p = _create(db)
    _create(db, "HH0002")
    with pytest.raises(HTTPException) as exc:
        service.update_product(db, p.id, ProductUpdate(code=new_code), ADMIN)
    assert exc.value.status_code == 400 and "đã có" in exc.value.detail
    assert code_service.is_code_taken(db, new_code.strip(), p.id)
    assert not code_service.is_code_taken(db, "HH0001", p.id)


def test_ma_da_phat_sinh_du_lieu_doi_dong_loat(db, admin):
    p = _create(db, fixed_purchase_price=1000)
    vt = _create(db, "CPT0001", hh_code="HH0001")
    db.add(SupplierItemMap(supplier_code="NCC1", supplier_item_code="X1", product_code="HH0001"))
    db.flush()
    usages = {u["label"]: u["count"] for u in code_service.get_code_edit_state(db, p, ADMIN)["usages"]}
    assert usages == {"mã NCC gia công": 1, "vật tư liên kết (ô Mã HH)": 1, "đơn giá mua cố định": 1}
    service.update_product(db, p.id, ProductUpdate(code="HH0009"), ADMIN)
    db.refresh(vt)
    assert p.code == "HH0009" and vt.hh_code == "HH0009"
    assert db.query(SupplierItemMap).one().product_code == "HH0009"
    assert code_service.count_code_usages(db, "HH0001") == []


def test_ma_moi_con_du_lieu_sot_bi_chan(db, admin):
    p = _create(db)
    db.add(SupplierItemMap(supplier_code="NCC1", supplier_item_code="X1", product_code="HH0005"))   # mã đã xóa
    db.flush()
    with pytest.raises(HTTPException) as exc:
        service.update_product(db, p.id, ProductUpdate(code="HH0005"), ADMIN)
    assert exc.value.status_code == 400 and "dữ liệu cũ" in exc.value.detail and p.code == "HH0001"


def test_cot_noi_ten_khac_deu_co_that(db):
    """`EXTRA_LINKS` khai sai tên bảng / cột thì đổi mã bỏ sót im lặng — canh ở đây."""
    from app.core.base_model import Base
    for table, col in code_service.EXTRA_LINKS:
        assert col in Base.metadata.tables[table].c, f"{table}.{col}"


def test_ma_moi_phai_dung_tien_to_loai_ma(db, admin):
    t = ItemCodeType(code="HH", name="Hàng hóa", item_kind=int(K.FINISHED_GOOD), code_rule=int(R.SEQUENCE), number_width=4)
    db.add(t)
    db.flush()
    p = _create(db, code_type_id=t.id)
    with pytest.raises(HTTPException) as exc:
        service.update_product(db, p.id, ProductUpdate(code="XX0001"), ADMIN)
    assert exc.value.status_code == 400 and "tiền tố" in exc.value.detail


# ── Thuộc tính riêng của mã ─────────────────────────────────────────────────────
def _attr(db, code, dtype=T.TEXT, active=True) -> Attribute:
    a = Attribute(code=code, name=code.upper(), data_type=int(dtype), is_active=active)
    db.add(a)
    db.flush()
    return a


def _v(attr, value):
    return ProductAttributeValueIn(attribute_id=attr.id, value=value)


def test_them_va_go_thuoc_tinh_rieng_tren_ma_chua_gan_loai(db, admin):
    p = _create(db)
    mau = _attr(db, "mau_sac")
    assert [d["attribute_id"] for d in im.list_addable_attributes(db, p)] == [mau.id]
    im.set_product_attributes(db, p, [_v(mau, "Xanh")], allow_extra=True)
    db.flush()
    data = im.get_product_attributes(db, p)
    assert data["fields"] == []
    assert [(f["name"], f["value"], f["is_extra"]) for f in data["extra_fields"]] == [("MAU_SAC", "Xanh", True)]
    assert im.list_addable_attributes(db, p) == []
    im.set_product_attributes(db, p, [_v(mau, "")], allow_extra=True)
    db.flush()
    assert db.query(ProductAttribute).filter_by(product_id=p.id).count() == 0


def test_thuoc_tinh_rieng_khong_bat_buoc_khong_dinh_danh(db, admin):
    t = ItemCodeType(code="CPT", name="Chai PET tròn", item_kind=int(K.PACKAGING), code_rule=int(R.SEQUENCE), number_width=4)
    db.add(t)
    db.flush()
    co = _attr(db, "co_chai", T.NUMBER)
    db.add(CodeTypeAttribute(code_type_id=t.id, attribute_id=co.id, is_required=True, is_identity=True, sort_order=1))
    extra = _attr(db, "ghi_chu_rieng")
    db.flush()
    p = Product(code="CPT0001", name="Chai", code_type_id=t.id)
    db.add(p)
    db.flush()
    im.set_product_attributes(db, p, [_v(co, 35), _v(extra, "in logo")], allow_extra=True)
    db.flush()
    data = im.get_product_attributes(db, p)
    assert [f["is_extra"] for f in data["fields"]] == [False]
    assert data["extra_fields"][0]["is_required"] is False and data["extra_fields"][0]["is_identity"] is False


def test_thuoc_tinh_ngung_dung_khong_them_moi_duoc(db, admin):
    p = _create(db)
    old = _attr(db, "cu", active=False)
    assert im.list_addable_attributes(db, p) == []
    with pytest.raises(HTTPException) as exc:
        im.set_product_attributes(db, p, [_v(old, "x")], allow_extra=True)
    assert exc.value.status_code == 422


def test_khai_ma_moi_van_chi_nhan_thuoc_tinh_cua_loai(db, admin):
    p = _create(db)
    mau = _attr(db, "mau_sac")
    with pytest.raises(HTTPException) as exc:
        im.set_product_attributes(db, p, [_v(mau, "Xanh")])
    assert exc.value.status_code == 400


# ── Quản trị chạy trọn luồng duyệt (08/12/2026) ─────────────────────────────────
def test_quan_tri_tu_duyet_phieu_cua_minh(db, admin):
    from app.modules.product import status_service
    from app.modules.product.model import ProductStatus
    active = ProductStatus(code="ACTIVE", name="Đang hoạt động", allow_use=True, requires_approval=False, sort_order=1)
    paused = ProductStatus(code="PAUSED", name="Tạm ngưng", allow_use=False, requires_approval=True, sort_order=2)
    db.add_all([active, paused])
    db.flush()
    p = _create(db)
    change = status_service.request_change(db, p, paused.id, "thử", ADMIN)
    status_service.approve_change(db, change.id, "", ADMIN)
    db.refresh(p)
    assert p.status_id == paused.id
    row = status_service.serialize_changes(db, [change])[0]
    assert row["has_decision"] is True
    #  người thường vẫn không tự duyệt
    other = status_service.request_change(db, p, active.id, "x", STAFF)
    assert other.state == 2     # APPLIED: Đang hoạt động không cần duyệt
    assert status_service.serialize_changes(db, [other])[0]["has_decision"] is False
