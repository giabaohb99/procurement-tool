"""bao-CR-810 — bản rà tích hợp Sản phẩm và Kho ngày 16/12/2026 (doc/erp/san-xuat/kiem-thu/261216-ra-tich-hop-san-pham-kho.md).

N2: phiếu kho đọc trạng thái mã. Mã *phí, dịch vụ* và mã tắt *Hàng tồn kho* bị chặn ở mọi phiếu (luật 4); mã ngưng hoặc tạm
ngưng chỉ cảnh báo khi nhập (luật 38); phiếu hủy không kiểm. Đường ĐMH -> kho bỏ qua mã không vào sổ.
N1: mã đã có dòng sổ ở sổ kho mới thì không đổi được đơn vị tồn (luật 20); phiếu nháp không tính.
"""
import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import build_stock_env, cancel, make_doc, post, receipt


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _set(env, **values):
    for key, value in values.items():
        setattr(env.chai, key, value)
    env.db.commit()


def _messages(issues) -> str:
    return " | ".join(i.message for i in issues)


def test_ma_phi_dich_vu_bi_chan_o_moi_phieu(env):
    from app.core.product_codes import ItemRole

    _set(env, item_role=int(ItemRole.FEE_SERVICE))
    result = post(env, make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}]))
    assert not result.posted and "là phí, dịch vụ" in _messages(result.errors)


def test_ma_tat_hang_ton_kho_bi_chan(env):
    _set(env, is_stock_item=False)
    result = post(env, make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}]))
    assert not result.posted and "không quản tồn" in _messages(result.errors)


@pytest.mark.parametrize("status, word", [(3, "ngưng dùng"), (2, "tạm ngưng")])
def test_ma_ngung_hoac_tam_ngung_chi_canh_bao_khi_nhap(env, status, word):
    _set(env, biz_status=status)
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "1"}])
    first = post(env, doc, ack=False)
    assert not first.posted and not first.errors and word in _messages(first.warnings)
    assert post(env, doc, ack=True).posted


def test_ma_ngung_xuat_ton_con_lai_khong_canh_bao_luat_38(env):
    receipt(env, 5, 1)
    _set(env, biz_status=3)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "2"}])
    result = post(env, doc, ack=False)
    assert all(i.rule != 38 for i in (*result.errors, *result.warnings))


def test_phieu_huy_khong_kiem_trang_thai_ma(env):
    from app.core.product_codes import ItemRole

    doc = receipt(env, 5, 1)
    _set(env, item_role=int(ItemRole.FEE_SERVICE))
    cancel(env, doc)                                   # hủy được phiếu cũ dù mã nay là phí, dịch vụ


def test_dmh_sang_kho_bo_qua_ma_khong_vao_so(env):
    from nhan_hang_factory import deltas, make_po
    from test_dong_bo_dmh_sang_kho_cr810 import _change

    _set(env, is_stock_item=False)
    po, item, (d1,) = make_po(env)
    _change(env, po, d1, 10)
    assert deltas(env, po) == []


def test_doi_don_vi_bi_chan_khi_ma_da_co_dong_so(env):
    receipt(env, 3, 1)
    env.chai.unit = "Cuộn"
    with pytest.raises(HTTPException) as exc:
        env.db.flush()
    assert "không đổi được đơn vị tồn" in exc.value.detail
    env.db.rollback()


def test_doi_don_vi_van_duoc_khi_chi_co_phieu_chua_xac_nhan(env):
    make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}])
    env.chai.unit = "Cuộn"
    env.db.commit()
    assert env.chai.unit == "Cuộn"
