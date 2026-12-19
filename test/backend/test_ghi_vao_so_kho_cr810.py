"""bao-CR-810 (A1 chốt 19/12/2026, phương án A) — nút *Ghi vào sổ kho* cho lần giao *Lệch* ở màn thủ kho.

Lần giao có Đã nhận (Thu mua ghi trước khi có sổ kho) mà Sổ kho 0, chưa có lần nhận: `stock_gap_qty` = phần lệch; bấm ghi thì máy
lập phần chênh ĐMH sang sổ kho (nguyên nhân 7) và sinh phiếu *Từ ĐMH*; Đã nhận trên ĐMH giữ nguyên, không cộng đôi.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, grant, keeper_env, make_po, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _delivery_row(client, po):
    res = client.get(f"/api/goods-receipt/purchase-orders/{po.id}")
    assert res.status_code == 200, res.text
    return res.json()["data"]["items"][0]["deliveries"][0]


def test_ghi_vao_so_kho_phan_lech_khong_cong_doi_dmh(env, client_as):  # noqa: F811
    from app.core.stock_codes import PoSyncMode, ReceiptDeltaCause
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock.model import PoReceiptDelta, StockDoc

    po, item, (d1,) = make_po(env, deliveries=((100, 40, None),))
    client = client_as(keeper_env(env))
    row = _delivery_row(client, po)
    assert row["is_mismatch"] and row["stock_qty"] == 0 and row["stock_gap_qty"] == 40
    url = f"/api/goods-receipt/deliveries/{d1.id}/stock-fill"
    assert client.post(url, json={"qty": "41"}).status_code == 400          # không vượt phần lệch
    assert client.post(url, json={"qty": "0"}).status_code == 422
    res = client.post(url, json={"qty": "30"})
    assert res.status_code == 200, res.text
    assert res.json()["data"]["sync_errors"] == []
    env.db.expire_all()
    assert Decimal(str(env.db.query(PODelivery).filter(PODelivery.id == d1.id).one().received_qty)) == Decimal("40")
    (delta,) = env.db.query(PoReceiptDelta).filter(PoReceiptDelta.delivery_id == d1.id).all()
    assert int(delta.cause) == int(ReceiptDeltaCause.KEEPER_FILL)
    (doc,) = env.db.query(StockDoc).filter(StockDoc.source_id == po.id).all()
    assert int(doc.po_sync_mode) == int(PoSyncMode.FROM_PO)
    row = _delivery_row(client, po)
    assert row["stock_qty"] == 30 and row["stock_gap_qty"] == 10
    log = client.get(f"/api/goods-receipt/deliveries/{d1.id}/log").json()["data"]["items"]
    assert log[0]["message"].startswith("Ghi vào sổ kho 30")
    assert client.post(url, json={"qty": "10"}).status_code == 200
    row = _delivery_row(client, po)
    assert row["stock_gap_qty"] == 0 and not row["is_mismatch"]
    assert client.post(url, json={"qty": "1"}).status_code == 400          # hết phần lệch


def test_ghi_vao_so_kho_nguoi_ngoai_404_va_lan_giao_khop_khong_co_nut(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    assert _delivery_row(client, po)["stock_gap_qty"] == 0
    assert client.post(f"/api/goods-receipt/deliveries/{d1.id}/stock-fill", json={"qty": "1"}).status_code == 400
    outsider = make_user(env, "thukho_ngoai_fill")
    grant(env, outsider, "goods_receipt", "own", ("read", "write"))
    assert client_as(outsider).post(f"/api/goods-receipt/deliveries/{d1.id}/stock-fill", json={"qty": "1"}).status_code == 404
