"""bao-CR-810 (A1 giao 19/12/2026, việc Kho số 5) — nhật ký một lần giao ở màn thủ kho nhận hàng theo ĐMH.

`GET /api/goods-receipt/deliveries/{id}/log`: ai ghi lần nhận, ai sửa kết quả kiểm (cũ → mới), ai hủy lần nhận, lúc nào; mới nhất
trước; dòng của lần giao khác không lẫn vào; người không thấy lần giao nhận 404; dòng cũ không gắn cha vẫn đọc được theo câu.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, grant, keeper_env, make_po, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _log(client, delivery):
    res = client.get(f"/api/goods-receipt/deliveries/{delivery.id}/log")
    assert res.status_code == 200, res.text
    return res.json()["data"]["items"]


def _receipt_doc(env, po):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).filter(StockDoc.source_id == po.id, StockDoc.reverses_doc_id.is_(None)).one()


def test_nhat_ky_lan_giao_ghi_sua_huy_moi_nhat_truoc(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)
    client = client_as(keeper)
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "delivery_id": d1.id, "warehouse_code": "HL", "qty": "60"})
    assert res.status_code == 200, res.text
    assert client.patch(f"/api/goods-receipt/deliveries/{d1.id}", json={"qc_result": "Đạt"}).status_code == 200
    doc = _receipt_doc(env, po)
    res = client.post(f"/api/goods-receipt/receipts/{doc.id}/cancel", json={"reason": "ghi nhầm số"})
    assert res.status_code == 200, res.text
    rows = _log(client, d1)
    messages = [r["message"] for r in rows]
    assert len(rows) == 3 and all(r["by"] and r["at"] for r in rows)
    assert messages[0].startswith(f"Hủy lần nhận phiếu {doc.doc_no}") and messages[0].endswith("ghi nhầm số")
    assert "kiểm lúc giao trống → Đạt" in messages[1]
    assert messages[2].startswith("Ghi lần nhận 60") and doc.doc_no in messages[2]
    assert not any("1000" in m for m in messages)                       # câu không có giá


def test_nhat_ky_khong_lan_lan_giao_khac_va_nguoi_ngoai_404(env, client_as):  # noqa: F811
    from app.core.audit import record

    po, item, (d1, d2) = make_po(env, deliveries=((50, 0, None), (50, 0, None)))
    keeper = keeper_env(env)
    client = client_as(keeper)
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "delivery_id": d2.id, "warehouse_code": "HL", "qty": "10"})
    assert res.status_code == 200, res.text
    assert _log(client, d1) == []
    assert len(_log(client, d2)) == 1
    #  Dòng cũ (trước 19/12, không gắn cha) vẫn nhận theo câu *lần giao N mã X*.
    record(env.db, keeper.id, "purchase_order", po.id, "receive", f"Sửa lần giao {d1.delivery_no} mã {item.product_code}")
    assert [r["message"] for r in _log(client, d1)] == [f"Sửa lần giao {d1.delivery_no} mã {item.product_code}"]
    outsider = make_user(env, "thukho_khac")
    grant(env, outsider, "goods_receipt", "own", ("read", "write"))
    assert client_as(outsider).get(f"/api/goods-receipt/deliveries/{d1.id}/log").status_code == 404
    assert client.get("/api/goods-receipt/deliveries/999999/log").status_code == 404
