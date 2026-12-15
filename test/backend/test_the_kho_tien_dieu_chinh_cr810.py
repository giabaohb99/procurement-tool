"""bao-CR-810, chạy thử giá kho 15/12 (G1, G3): khối *Tiền trong kỳ* của thẻ kho (`GET /api/stock/items/{code}`, `period`).

- Dòng chỉ đổi giá trị (`qty` 0, như phiếu ngầm theo giá ĐMH) cộng vào `adjust_value`, không làm phồng `in_value` / `out_value`.
- `expense_value` = phần vào chi phí của các dòng điều chỉnh trong kỳ (dòng chỉ vào chi phí không có dòng sổ kho).
- Người thiếu `stock_value.read`: cả khối là null như cũ.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import cancel, issue, make_doc, post
from nhan_hang_factory import build_stock_env, grant, make_po, make_user

D = Decimal


@pytest.fixture
def env(db):
    from app.modules.catalog.model import Warehouse

    env = build_stock_env(db)
    env.db.add(Warehouse(code="KHOTONG", name="Kho tổng", level=0, sub_kind=0, warehouse_type=0, is_group=True, is_active=True))
    env.db.commit()
    return env


def _reprice(env, item, price):
    from app.modules.stock.po_price_sync import sync_po_prices

    item.price = price
    env.db.commit()
    sync_po_prices(env.db, item.po_id, 1)
    env.db.expire_all()


def _viewer(env, name, money=True):
    user = make_user(env, name)
    grant(env, user, "stock", "all", ("read",))
    if money:
        grant(env, user, "stock_value", "all", ("read",))
    return user


def _period(env, client_as, user):
    res = client_as(user).get(f"/api/stock/items/{env.chai.code}")
    assert res.status_code == 200, res.text
    period = res.json()["data"]["period"]
    return period and {k: D(str(v)) for k, v in period.items() if k.endswith("_value")}


def _received_issued_repriced(env):
    """ĐMH 100 cái giá 1.000 vào HL, xuất 40, sửa 1.100: 60 cái còn lại +6.000 vào tồn, 40 cái đã đi 4.000 vào chi phí."""
    po, item, (d1,) = make_po(env)
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "100", "source_line_id": d1.id}], source_type=1, source_id=po.id,
                   source_code=po.code, partner_id=env.supplier.id)
    assert post(env, doc).posted
    _, result = issue(env, 40)
    assert result.posted
    _reprice(env, item, 1100)
    return item


def test_dieu_chinh_gia_tri_tach_rieng_khong_lam_phong_nhap_xuat(env, client_as):
    _received_issued_repriced(env)
    period = _period(env, client_as, _viewer(env, "ke_toan"))
    assert (period["in_value"], period["out_value"]) == (D(100000), D(40000))
    assert (period["adjust_value"], period["expense_value"]) == (D(6000), D(4000))
    assert period["closing_value"] == period["opening_value"] + D(100000) - D(40000) + D(6000) == D(66000)


def test_sua_ve_gia_cu_thi_hai_tong_ve_0(env, client_as):
    item = _received_issued_repriced(env)
    _reprice(env, item, 1000)
    period = _period(env, client_as, _viewer(env, "ke_toan_2"))
    assert (period["in_value"], period["out_value"], period["adjust_value"], period["expense_value"]) == (
        D(100000), D(40000), D(0), D(0))
    assert period["closing_value"] == D(60000)


def test_huy_phieu_dieu_chinh_tay_cong_ca_hai_chieu_vao_adjust_value(env, client_as):
    """Phiếu điều chỉnh giá trị lập tay +5.000 rồi hủy: dòng gốc và dòng hủy đều chỉ đổi giá trị, tổng 0; nhập / xuất không đổi."""
    from kho_factory import receipt

    receipt(env, 10, cost=1000)
    adjust = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "5000"}])
    assert post(env, adjust).posted
    assert cancel(env, adjust).posted
    period = _period(env, client_as, _viewer(env, "ke_toan_3"))
    assert (period["in_value"], period["out_value"], period["adjust_value"]) == (D(10000), D(0), D(0))


def test_thieu_quyen_tien_thi_ca_khoi_null(env, client_as):
    _received_issued_repriced(env)
    assert _period(env, client_as, _viewer(env, "thu_kho", money=False)) is None
