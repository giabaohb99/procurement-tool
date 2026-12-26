"""bao-CR-810 — bản rà tích hợp Sản phẩm và Kho ngày 16/12/2026 (doc/erp/san-xuat/kiem-thu/261216-ra-tich-hop-san-pham-kho.md).

N2: phiếu kho đọc trạng thái mã. Mã *phí, dịch vụ* và mã tắt *Có quản tồn kho* bị chặn ở mọi phiếu (luật 4); mã ngưng hoặc tạm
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

    from sqlalchemy import update

    from app.modules.product.model import Product

    doc = receipt(env, 5, 1)
    #  Màn Sản phẩm nay chặn đổi loại khi còn tồn; dữ liệu cũ đổi trước khi có bộ chặn thì ghi thẳng câu lệnh để giả lập.
    env.db.execute(update(Product).where(Product.id == env.chai.id).values(item_role=int(ItemRole.FEE_SERVICE)))
    env.db.commit()
    env.db.expire_all()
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


#  Bản rà mã ngày 16/12/2026 (mục 1, 3): tồn không được kẹt khi mã đổi cờ; màn Nhận hàng ghi được mã không quản tồn.

def test_tat_hang_ton_kho_bi_chan_khi_ma_con_ton(env):
    receipt(env, 3, 1)
    env.chai.is_stock_item = False
    with pytest.raises(HTTPException) as exc:
        env.db.flush()
    assert "còn tồn" in exc.value.detail and "Có quản tồn kho" in exc.value.detail
    env.db.rollback()


def test_doi_sang_phi_dich_vu_bi_chan_khi_ma_con_ton(env):
    from app.core.product_codes import ItemRole

    receipt(env, 3, 1)
    env.chai.item_role = int(ItemRole.FEE_SERVICE)
    with pytest.raises(HTTPException) as exc:
        env.db.flush()
    assert "phí, dịch vụ" in exc.value.detail
    env.db.rollback()


def test_tat_hang_ton_kho_duoc_khi_da_xuat_het(env):
    receipt(env, 3, 1)
    assert post(env, make_doc(env, 2, "XUAT_KHAC", [{"qty": "3"}])).posted
    _set(env, is_stock_item=False)
    assert env.chai.is_stock_item is False


def test_nhan_hang_ma_khong_quan_ton_cong_thang_vao_lan_giao(env, client_as):
    from app.modules.stock.model import StockDoc
    from nhan_hang_factory import keeper_env, make_po, received

    _set(env, is_stock_item=False)
    po, item, (d1,) = make_po(env)
    res = client_as(keeper_env(env)).post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                                          json={"po_item_id": item.id, "delivery_id": d1.id, "warehouse_code": "HL",
                                                "qty": "7"})
    assert res.status_code == 200, res.text
    assert res.json()["data"]["doc_id"] is None
    assert str(received(env, d1)) in ("7", "7.000")
    assert env.db.query(StockDoc).filter(StockDoc.source_id == po.id).count() == 0
