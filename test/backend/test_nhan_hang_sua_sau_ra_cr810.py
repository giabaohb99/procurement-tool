"""bao-CR-810 — sửa theo lượt rà quyền, phạm vi, lộ giá của màn thủ kho (tài liệu Kho 03 mục 4, 6.3, 7).

Thủ kho kho HL không thao tác được lần giao, lần nhận kho BS hay đơn không thấy; hủy lần nhận bị chặn khi đơn hoàn thành hoặc
đang khóa; PATCH ngày nhận ở tương lai, ngày hỏng, số vượt trần cột bị chặn; dò khóa giá phủ cả ô lọc và lỗi `receipt_blocked`.
"""
from datetime import timedelta

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import today
from nhan_hang_factory import build_stock_env, keeper_env, make_po
from test_nhan_hang_khong_lo_gia_cr810 import FORBIDDEN, _keys


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _receipt(client, po, item, **body):
    payload = {"po_item_id": item.id, "warehouse_code": "HL", "qty": "10"}
    payload.update(body)
    return client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts", json=payload)


def _doc_of(env, po):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).filter(StockDoc.source_id == po.id).order_by(StockDoc.id).first()


def test_thu_kho_kho_hl_khong_thao_tac_duoc_lan_giao_kho_bs(env, client_as):
    from app.modules.purchase_order.model import PODelivery

    po, item, (d_hl, d_bs) = make_po(env, deliveries=((60, 0, None), (40, 0, "BS")))
    other, other_item, (d_other,) = make_po(env, warehouse="BS")
    #  Một lần nhận kho BS do người khác ghi (phiếu mã 2 ở kho BS).
    boss = keeper_env(env, warehouse=env.kho_2)
    assert _receipt(client_as(boss), po, item, delivery_id=d_bs.id, warehouse_code="BS").status_code == 200
    bs_doc = _doc_of(env, po)
    bs_extra = PODelivery(po_id=po.id, po_item_id=item.id, delivery_no=3, warehouse_code="BS", ship_qty=0, received_qty=0,
                          created_source=2, created_by=1)
    env.db.add(bs_extra)
    env.db.commit()
    from nhan_hang_factory import assign_keeper, grant, make_user

    user = make_user(env, "thukho_hl")
    grant(env, user, "goods_receipt", "own", ("read", "write"))
    assign_keeper(env, env.kho, user.id)
    client = client_as(user)
    assert client.patch(f"/api/goods-receipt/deliveries/{d_bs.id}", json={"qc_result": "Đạt"}).status_code == 404
    assert client.delete(f"/api/goods-receipt/deliveries/{bs_extra.id}").status_code == 404
    assert client.post(f"/api/goods-receipt/receipts/{bs_doc.id}/cancel", json={"reason": "thử"}).status_code == 400
    res = _receipt(client, po, item, delivery_id=d_bs.id, warehouse_code="HL")
    assert res.status_code == 400 and "không thuộc kho" in res.json()["error"]["message"]
    assert _receipt(client, po, item, delivery_id=d_hl.id, warehouse_code="BS").status_code == 400
    assert _receipt(client, other, other_item, delivery_id=d_other.id).status_code == 404
    assert client.post(f"/api/goods-receipt/purchase-orders/{other.id}/stock-sync").status_code == 404
    assert client.patch(f"/api/goods-receipt/deliveries/{d_other.id}", json={"qc_result": "Đạt"}).status_code == 404


@pytest.mark.parametrize("state", ["completed", "locked"])
def test_huy_lan_nhan_bi_chan_khi_don_hoan_thanh_hoac_dang_khoa(env, client_as, monkeypatch, state):
    from app.modules.goods_receipt import receiving_service
    from app.modules.purchase_order.model import PurchaseOrder

    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    assert _receipt(client, po, item, delivery_id=d1.id).status_code == 200
    doc = _doc_of(env, po)
    if state == "completed":
        env.db.query(PurchaseOrder).filter(PurchaseOrder.id == po.id).one().status = "completed"
        env.db.commit()
    else:
        monkeypatch.setattr(receiving_service, "_is_locked", lambda db, p: True)
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    assert detail["items"][0]["deliveries"][0]["receipts"][0]["can_cancel"] is False
    res = client.post(f"/api/goods-receipt/receipts/{doc.id}/cancel", json={"reason": "nhầm"})
    assert res.status_code == 400, res.text


def test_patch_ngay_nhan_tuong_lai_ngay_hong_so_vuot_tran_bi_chan(env, client_as):
    po, item, (d1,) = make_po(env, warehouse="CU")
    client = client_as(keeper_env(env, warehouse=env.kho_cu))
    url = f"/api/goods-receipt/deliveries/{d1.id}"
    future = (today() + timedelta(days=3)).isoformat()
    res = client.patch(url, json={"received_qty": 5, "received_date": future})
    assert res.status_code == 400 and "tương lai" in res.json()["error"]["message"]
    assert client.patch(url, json={"received_date": "abc"}).status_code == 422
    assert client.patch(url, json={"received_date": "2099-12-31"}).status_code == 400
    assert client.patch(url, json={"received_qty": 5, "received_date": today().isoformat()}).status_code == 200
    #  Ghi lần nhận làm tổng số nhận vượt trần DECIMAL(18,3): 400 câu rõ, không lỗi hệ thống.
    big = "999999999999999"
    res = _receipt(client, po, item, delivery_id=d1.id, warehouse_code="CU", qty=big)
    assert res.status_code == 400 and "quá lớn" in res.json()["error"]["message"]


def test_do_khoa_gia_phu_o_loc_va_loi_receipt_blocked(env, client_as):
    from app.modules.stock.model import StockPeriod

    po, item, (d1,) = make_po(env, price=12345)
    env.db.add(StockPeriod(warehouse_id=env.kho.id, period=f"{today():%Y%m}", status=2))     # tháng đã chốt: xác nhận bị chặn
    env.db.commit()
    client = client_as(keeper_env(env))
    blocked = _receipt(client, po, item, delivery_id=d1.id)
    assert blocked.status_code == 400 and blocked.json()["error"]["code"] == "receipt_blocked"
    assert blocked.json()["error"]["details"]["doc_id"]
    options = client.get("/api/goods-receipt/filter-options")
    assert options.status_code == 200
    for res in (blocked, options):
        leaked = _keys(res.json()) & FORBIDDEN
        assert not leaked, (res.request.url, leaked)
        assert "12345" not in res.text


#  ── Lượt rà quyền thứ ba ──────────────────────────────────────────────────────────────────────────────

def test_nguoi_ghi_theo_pham_vi_khong_ghi_duoc_vao_kho_cong_ty_khac(env, client_as):
    from nhan_hang_factory import grant, make_user

    env.kho_2.company_id = env.company_b.id          # kho BS thuộc công ty ABA, đơn của công ty IDA
    env.db.commit()
    po, item, (d1,) = make_po(env)
    user = make_user(env, "ghi_pham_vi")
    grant(env, user, "goods_receipt", "all", ("read", "write"))
    client = client_as(user)
    res = _receipt(client, po, item, delivery_id=d1.id, warehouse_code="BS")
    assert res.status_code == 400 and "BS" in res.json()["error"]["message"], res.text
    assert _receipt(client, po, item, delivery_id=d1.id, warehouse_code="HL").status_code == 200


def test_patch_kiem_tran_so_nhan_sau_khi_ghep_so_goc(env, client_as):
    from app.modules.purchase_order.model import PODelivery

    po, item, (d1,) = make_po(env, warehouse="CU")
    client = client_as(keeper_env(env, warehouse=env.kho_cu))
    url = f"/api/goods-receipt/deliveries/{d1.id}"
    #  Số đang lưu sát trần; người sửa từ số gốc 0 lên 100: ghép thành số đang lưu + 100, vượt trần.
    env.db.query(PODelivery).filter(PODelivery.id == d1.id).one().received_qty = 999999999999990
    env.db.commit()
    res = client.patch(url, json={"received_qty": 100, "base": {"received_qty": 0}})
    assert res.status_code == 400 and "quá lớn" in res.json()["error"]["message"], res.text
    #  Số đang lưu 5, người sửa từ số gốc 10 về 0: ghép thành -5, chặn.
    env.db.query(PODelivery).filter(PODelivery.id == d1.id).one().received_qty = 5
    env.db.commit()
    res = client.patch(url, json={"received_qty": 0, "base": {"received_qty": 10}})
    assert res.status_code == 400 and "âm" in res.json()["error"]["message"], res.text


@pytest.mark.parametrize(("status", "expected"), [(1, 200), (3, 200), (2, 400)])
def test_sua_so_nhan_chi_chan_khi_co_phieu_da_xac_nhan_con_hieu_luc(env, client_as, status, expected):
    from kho_factory import make_doc

    from app.core.stock_codes import StockSourceType
    from app.modules.stock.model import StockDocLine

    po, item, (d1,) = make_po(env, warehouse="CU")
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "3"}])
    doc.source_type, doc.source_id, doc.status = int(StockSourceType.PURCHASE_ORDER), po.id, status
    env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one().source_line_id = d1.id
    env.db.commit()
    client = client_as(keeper_env(env, warehouse=env.kho_cu))
    res = client.patch(f"/api/goods-receipt/deliveries/{d1.id}", json={"received_qty": 4})
    assert res.status_code == expected, res.text


def test_o_loc_thu_kho_hl_khong_thay_kho_bs(env, client_as):
    make_po(env, deliveries=((60, 0, None), (40, 0, "BS")))
    make_po(env, warehouse="BS", company_id=env.company_b.id)
    client = client_as(keeper_env(env))
    data = client.get("/api/goods-receipt/filter-options").json()["data"]
    assert {w["code"] for w in data["warehouses"]} == {"HL"}
    assert {w["code"] for w in data["my_warehouses"]} == {"HL"}
    assert env.company_b.id not in {c["id"] for c in data["companies"]}
