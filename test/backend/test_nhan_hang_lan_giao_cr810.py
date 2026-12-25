"""bao-CR-810 — lần giao của ĐMH khi kho cùng ghi (tài liệu Kho 03 mục 5.3, 5.4, 7.2, 7.3).

Lần nhận ngoài kế hoạch và *Lần nhận mới* mang nguồn 2; lưu cả đơn không mất lần giao nguồn 2; `delete_delivery_ids`; lần giao còn
phiếu kho không xóa được (kể cả bỏ dòng hàng); số gốc `base` đúng ba ca; sửa trên form cũ thì cộng phần người sửa và cảnh báo.
"""
from decimal import Decimal

import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, grant, keeper_env, make_po, make_user, received


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _item_in(item, deliveries, **over):
    from app.modules.purchase_order.schema import DeliveryIn, POItemIn

    body = {"id": item.id, "product_code": item.product_code, "product_name": item.product_name, "unit": item.unit,
            "qty_order": float(item.qty_order), "price": float(item.price), "warehouse_code": item.warehouse_code,
            "deliveries": [DeliveryIn(**d) for d in deliveries]}
    body.update(over)
    return POItemIn(**body)


def _save(env, po, rows, user_id=5):
    from app.modules.purchase_order import service as po_service

    po_service._save_items(env.db, po, rows, user_id=user_id)
    env.db.commit()


def _deliveries(env, item):
    from app.modules.purchase_order.model import PODelivery

    env.db.expire_all()
    return env.db.query(PODelivery).filter(PODelivery.po_item_id == item.id).order_by(PODelivery.delivery_no).all()


def _receive(client, po, item, **body):
    payload = {"po_item_id": item.id, "warehouse_code": "HL", "qty": "10"}
    payload.update(body)
    return client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts", json=payload)


def test_luu_ca_don_khong_mat_lan_giao_nguon_2_va_xoa_duoc_bang_delete_delivery_ids(env, client_as):
    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)
    extra_id = _receive(client_as(keeper), po, item, qty="7").json()["data"]["delivery_id"]
    #  Form mở từ trước khi kho thêm lần nhận: gửi lên chỉ lần giao 1.
    _save(env, po, [_item_in(item, [{"id": d1.id, "delivery_no": 1, "ship_qty": 100}])])
    assert {d.id for d in _deliveries(env, item)} == {d1.id, extra_id}
    #  Lần nhận nguồn 2 đã có phiếu kho: xóa bằng `delete_delivery_ids` bị chặn.
    with pytest.raises(HTTPException) as err:
        _save(env, po, [_item_in(item, [{"id": d1.id, "delivery_no": 1, "ship_qty": 100}], delete_delivery_ids=[extra_id])])
    assert err.value.status_code == 400 and "hủy phiếu trước" in err.value.detail
    env.db.rollback()


def test_delete_delivery_ids_xoa_duoc_lan_nhan_trong_va_khong_bi_khoa_sua_sau_duyet(env):
    from app.modules.purchase_order.edit_service import block_edit_approved_order
    from app.modules.purchase_order.model import PODelivery
    from app.modules.purchase_order.schema import POUpdate

    po, item, (d1,) = make_po(env)
    extra = PODelivery(po_id=po.id, po_item_id=item.id, delivery_no=2, created_source=2, received_qty=0)
    env.db.add(extra)
    env.db.commit()
    block_edit_approved_order(env.db, po, POUpdate(items=[{"id": item.id, "delete_delivery_ids": [extra.id]}]))
    _save(env, po, [_item_in(item, [{"id": d1.id, "delivery_no": 1, "ship_qty": 100}], delete_delivery_ids=[extra.id])])
    assert [d.id for d in _deliveries(env, item)] == [d1.id]
    assert "delete_delivery_ids" not in {c.key for c in item.__table__.columns}


def test_bo_dong_hang_co_lan_giao_con_phieu_kho_bi_chan(env, client_as):
    from app.modules.purchase_order.model import POItem

    po, item, (d1,) = make_po(env)
    other = POItem(po_id=po.id, product_code=env.nhan.code, product_name=env.nhan.name, unit="Cái", qty_order=5,
                   warehouse_code="HL", progress_status="ordered")
    env.db.add(other)
    env.db.commit()
    keeper = keeper_env(env)
    assert _receive(client_as(keeper), po, item, delivery_id=d1.id).status_code == 200
    with pytest.raises(HTTPException) as err:
        _save(env, po, [_item_in(other, [])])                 # bỏ dòng chai: lần giao 1 đã có phiếu nhập kho
    assert "đã có phiếu nhập kho" in err.value.detail
    env.db.rollback()


def test_base_ba_ca_va_cong_phan_nguoi_sua_khi_kho_vua_ghi(env, client_as):
    from app.modules.purchase_order.delivery_service import RECEIPT_WARNINGS_KEY

    po, item, (d1,) = make_po(env, deliveries=((100, 50, None),))
    d1.qc_result = "Đạt"
    env.db.commit()
    base = {"received_qty": 50, "received_date": "2026-12-02", "qc_result": "Đạt"}
    row = {"id": d1.id, "delivery_no": 1, "ship_qty": 100, "received_date": "2026-12-02", "qc_result": "Đạt"}
    # Ca 1: ô bằng số gốc -> giữ số đang lưu (kho vừa ghi thành 80).
    d1.received_qty = 80
    env.db.commit()
    _save(env, po, [_item_in(item, [{**row, "received_qty": 50, "base": base}])])
    assert received(env, d1) == Decimal("80")
    # Ca 3: người sửa 50 -> 60 trong lúc số đang lưu đã là 80: cộng phần sửa (+10) thành 90, cảnh báo.
    env.db.info.pop(RECEIPT_WARNINGS_KEY, None)
    _save(env, po, [_item_in(item, [{**row, "received_qty": 60, "base": base}])])
    assert received(env, d1) == Decimal("90")
    assert "đã cộng phần bạn sửa (+10) thành 90" in env.db.info.pop(RECEIPT_WARNINGS_KEY)[0]
    # Ca 2: số đang lưu vẫn bằng số gốc -> ghi số gửi lên.
    base2 = {**base, "received_qty": 90}
    _save(env, po, [_item_in(item, [{**row, "received_qty": 95, "base": base2, "qc_result": "Thiếu"}])])
    assert received(env, d1) == Decimal("95")
    assert _deliveries(env, item)[0].qc_result == "Thiếu"
    # Không gửi base (v1, trợ lý AI) ở kho đã bật sổ mà số khác số đang lưu: 409 tải lại (lượt rà độc lập); gửi đúng số thì lưu.
    with pytest.raises(HTTPException) as exc:
        _save(env, po, [_item_in(item, [{**row, "received_qty": 70}])])
    assert exc.value.status_code == 409
    env.db.rollback()
    _save(env, po, [_item_in(item, [{**row, "received_qty": 95, "qc_result": "Đạt"}])])
    assert received(env, d1) == Decimal("95") and _deliveries(env, item)[0].qc_result == "Đạt"


def test_lan_nhan_moi_tu_o_chon_theo_dmh_mang_nguon_2_va_loc_pham_vi(env, client_as):
    po, item, (d1,) = make_po(env)
    clerk = make_user(env, "kho_lap")
    grant(env, clerk, "stock_doc", "all", ("read", "create"))
    client = client_as(clerk)
    listing = client.get("/api/stock/po-lines", params={"company_id": env.company.id, "q": po.code}).json()["data"]
    assert [r["po_item_id"] for r in listing["items"]] == [item.id]
    assert "price" not in listing["items"][0]
    res = client.post(f"/api/stock/po-lines/{item.id}/deliveries", json={"warehouse_id": env.kho_2.id})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["created_source"] == 2 and data["delivery_no"] == 2 and data["warehouse_code"] == "BS"
    #  Công ty ngoài phạm vi lập phiếu: danh sách rỗng, tạo lần nhận 404.
    outsider = make_user(env, "kho_khac")
    grant(env, outsider, "stock_doc", "company", ("read", "create"))
    other = client_as(outsider)
    assert other.get("/api/stock/po-lines", params={"company_id": env.company.id}).json()["data"]["items"] == []
    assert other.post(f"/api/stock/po-lines/{item.id}/deliveries", json={"warehouse_id": env.kho.id}).status_code == 404


def test_xoa_lan_nhan_ngoai_ke_hoach_chi_khi_trong(env, client_as):
    from app.modules.purchase_order.model import PODelivery

    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)
    client = client_as(keeper)
    extra_id = _receive(client, po, item, qty="7").json()["data"]["delivery_id"]
    assert client.delete(f"/api/goods-receipt/deliveries/{extra_id}").status_code == 400      # còn số nhận
    assert client.delete(f"/api/goods-receipt/deliveries/{d1.id}").status_code == 400         # lần giao kế hoạch
    empty = PODelivery(po_id=po.id, po_item_id=item.id, delivery_no=3, created_source=2, received_qty=0,
                       warehouse_code="HL")
    env.db.add(empty)
    env.db.commit()
    assert client.delete(f"/api/goods-receipt/deliveries/{empty.id}").status_code == 200
    assert env.db.query(PODelivery).filter(PODelivery.id == empty.id).first() is None


def test_sua_ket_qua_kiem_va_kho_chua_bat_so_sua_so_nhan_theo_base(env, client_as):
    po, item, (d1,) = make_po(env, warehouse="CU", deliveries=((100, 30, None),))
    keeper = keeper_env(env, warehouse=env.kho_cu)
    client = client_as(keeper)
    res = client.patch(f"/api/goods-receipt/deliveries/{d1.id}",
                       json={"qc_result": "Lỗi", "received_qty": 40, "base": {"received_qty": 30}})
    assert res.status_code == 200, res.text
    assert received(env, d1) == Decimal("40")
    #  Kho đã bật sổ: không sửa số nhận ở đây.
    po2, item2, (d2,) = make_po(env)
    keeper_hl = make_user(env, "thukho_hl")
    grant(env, keeper_hl, "goods_receipt", "own", ("read", "write"))
    from nhan_hang_factory import assign_keeper

    assign_keeper(env, env.kho, keeper_hl.id)
    res = client_as(keeper_hl).patch(f"/api/goods-receipt/deliveries/{d2.id}", json={"received_qty": 5})
    assert res.status_code == 400
    assert "Bấm Sửa số nhận ở lần nhận đó" in res.text and "hủy lần nhận rồi ghi lại" not in res.text   # nhóm A mục 3
    assert client_as(keeper_hl).patch(f"/api/goods-receipt/deliveries/{d2.id}", json={"qc_result": "Đạt"}).status_code == 200
