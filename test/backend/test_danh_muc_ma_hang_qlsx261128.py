"""QLSX đợt đầu (kế hoạch 261128 P1) — loại mã, gợi ý mã, mẫu mã, thuộc tính theo loại, kiểm trùng.

Luật đang canh (`doc/erp/san-xuat/chuc-nang/13-cong-cu-qlsx-dot-dau.md` CN-SX-01, 02):
- mã gợi ý theo tiền tố + số chạy, hoặc tiền tố + 4 số cuối mã HH (trùng thì .1, .2);
- tạo mã có loại thì phải đúng tiền tố VÀ đúng mẫu số; gắn loại cho mã cũ chỉ xét tiền tố;
- thiếu thuộc tính bắt buộc → 422; trùng bộ thuộc tính định danh với mã khác cùng loại → 409, chặn ở dịch vụ;
- giá trị chọn đã có mã dùng thì không xóa mà chuyển ngưng dùng.
"""
import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.core.item_master_codes import AttributeDataType as T, ItemCodeRule as R, ItemKind as K
from app.modules.item_master import service
from app.modules.item_master.model import Attribute, AttributeOption, CodeTypeAttribute, ItemCodeType, ProductAttribute
from app.modules.item_master.schema import (AttributeOptionIn, ItemCodeTypeCreate, ProductAttributeValueIn)
from app.modules.product.model import Product
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401  (fixture)


def _type(db, code, rule=R.SEQUENCE, kind=K.PACKAGING, width=4, active=True) -> ItemCodeType:
    t = ItemCodeType(code=code, name=code, item_kind=int(kind), code_rule=int(rule), number_width=width, is_active=active)
    db.add(t)
    db.flush()
    return t


def _attr(db, code, dtype=T.TEXT, options=()) -> Attribute:
    a = Attribute(code=code, name=code.upper(), data_type=int(dtype))
    db.add(a)
    db.flush()
    for i, v in enumerate(options):
        db.add(AttributeOption(attribute_id=a.id, value=v, sort_order=i))
    db.flush()
    return a


def _link(db, t, a, required=False, identity=False, order=0):
    db.add(CodeTypeAttribute(code_type_id=t.id, attribute_id=a.id, is_required=required, is_identity=identity,
                             sort_order=order))
    db.flush()


def _product(db, code, t=None, hh="") -> Product:
    p = Product(code=code, name=code, hh_code=hh, code_type_id=t.id if t else 0)
    db.add(p)
    db.flush()
    return p


def _v(attr, value):
    return ProductAttributeValueIn(attribute_id=attr.id, value=value)


def _opt(db, attr, value) -> int:
    return db.query(AttributeOption).filter_by(attribute_id=attr.id, value=value).one().id


# ── Gợi ý mã ─────────────────────────────────────────────────────────────────────
def test_goi_y_ma_so_chay_lay_so_lon_nhat_cung_mau(db):
    t = _type(db, "NAP")
    for c in ("NAP0001", "NAP0187", "NAP12345", "NAPX001", "NA0999"):   # 5 chữ số / chữ lẫn / tiền tố khác: không tính
        _product(db, c)
    assert service.suggest_code(db, t) == "NAP0188"


def test_goi_y_ma_so_chay_khi_chua_co_ma_nao(db):
    assert service.suggest_code(db, _type(db, "PĐG")) == "PĐG0001"


def test_goi_y_ma_theo_ma_hh_them_hau_to_khi_trung(db):
    t = _type(db, "NHG", rule=R.HH_SUFFIX)
    assert service.suggest_code(db, t, "HH4995") == "NHG4995"
    _product(db, "NHG4995")
    _product(db, "NHG4995.1")
    assert service.suggest_code(db, t, "HH4995") == "NHG4995.2"
    assert service.suggest_code(db, t, "HH00035") == "NHG0035"      # mã HH 5 chữ số: lấy 4 số cuối


def test_goi_y_ma_theo_ma_hh_bat_buoc_co_ma_hh(db):
    with pytest.raises(HTTPException) as exc:
        service.suggest_code(db, _type(db, "NDT", rule=R.HH_SUFFIX), "")
    assert exc.value.status_code == 400


def test_loai_ma_nhap_tay_khong_goi_y(db):
    assert service.suggest_code(db, _type(db, "HH", rule=R.MANUAL)) == ""


# ── Mẫu mã khi tạo / gắn loại ────────────────────────────────────────────────────
@pytest.mark.parametrize("code,ok", [("CPT0256", True), ("CPT256", False), ("CPT02567", False), ("CHT0256", False),
                                     ("CPT0256.1", False)])
def test_tao_ma_phai_dung_mau_cua_loai(db, code, ok):
    t = _type(db, "CPT")
    if ok:
        assert service.check_code_matches_type(db, code, t.id, creating=True).id == t.id
    else:
        with pytest.raises(HTTPException) as exc:
            service.check_code_matches_type(db, code, t.id, creating=True)
        assert exc.value.status_code == 400


def test_gan_loai_cho_ma_cu_chi_xet_tien_to(db):
    t = _type(db, "NVL", width=5)
    assert service.check_code_matches_type(db, "NVL00001", t.id, creating=False)
    with pytest.raises(HTTPException):
        service.check_code_matches_type(db, "VT00001", t.id, creating=False)


def test_loai_ma_ngung_dung_khong_tao_ma_moi(db):
    t = _type(db, "BTPM", active=False)
    with pytest.raises(HTTPException) as exc:
        service.check_code_matches_type(db, "BTPM0001", t.id, creating=True)
    assert "ngưng dùng" in exc.value.detail


def test_schema_loai_ma_chan_tien_to_rong_va_bo_ma_la():
    with pytest.raises(ValidationError):
        ItemCodeTypeCreate(code=" ", name="x")
    with pytest.raises(ValidationError):
        ItemCodeTypeCreate(code="CPT", name="x", item_kind=9)
    with pytest.raises(ValidationError):
        ItemCodeTypeCreate(code="X" * 21, name="x")
    assert ItemCodeTypeCreate(code=" cpt ", name="x").code == "CPT"


# ── Thuộc tính và kiểm trùng ─────────────────────────────────────────────────────
@pytest.fixture
def chai(db):
    t = _type(db, "CPT")
    co = _attr(db, "co_chai", T.NUMBER)
    mau = _attr(db, "mau", T.SELECT, ("Trắng", "Đỏ"))
    note = _attr(db, "ghi_chu", T.TEXT)
    _link(db, t, co, required=True, identity=True, order=1)
    _link(db, t, mau, required=True, identity=True, order=2)
    _link(db, t, note, order=3)
    return t, co, mau, note


def test_thieu_thuoc_tinh_bat_buoc_bi_chan(db, chai):
    t, co, mau, note = chai
    p = _product(db, "CPT0001", t)
    with pytest.raises(HTTPException) as exc:
        service.set_product_attributes(db, p, [_v(co, 35)])
    assert exc.value.status_code == 422 and "MAU" in exc.value.detail


def test_trung_bo_dinh_danh_voi_ma_khac_cung_loai_bi_chan(db, chai):
    t, co, mau, note = chai
    p1, p2 = _product(db, "CPT0001", t), _product(db, "CPT0002", t)
    service.set_product_attributes(db, p1, [_v(co, "35"), _v(mau, _opt(db, mau, "Trắng")), _v(note, "a")])
    db.flush()
    with pytest.raises(HTTPException) as exc:   # 35 và 35.0 là MỘT giá trị; ghi chú không tính vì không định danh
        service.set_product_attributes(db, p2, [_v(co, 35.0), _v(mau, _opt(db, mau, "Trắng")), _v(note, "b")])
    assert exc.value.status_code == 409 and "CPT0001" in exc.value.detail
    service.set_product_attributes(db, p2, [_v(co, 35), _v(mau, _opt(db, mau, "Đỏ"))])   # khác màu: qua


def test_kiem_trung_truoc_khi_luu_va_bo_qua_chinh_no(db, chai):
    t, co, mau, _ = chai
    p1 = _product(db, "CPT0001", t)
    vals = [_v(co, 35), _v(mau, _opt(db, mau, "Trắng"))]
    service.set_product_attributes(db, p1, vals)
    db.flush()
    assert service.check_duplicate(db, t.id, vals) == ["CPT0001"]
    assert service.check_duplicate(db, t.id, vals, exclude_product_id=p1.id) == []
    assert service.check_duplicate(db, t.id, [_v(co, 35)]) == []      # thiếu một ô định danh: chưa đủ để kết luận


def test_o_dinh_danh_khong_bat_buoc_de_trong_van_bi_kiem_trung(db, chai):
    """Lỗi bắt được khi bấm thử 28/11: CPT0001 lưu được bộ thuộc tính trùng y CPT0105 vì ô định danh KHÔNG bắt buộc
    "Nhận diện riêng" để trống, và luật cũ bỏ qua kiểm trùng khi thiếu bất kỳ ô định danh nào."""
    t, co, mau, _ = chai
    nhan_dien = _attr(db, "nhan_dien_rieng", T.TEXT)
    _link(db, t, nhan_dien, identity=True, order=4)
    p1, p2, p3 = _product(db, "CPT0001", t), _product(db, "CPT0002", t), _product(db, "CPT0003", t)
    white = _opt(db, mau, "Trắng")
    service.set_product_attributes(db, p1, [_v(co, 43), _v(mau, white)])
    db.flush()
    with pytest.raises(HTTPException) as exc:     # cùng để trống "Nhận diện riêng": trùng
        service.set_product_attributes(db, p2, [_v(co, 43), _v(mau, white), _v(nhan_dien, "")])
    assert exc.value.status_code == 409 and "CPT0001" in exc.value.detail
    service.set_product_attributes(db, p3, [_v(co, 43), _v(mau, white), _v(nhan_dien, "logo IDA")])   # khác: qua
    db.flush()
    with pytest.raises(HTTPException):            # mã thứ tư cùng "logo IDA": trùng CPT0003
        service.set_product_attributes(db, _product(db, "CPT0004", t), [_v(co, 43), _v(mau, white), _v(nhan_dien, "Logo  ida")])


def test_khong_kiem_trung_khac_loai_ma(db, chai):
    t, co, mau, _ = chai
    t2 = _type(db, "CPV")
    _link(db, t2, co, identity=True)
    _link(db, t2, mau, identity=True)
    p1, p2 = _product(db, "CPT0001", t), _product(db, "CPV0001", t2)
    white = _opt(db, mau, "Trắng")
    service.set_product_attributes(db, p1, [_v(co, 35), _v(mau, white)])
    db.flush()
    service.set_product_attributes(db, p2, [_v(co, 35), _v(mau, white)])   # khác loại mã: không chặn


@pytest.mark.parametrize("attr,bad", [("co", "ba lam"), ("co", "1e20"), ("mau", 999999), ("mau", "trắng")])
def test_sai_kieu_gia_tri_tra_422(db, chai, attr, bad):
    t, co, mau, _ = chai
    p = _product(db, "CPT0001", t)
    with pytest.raises(HTTPException) as exc:
        service.set_product_attributes(db, p, [_v(co, 35), _v(mau, _opt(db, mau, "Đỏ")), _v({"co": co, "mau": mau}[attr], bad)])
    assert exc.value.status_code == 422


def test_thuoc_tinh_khong_thuoc_loai_ma_bi_tu_choi(db, chai):
    t, co, mau, _ = chai
    other = _attr(db, "ham_luong", T.NUMBER)
    p = _product(db, "CPT0001", t)
    with pytest.raises(HTTPException) as exc:
        service.set_product_attributes(db, p, [_v(co, 35), _v(mau, _opt(db, mau, "Đỏ")), _v(other, 5)])
    assert exc.value.status_code == 422


def test_xoa_gia_tri_khong_bat_buoc_va_doc_lai(db, chai):
    t, co, mau, note = chai
    p = _product(db, "CPT0001", t)
    service.set_product_attributes(db, p, [_v(co, 35), _v(mau, _opt(db, mau, "Đỏ")), _v(note, "logo IDA")])
    db.flush()
    changed = service.set_product_attributes(db, p, [_v(note, "")])
    db.flush()
    assert changed == ["GHI_CHU"]
    got = {f["code"]: f["value"] for f in service.get_product_attributes(db, p)["fields"]}
    assert got == {"co_chai": "35", "mau": _opt(db, mau, "Đỏ"), "ghi_chu": None}


def test_ma_chua_gan_loai_khong_khai_thuoc_tinh(db, chai):
    with pytest.raises(HTTPException) as exc:
        service.set_product_attributes(db, _product(db, "XX0001"), [])
    assert exc.value.status_code == 400


def test_bo_thuoc_tinh_khoi_loai_khong_mat_gia_tri_da_luu(db, chai):
    t, co, mau, note = chai
    p = _product(db, "CPT0001", t)
    service.set_product_attributes(db, p, [_v(co, 35), _v(mau, _opt(db, mau, "Đỏ")), _v(note, "logo")])
    db.flush()
    service.set_type_attributes(db, t.id, [])
    db.flush()
    data = service.get_product_attributes(db, p)
    #  Kế hoạch 261207: giá trị còn lại chuyển thành thuộc tính RIÊNG của mã (sửa / gỡ được ngay trên trang sản phẩm).
    assert data["fields"] == [] and {o["value_text"] for o in data["extra_fields"]} == {"35", "Đỏ", "logo"}
    assert all(o["is_extra"] for o in data["extra_fields"])


def test_gia_tri_chon_da_dung_chi_ngung_khong_xoa(db, chai):
    t, co, mau, _ = chai
    p = _product(db, "CPT0001", t)
    red = _opt(db, mau, "Đỏ")
    service.set_product_attributes(db, p, [_v(co, 35), _v(mau, red)])
    db.flush()
    service.set_attribute_options(db, mau.id, [AttributeOptionIn(value="Xanh")])
    db.flush()
    rows = {o.value: o.is_active for o in db.query(AttributeOption).filter_by(attribute_id=mau.id).all()}
    assert rows == {"Đỏ": False, "Xanh": True}          # Trắng chưa ai dùng: xóa hẳn; Đỏ đang dùng: ngưng
    fields = service.get_product_attributes(db, p)["fields"]
    assert next(f for f in fields if f["code"] == "mau")["value_text"] == "Đỏ"


def test_danh_sach_gia_tri_chon_khong_duoc_trung(db, chai):
    _, _, mau, _ = chai
    with pytest.raises(HTTPException):
        service.set_attribute_options(db, mau.id, [AttributeOptionIn(value="Trắng"), AttributeOptionIn(value=" trang ")])


# ── API ──────────────────────────────────────────────────────────────────────────
@pytest.fixture
def api(db, seed, cap_quyen, client_as):  # noqa: F811
    cap_quyen(seed.u_req_id, "product", scope="all", read=True, create=True, write=True)
    cap_quyen(seed.u_req_id, "item_group", scope="all", read=True, create=True, write=True, delete=True)
    return client_as(db.get(User, seed.u_req_id))


def test_api_tao_ma_sai_tien_to_400_dung_mau_201(db, api, chai):
    t = chai[0]
    db.commit()
    bad = api.post("/api/products", json={"code": "CHT0001", "name": "x", "code_type_id": t.id})
    assert bad.status_code == 400
    ok = api.post("/api/products", json={"code": "CPT0001", "name": "x", "code_type_id": t.id})
    assert ok.status_code == 201 and ok.json()["data"]["code_type_code"] == "CPT"


def test_api_goi_y_ma_va_loc_theo_nhom(db, api, chai):
    t = chai[0]
    _product(db, "CPT0009", t)
    _product(db, "NLT0001", _type(db, "NLT", kind=K.RAW_MATERIAL))
    db.commit()
    assert api.get(f"/api/products/meta/suggest-code?code_type_id={t.id}").json()["data"]["code"] == "CPT0010"
    items = api.get(f"/api/products?item_kind={int(K.PACKAGING)}").json()["data"]["items"]
    assert {i["code"] for i in items} == {"CPT0009"} and items[0]["item_kind"] == int(K.PACKAGING)


def test_api_luu_thuoc_tinh_trung_409(db, api, chai):
    t, co, mau, _ = chai
    p1, p2 = _product(db, "CPT0001", t), _product(db, "CPT0002", t)
    white = _opt(db, mau, "Trắng")
    db.commit()
    body = {"values": [{"attribute_id": co.id, "value": 35}, {"attribute_id": mau.id, "value": white}]}
    assert api.put(f"/api/products/{p1.id}/attributes", json=body).status_code == 200
    r = api.put(f"/api/products/{p2.id}/attributes", json=body)
    assert r.status_code == 409
    assert db.query(ProductAttribute).filter_by(product_id=p2.id).count() == 0


def test_api_xoa_loai_ma_dang_gan_ma_bi_chan(db, api, chai):
    t = chai[0]
    _product(db, "CPT0001", t)
    db.commit()
    assert api.delete(f"/api/item-code-types/{t.id}").status_code == 400
    assert api.get(f"/api/item-code-types/{t.id}").json()["data"]["code"] == "CPT"


def test_api_khong_quyen_cau_hinh_thi_khong_sua_bo_thuoc_tinh(db, seed, cap_quyen, client_as, chai):  # noqa: F811
    cap_quyen(seed.u_req_id, "item_group", scope="all", read=True)
    db.commit()
    c = client_as(db.get(User, seed.u_req_id))
    assert c.put(f"/api/item-code-types/{chai[0].id}/attributes", json={"items": []}).status_code == 403
