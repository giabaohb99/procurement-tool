"""bao-CR-810 — Lô cụm B: một lần nhận ĐMH nhiều lô (thiết kế `08-lo-han-dung-so-seri.md` mục 5, biên bản rà C2).

Một lần nhận = một phiếu, mỗi lô một dòng cùng lần giao, phần chưa gán lô là một dòng không lô. Tổng hợp lần giao gom theo phiếu.
Sửa số nhận phiếu nhiều lô thì sửa từng lô; phiếu một lô giữ cách cũ và chép lô sang lần ghi mới.
"""
from datetime import timedelta
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import today
from nhan_hang_factory import build_stock_env, keeper_env, make_po, received


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _post(client, po, item, delivery, qty, lots=None, **body):
    payload = {"po_item_id": item.id, "delivery_id": delivery.id, "warehouse_code": "HL", "qty": qty, **body}
    if lots is not None:
        payload["lots"] = lots
    return client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts", json=payload)


def _lines(env, doc_id):
    from app.modules.stock.model import StockDocLine, StockLot

    env.db.expire_all()
    lots = {lot.id: lot for lot in env.db.query(StockLot).all()}
    rows = (env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id)
            .order_by(StockDocLine.line_no, StockDocLine.id).all())
    return [(lots[ln.lot_id].lot_no if ln.lot_id else None, D(ln.qty), ln.source_line_id, int(ln.lot_source or 0), ln)
            for ln in rows]


def test_mot_lan_nhan_nhieu_lo_mot_phieu_moi_lo_mot_dong_phan_con_lai_khong_lo(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    han = (today() + timedelta(days=300)).isoformat()
    res = _post(client, po, item, d1, "100", [{"lot_no": " A2612-07 ", "exp_date": han, "qty": "60"},
                                              {"lot_no": "A2612-08", "qty": "30"}])
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["posted"] is True
    shape = [(no, qty, src, source) for no, qty, src, source, _ in _lines(env, data["doc_id"])]
    assert shape == [("A2612-07", D(60), d1.id, 1), ("A2612-08", D(30), d1.id, 1), (None, D(10), d1.id, 0)]
    assert received(env, d1) == D(100)

    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    delivery = detail["items"][0]["deliveries"][0]
    assert delivery["receipt_count"] == 1 and len(delivery["receipts"]) == 1       # gom theo phiếu
    row = delivery["receipts"][0]
    assert row["qty"] == 100.0
    assert [(x["lot_no"], x["qty"]) for x in row["lots"]] == [("A2612-07", 60.0), ("A2612-08", 30.0), ("", 10.0)]
    assert row["lots"][0]["exp_date"] == han


def test_han_dung_tinh_tu_ngay_san_xuat_va_lo_trong_la_phan_khong_lo(env, client_as):  # noqa: F811
    from app.modules.stock.model import StockLot

    env.chai.shelf_life_days = 730
    env.db.commit()
    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    nsx = (today() - timedelta(days=16)).isoformat()
    res = _post(client, po, item, d1, "50", [{"lot_no": "B1", "mfg_date": nsx, "qty": "20"}, {"lot_no": "", "qty": "5"}])
    assert res.status_code == 200, res.text
    lot = env.db.query(StockLot).filter(StockLot.lot_no == "B1").one()
    assert lot.exp_date == today() - timedelta(days=16) + timedelta(days=730)
    assert lot.supplier_id == env.supplier.id                                       # nơi làm ra là NCC của ĐMH
    shape = [(no, qty) for no, qty, *_ in _lines(env, res.json()["data"]["doc_id"])]
    assert shape == [("B1", D(20)), (None, D(30))]
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    assert detail["items"][0]["shelf_life_days"] == 730
    #  Ô thêm vào không được làm mất ô cũ (Agent 2 bắt 21/12: chú thích nuốt mất `qty_order`, `qty_received`).
    assert detail["items"][0]["qty_order"] == 100.0 and detail["items"][0]["qty_received"] == 50.0


def test_tong_so_cac_lo_vuot_so_nhan_bi_chan_truoc_khi_ghi(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    res = _post(client, po, item, d1, "50", [{"lot_no": "C1", "qty": "40"}, {"lot_no": "C2", "qty": "20"}])
    assert res.status_code == 400 and "vượt" in res.text
    assert received(env, d1) == D(0)
    assert _post(client, po, item, d1, "50", [{"lot_no": "C1", "qty": "0"}]).status_code == 422
    assert _post(client, po, item, d1, "50", [{"lot_no": "x" * 51, "qty": "1"}]).status_code == 422
    assert _post(client, po, item, d1, "50", [{"lot_no": "C", "qty": "1"}] * 51).status_code == 422


def test_don_vi_dmh_khac_don_vi_ton_moi_lo_mang_so_theo_don_vi_dmh(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env, unit="Cuộn", qty=10)
    client = client_as(keeper_env(env))
    res = _post(client, po, item, d1, "5", [{"lot_no": "R1", "qty": "3"}, {"lot_no": "R2", "qty": "2"}], entry_factor="10")
    assert res.status_code == 200, res.text
    rows = _lines(env, res.json()["data"]["doc_id"])
    assert [(no, qty, D(ln.entry_qty)) for no, qty, _, _, ln in rows] == [("R1", D(30), D(3)), ("R2", D(20), D(2))]
    assert received(env, d1) == D(5)


def test_kho_chua_bat_so_bo_lo_kem_canh_bao(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env, warehouse="CU")
    client = client_as(keeper_env(env, warehouse=env.kho_cu))
    res = _post(client, po, item, d1, "10", [{"lot_no": "K1", "qty": "10"}], warehouse_code="CU")
    assert res.status_code == 200, res.text
    assert any("chưa bật sổ" in w and "lô" in w for w in res.json()["data"]["warnings"])
    assert received(env, d1) == D(10)


def test_sua_so_nhan_phieu_mot_lo_giu_lo_sang_lan_ghi_moi(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    first = _post(client, po, item, d1, "60", [{"lot_no": "S1", "qty": "60"}]).json()["data"]
    res = client.post(f"/api/goods-receipt/receipts/{first['doc_id']}/correct", json={"qty": "45", "reason": "đếm lại"})
    assert res.status_code == 200, res.text
    assert [(no, qty) for no, qty, *_ in _lines(env, res.json()["data"]["doc_id"])] == [("S1", D(45))]
    assert received(env, d1) == D(45)


def test_sua_so_nhan_phieu_nhieu_lo_phai_sua_tung_lo(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    first = _post(client, po, item, d1, "100", [{"lot_no": "M1", "qty": "60"}, {"lot_no": "M2", "qty": "30"}]).json()["data"]
    url = f"/api/goods-receipt/receipts/{first['doc_id']}/correct"
    res = client.post(url, json={"qty": "80", "reason": "đếm lại"})
    assert res.status_code == 400 and "sửa số từng lô" in res.text
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    lots = detail["items"][0]["deliveries"][0]["receipts"][0]["lots"]
    ids = {x["lot_no"]: x["line_id"] for x in lots}
    #  Lô M1 còn 50, bỏ hẳn lô M2; dòng không lô (10) không gửi thì giữ nguyên.
    res = client.post(url, json={"reason": "đếm lại", "lots": [{"line_id": ids["M1"], "qty": "50"},
                                                                {"line_id": ids["M2"], "qty": "0"}]})
    assert res.status_code == 200, res.text
    assert [(no, qty) for no, qty, *_ in _lines(env, res.json()["data"]["doc_id"])] == [("M1", D(50)), (None, D(10))]
    assert received(env, d1) == D(60)
    other = _post(client, po, item, d1, "5").json()["data"]
    res = client.post(url.replace(str(first["doc_id"]), str(res.json()["data"]["doc_id"])),
                      json={"reason": "x", "lots": [{"line_id": _lines(env, other["doc_id"])[0][4].id, "qty": "1"}]})
    assert res.status_code == 400                                                   # dòng của phiếu khác
