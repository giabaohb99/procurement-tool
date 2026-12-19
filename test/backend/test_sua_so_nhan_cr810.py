"""bao-CR-810 (A1 giao 19/12/2026, sửa số nhận PO00385) — nút *Sửa số nhận* ở *Các lần nhận* của màn thủ kho.

`POST /api/goods-receipt/receipts/{doc_id}/correct`: máy hủy phiếu nhập cũ rồi ghi lần nhận mới cùng lần giao, kho, ngày; ĐMH trừ
số cũ cộng số mới; lý do vào nhật ký lần giao. Kiểm điều kiện TRƯỚC khi hủy: sai thì phiếu cũ còn nguyên. Vượt SL đặt chỉ cảnh báo.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, grant, keeper_env, make_po, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _record(client, po, item, delivery, qty):
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "delivery_id": delivery.id, "warehouse_code": "HL", "qty": qty})
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _docs(env, po):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).filter(StockDoc.source_id == po.id, StockDoc.reverses_doc_id.is_(None)).order_by(StockDoc.id).all()


def test_sua_so_nhan_huy_cu_ghi_moi_dmh_dung_so_va_co_nhat_ky(env, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.purchase_order.model import PODelivery

    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    first = _record(client, po, item, d1, "60")
    res = client.post(f"/api/goods-receipt/receipts/{first['doc_id']}/correct", json={"qty": "45", "reason": "đếm lại thiếu"})
    assert res.status_code == 200, res.text
    body = res.json()["data"]
    assert body["cancelled_doc_no"] == first["doc_no"] and body["posted"] and body["doc_id"] != first["doc_id"]
    old, new = _docs(env, po)
    assert int(old.status) == int(StockDocStatus.CANCELLED) and int(new.status) == int(StockDocStatus.POSTED)
    assert new.doc_date == old.doc_date and new.warehouse_id == old.warehouse_id
    d1 = env.db.query(PODelivery).filter(PODelivery.id == d1.id).one()
    assert Decimal(str(d1.received_qty)) == Decimal("45")
    log = client.get(f"/api/goods-receipt/deliveries/{d1.id}/log").json()["data"]["items"]
    assert log[0]["message"].startswith(f"Sửa số nhận phiếu {first['doc_no']}: 60 thành 45")
    assert "đếm lại thiếu" in log[0]["message"] and body["doc_no"] in log[0]["message"]


def test_sua_so_nhan_vuot_ke_hoach_chi_canh_bao(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    first = _record(client, po, item, d1, "60")
    res = client.post(f"/api/goods-receipt/receipts/{first['doc_id']}/correct", json={"qty": "130", "reason": "giao dư"})
    assert res.status_code == 200, res.text
    assert any("vượt SL đặt" in w for w in res.json()["data"]["warnings"])


def test_sua_so_nhan_bi_chan_truoc_khi_huy(env, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)
    client = client_as(keeper)
    first = _record(client, po, item, d1, "60")
    url = f"/api/goods-receipt/receipts/{first['doc_id']}/correct"
    assert client.post(url, json={"qty": "60", "reason": "x"}).status_code == 400          # số mới bằng số cũ
    assert client.post(url, json={"qty": "0", "reason": "x"}).status_code == 422
    assert client.post(url, json={"qty": "50", "reason": ""}).status_code == 422
    outsider = make_user(env, "thukho_ngoai")
    grant(env, outsider, "goods_receipt", "own", ("read", "write"))
    assert client_as(outsider).post(url, json={"qty": "50", "reason": "x"}).status_code == 404
    (doc,) = _docs(env, po)
    assert int(doc.status) == int(StockDocStatus.POSTED)                                   # chưa hủy gì
    assert client.post(f"/api/goods-receipt/receipts/{first['doc_id']}/cancel", json={"reason": "nhầm"}).status_code == 200
    assert client.post(url, json={"qty": "50", "reason": "x"}).status_code == 400          # phiếu đã hủy
