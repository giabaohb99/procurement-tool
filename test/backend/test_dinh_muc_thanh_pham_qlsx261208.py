"""Định mức thành phẩm (BĐM) và trừ theo thùng chẵn — kế hoạch 261207, đợt 08/12/2026.

Luật đang canh:
- lưu BĐM: vật tư phải có trên danh mục, không lặp, không chứa chính mã thành phẩm; lưu là về Nháp, sửa bản đã duyệt cũng về Nháp;
- chưa lập thì trả gợi ý: BTP từ thuộc tính Mã BTP ruột (g / 1000 khi BTP tính kg) + thành phần định mức bao bì;
- kế hoạch NVL / lệnh gia công dùng BĐM ĐÃ DUYỆT (có BTP, thùng con, bên cấp), bản nháp thì lùi về định mức bao bì;
- `whole_pack_size` chỉ nhận số dùng dạng 1 / n.
"""
from decimal import Decimal

import pytest
from fastapi import HTTPException

from app.core.item_master_codes import AttributeDataType as T
from app.core.packaging_price_codes import PackagingRole
from app.core.production_codes import FinishedBomRole as R, FinishedBomStatus as S, SupplySource
from app.modules.finished_bom import service as fb
from app.modules.finished_bom.schema import FinishedBomIn
from app.modules.item_master.model import Attribute, ProductAttribute
from app.modules.packaging_cost.model import PackagingBom, PackagingBomPart
from app.modules.product.model import Product
from app.modules.production_order.material_plan import bom_for, whole_pack_size


class _User:
    id = 1


def _p(db, code, unit="Cái"):
    p = Product(code=code, name=f"Mã {code}", unit=unit)
    db.add(p)
    db.flush()
    return p


@pytest.fixture
def fg(db):
    fg = _p(db, "HH0001", "Gói")
    for c in ("NTN0001", "NDT0001", "THC0228", "THC0235"):
        _p(db, c)
    _p(db, "BTPR0001", "Kg")
    bom = PackagingBom(fg_code="HH0001", carton_qty=400)
    db.add(bom)
    db.flush()
    for role, code in ((PackagingRole.LABEL, "NTN0001"), (PackagingRole.CARTON_LABEL, "NDT0001"),
                       (PackagingRole.CARTON, "THC0228")):
        db.add(PackagingBomPart(bom_id=bom.id, part_type=int(role), part_code=code))
    a_btp = Attribute(code="ma_btp_ruot", name="Mã BTP ruột", data_type=int(T.TEXT))
    a_g = Attribute(code="the_tich_quy_doi", name="Thể tích quy đổi", data_type=int(T.NUMBER))
    db.add_all([a_btp, a_g])
    db.flush()
    db.add_all([ProductAttribute(product_id=fg.id, attribute_id=a_btp.id, value_text="BTPR0001"),
                ProductAttribute(product_id=fg.id, attribute_id=a_g.id, value_text="15", value_num=Decimal(15))])
    db.flush()
    db.refresh(bom)
    return fg


def _body(**over):
    lines = over.pop("lines", [
        {"material_code": "BTPR0001", "role": 1, "qty_per_unit": "0.015", "supply_source": 2},
        {"material_code": "NTN0001", "role": 4, "qty_per_unit": 1},
        {"material_code": "NDT0001", "role": 5, "qty_per_unit": "0.0025"},
        {"material_code": "THC0228", "role": 6, "qty_per_unit": "0.0025"},
        {"material_code": "THC0235", "role": 7, "qty_per_unit": "0.01"},
    ])
    return FinishedBomIn(lines=lines, **over)


def test_chua_lap_thi_goi_y_tu_btp_va_dinh_muc_bao_bi(db, fg):
    data = fb.serialize(db, fg)
    assert not data["exists"] and data["suggested"]
    got = [(ln["material_code"], ln["role"], ln["qty_per_unit"]) for ln in data["lines"]]
    assert got == [("BTPR0001", R.BTP, 0.015), ("NTN0001", R.LABEL, 1.0), ("NDT0001", R.CARTON_LABEL, 0.0025),
                   ("THC0228", R.CARTON, 0.0025)]
    assert data["lines"][0]["unit"] == "Kg"


def test_luu_chan_lap_thieu_ma_va_chinh_ma_thanh_pham(db, fg):
    with pytest.raises(HTTPException) as e:
        fb.save(db, fg, _body(lines=[{"material_code": "NTN0001", "qty_per_unit": 1},
                                     {"material_code": "NTN0001", "qty_per_unit": 1}]), _User())
    assert e.value.status_code == 422 and "lặp" in e.value.detail
    with pytest.raises(HTTPException) as e:
        fb.save(db, fg, _body(lines=[{"material_code": "KHONGCO", "qty_per_unit": 1}]), _User())
    assert "không có trong danh mục" in e.value.detail
    with pytest.raises(HTTPException) as e:
        fb.save(db, fg, _body(lines=[{"material_code": "HH0001", "qty_per_unit": 1}]), _User())
    assert "chính mã thành phẩm" in e.value.detail
    with pytest.raises(ValueError):
        _body(lines=[{"material_code": "NTN0001", "qty_per_unit": 0}])
    with pytest.raises(ValueError):
        _body(lines=[])


def test_nhap_khong_dung_cho_lenh_da_duyet_moi_dung_sua_lai_ve_nhap(db, fg):
    fb.save(db, fg, _body(), _User())
    assert fb.bom_of(db, "HH0001").status == S.DRAFT
    mats, _ = bom_for(db, "HH0001")
    assert [m["material_code"] for m in mats] == ["NTN0001", "NDT0001", "THC0228"]     # nháp: lùi về định mức bao bì
    fb.approve(db, fg, _User())
    with pytest.raises(HTTPException):
        fb.approve(db, fg, _User())
    mats, warnings = bom_for(db, "HH0001")
    assert not warnings
    got = {m["material_code"]: (m["role"], m["qty_per_unit"], m["supply_source"]) for m in mats}
    assert got["BTPR0001"] == ("BTP ruột", Decimal("0.015"), int(SupplySource.SUPPLIER))
    assert got["THC0235"] == ("Thùng con / hộp", Decimal("0.01"), int(SupplySource.COMPANY))
    fb.save(db, fg, _body(), _User())
    bom = fb.bom_of(db, "HH0001")
    assert bom.status == S.DRAFT and bom.approved_by == 0 and bom.approved_at is None
    assert [m["material_code"] for m in bom_for(db, "HH0001")[0]] == ["NTN0001", "NDT0001", "THC0228"]


def test_duyet_khi_chua_co_dinh_muc_bi_chan(db, fg):
    with pytest.raises(HTTPException) as e:
        fb.approve(db, fg, _User())
    assert e.value.status_code == 400


@pytest.mark.parametrize("per, n", [("0.0025", 400), ("0.01", 100), (Decimal(1) / 24, 24), ("0.083333", 12),
                                    ("0.041667", 24), ("0.015", None), ("0.00015", None), ("1", None), ("2", None),
                                    ("0", None), (None, None)])
def test_so_thanh_pham_moi_don_vi_vat_tu(per, n):
    assert whole_pack_size(Decimal(per) if per is not None else None) == n


def test_lenh_gia_cong_lam_tron_len_chi_vat_tu_dang_1_phan_n(db, fg):
    """Snapshot vật tư của lệnh: thùng / thùng con làm tròn lên số nguyên, BTP kg giữ 3 số lẻ (60,03 kg, không thành 61)."""
    from app.modules.outsource_order import service as oos
    from app.modules.outsource_order.model import OutsourceOrder

    fb.save(db, fg, _body(), _User())
    fb.approve(db, fg, _User())
    order = OutsourceOrder(code="LGC-T", product_code="HH0001", supplier_id=1, company_id=1, qty=Decimal(4002))
    db.add(order)
    db.flush()
    oos._snapshot_materials(db, order, 1)
    req = {m.material_code: m.qty_required for m in oos.materials_of(db, order.id)}
    assert req["BTPR0001"] == Decimal("60.030") and req["THC0228"] == 11 and req["THC0235"] == 41 and req["NTN0001"] == 4002
