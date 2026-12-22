"""bao-CR-810 — Rà độc lập máy chủ seri cụm 8 (biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 16).

Các chuỗi thật: nhập, xuất một phần, hủy ngược và hủy lộn thứ tự; seri nhiều lô tách dòng giữ tổng số, tổng tiền; seri trùng ở mã khác;
sửa số nhận xen giữa phiếu xuất. Bài `xfail(strict)` là lỗi chưa sửa: sửa xong gỡ dấu.
"""
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import assert_balance_matches_ledger, cancel, ledger_rows, make_doc, post
from test_kho_seri_cum_8_cr810 import IN_STOCK, NOT_IN, OUT, _book, _in, _lines, _lot, _out, _serial_warnings, _update, env  # noqa: F401


def _state(env, *serials):  # noqa: F811
    return [(int(r.status), r.warehouse_id) for r in (_book(env, s) for s in serials)]


# ── Chuỗi hủy ────────────────────────────────────────────────────────────────────────────────────────

def test_nhap_xuat_mot_phan_huy_xuat_huy_nhap(env):  # noqa: F811
    lot = _lot(env, "L1")
    receipt = _in(env, 3, ["S1", "S2", "S3"], lot=lot)
    issue = _out(env, 2, ["S1", "S2"])
    assert post(env, issue).posted
    assert _state(env, "S1", "S2", "S3") == [(OUT, None), (OUT, None), (IN_STOCK, env.kho.id)]
    result = cancel(env, issue)
    assert result.posted and _serial_warnings(result) == []
    assert _state(env, "S1", "S2", "S3") == [(IN_STOCK, env.kho.id)] * 3
    assert _book(env, "S1").lot_id == lot.id
    result = cancel(env, receipt)
    assert result.posted and _serial_warnings(result) == []
    assert _state(env, "S1", "S2", "S3") == [(NOT_IN, None)] * 3
    assert_balance_matches_ledger(env)


@pytest.mark.parametrize("order", [("issue", "move", "receipt"), ("receipt", "move", "issue"), ("move", "receipt", "issue"),
                                   ("receipt", "issue", "move"), ("move", "issue", "receipt"), ("issue", "receipt", "move")])
def test_huy_ba_phieu_theo_moi_thu_tu_deu_ve_chua_nhap(env, order):  # noqa: F811
    """Nhập, chuyển một bước, xuất; hủy theo cả sáu thứ tự: hết phiếu còn hiệu lực thì seri về *Chưa nhập*."""
    _in(env, 5, [])
    _in(env, 5, [], warehouse_id=env.kho_2.id)
    docs = {"receipt": _in(env, 1, ["S1"])}
    docs["move"] = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id, "serial_nos": ["S1"]}],
                            to_warehouse_id=env.kho_2.id)
    assert post(env, docs["move"]).posted
    docs["issue"] = _out_at(env, env.kho_2, ["S1"])
    assert post(env, docs["issue"]).posted
    for name in order:
        assert cancel(env, docs[name]).posted, name
    assert _state(env, "S1") == [(NOT_IN, None)]
    assert_balance_matches_ledger(env)


def _out_at(env, warehouse, serials):  # noqa: F811
    return make_doc(env, 2, "XUAT_KHAC", [{"qty": str(len(serials)), "serial_nos": serials}], warehouse_id=warehouse.id)


def test_hang_xuat_tra_lai_roi_huy_phieu_xuat_giu_cho_moi(env):  # noqa: F811
    _in(env, 1, ["S1"])
    issue = _out(env, 1, ["S1"])
    assert post(env, issue).posted
    back = _in(env, 1, ["S1"], warehouse_id=env.kho_2.id)
    result = cancel(env, issue)
    assert result.posted and len(_serial_warnings(result)) == 1
    assert _state(env, "S1") == [(IN_STOCK, env.kho_2.id)]
    assert cancel(env, back).posted
    assert _state(env, "S1") == [(IN_STOCK, env.kho.id)]        # phiếu nhập đầu còn hiệu lực


# ── Trùng số ở mã khác ───────────────────────────────────────────────────────────────────────────────

def test_cung_so_o_hai_ma_hang_khong_dinh_nhau(env):  # noqa: F811
    from app.modules.stock.model import StockSerial

    _in(env, 1, ["S1"])
    other = make_doc(env, 1, "NHAP_KHAC", [{"product_id": env.nhan.id, "qty": "1", "unit_cost": "1", "serial_nos": ["S1"]},
                                           {"qty": "1", "unit_cost": "1", "serial_nos": ["S2"]}])
    result = post(env, other, ack=False)
    assert result.posted and _serial_warnings(result) == []
    assert post(env, _out(env, 1, ["S1"])).posted
    env.db.expire_all()
    rows = {r.product_id: int(r.status) for r in env.db.query(StockSerial).filter(StockSerial.serial_no == "S1")}
    assert rows == {env.chai.id: OUT, env.nhan.id: IN_STOCK}
    assert cancel(env, other).posted
    env.db.expire_all()
    rows = {r.product_id: int(r.status) for r in env.db.query(StockSerial).filter(StockSerial.serial_no == "S1")}
    assert rows == {env.chai.id: OUT, env.nhan.id: NOT_IN}


# ── Tách dòng theo lô: tổng số, tiền, đơn vị ─────────────────────────────────────────────────────────

def _in_cost(env, qty, cost, serials, lot=None):  # noqa: F811
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": str(qty), "unit_cost": str(cost), "lot_id": lot.id if lot else None,
                                          "serial_nos": serials}])
    assert post(env, doc).posted
    return doc


def test_tach_nhieu_lo_giu_tong_so_tien_von_va_hoan_du_khi_huy(env):  # noqa: F811
    from app.modules.stock.model import StockBalance, StockDocLine

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in_cost(env, 5, 1000, ["A1"], a)
    _in_cost(env, 5, 2000, ["B1", "B2"], b)
    _in_cost(env, 5, 500, ["K1"])
    doc = make_doc(env, 2, "XUAT_BAN_NOI_BO" if "XUAT_BAN_NOI_BO" in env.reasons else "XUAT_KHAC",
                   [{"qty": "6", "sale_amount": "1000001", "serial_nos": ["A1", "B1", "K1", "B2"]}])
    lines = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
    assert sum(D(ln.qty) for ln in lines) == 6 and [ln.line_no for ln in lines] == [1, 2, 3]
    if lines[0].sale_amount is not None:
        assert sum(D(ln.sale_amount) for ln in lines) == D("1000001")
    before = {r.lot_id: (D(r.qty), D(r.value)) for r in env.db.query(StockBalance).all()}
    assert post(env, doc).posted
    rows = ledger_rows(env, doc)
    assert sum(q for q, _ in rows) == -6
    assert sum(m for _, m in rows) == -(3 * 1000 + 2 * 2000 + 1 * 500)      # hai số không ghi seri lấy theo hạn: lô A
    assert cancel(env, doc).posted
    assert {r.lot_id: (D(r.qty), D(r.value)) for r in env.db.query(StockBalance).all()} == before
    assert_balance_matches_ledger(env)


def test_tach_nhieu_lo_o_phieu_chuyen_lo_nhan_theo_lo_di(env):  # noqa: F811
    from app.modules.stock.model import StockDocLine

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1", "B2"], lot=b)
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "3", "to_brand_id": env.ida.id, "serial_nos": ["A1", "B1", "B2"]}],
                   to_warehouse_id=env.kho_2.id)
    lines = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all()
    assert {(ln.lot_id, ln.to_lot_id, D(ln.qty)) for ln in lines} == {(a.id, a.id, D(1)), (b.id, b.id, D(2))}
    result = post(env, doc, ack=False)
    assert result.posted, [i.message for i in result.warnings]
    assert [(_book(env, s).warehouse_id, _book(env, s).lot_id) for s in ("A1", "B1")] == [(env.kho_2.id, a.id), (env.kho_2.id, b.id)]
    assert cancel(env, doc).posted
    assert _state(env, "A1", "B1", "B2") == [(IN_STOCK, env.kho.id)] * 3


def test_luu_lai_phieu_da_tach_khong_tach_them(env):  # noqa: F811
    from app.modules.stock.model import StockDocLine

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1", "B2"], lot=b)
    doc = _out(env, 4, ["A1", "B1", "B2"])
    first = _lines(env, doc)
    assert len(first) == 2
    rows = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
    payload = [{"id": ln.id, "product_id": ln.product_id, "brand_id": ln.brand_id, "qty": str(ln.qty), "lot_id": ln.lot_id,
                "lot_source": int(ln.lot_source), "serial_nos": serials} for ln, (_, _, serials) in zip(rows, first)]
    _update(env, doc, payload)
    assert _lines(env, doc) == first


# ── Seri không được biến phiếu đủ tồn thành bị chặn ──────────────────────────────────────────────────

def test_mot_seri_o_lo_it_hang_khong_lam_phieu_du_ton_bi_chan(env):  # noqa: F811
    """Tồn đủ (lô A 3, lô B 20), xuất 10 có ghi một seri lô A. Không gõ seri thì máy chia theo hạn và qua; gõ seri thì cả 10 dồn vào lô A."""
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 3, ["A1"], lot=a)
    _in(env, 20, [], lot=b)
    result = post(env, _out(env, 10, []))
    assert result.posted
    assert cancel(env, env.db.merge(result.doc)).posted
    result = post(env, _out(env, 10, ["A1"]))
    assert result.posted, [i.message for i in result.errors]


def test_xoa_seri_khoi_dong_thi_may_chon_lai_lo_theo_han(env):  # noqa: F811
    from app.modules.stock.model import StockDocLine

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1"], lot=b)
    fefo = _lines(env, _out(env, 1, []))[0][0]
    other, serial = (b, "B1") if fefo == a.id else (a, "A1")
    doc = _out(env, 1, [serial])
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert line.lot_id == other.id
    _update(env, doc, [{"id": line.id, "product_id": env.chai.id, "qty": "1", "serial_nos": []}])
    assert _lines(env, doc) == [(fefo, D(1), [])]


# ── Sửa số nhận xen giữa ─────────────────────────────────────────────────────────────────────────────

def _received_env(db, client_as):  # noqa: F811
    from nhan_hang_factory import build_stock_env, keeper_env, make_po

    world = build_stock_env(db)
    po, item, (delivery,) = make_po(world)
    client = client_as(keeper_env(world))
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "delivery_id": delivery.id, "warehouse_code": "HL", "qty": "5",
                            "serial_nos": ["S1", "S2"]})
    assert res.status_code == 200, res.text
    return world, client, res.json()["data"]["doc_id"]


def _brand(world):
    from app.modules.stock.model import StockBalance

    return world.db.query(StockBalance).filter(StockBalance.product_id == world.chai.id, StockBalance.qty > 0).first().brand_id


def _more(world):
    """Còn hàng khác cùng dòng tồn, để hủy lần nhận (bước đầu của sửa số nhận) không bị luật 7 chặn."""
    doc = make_doc(world, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "1", "brand_id": _brand(world)}])
    assert post(world, doc).posted


def test_sua_so_nhan_sau_khi_xuat_seri_da_xuat_van_o_ngoai(db, client_as):  # noqa: F811
    world, client, doc_id = _received_env(db, client_as)
    _more(world)
    issue = make_doc(world, 2, "XUAT_KHAC", [{"qty": "1", "brand_id": _brand(world), "serial_nos": ["S1"]}])
    assert post(world, issue).posted
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct", json={"qty": "4", "reason": "đếm lại"})
    assert res.status_code == 200, res.text
    assert int(_book(world, "S1").status) == OUT and int(_book(world, "S2").status) == IN_STOCK


def test_nhap_xuat_sua_so_nhan_huy_xuat_seri_phai_ve_trong_kho(db, client_as):  # noqa: F811
    """Sửa số nhận chỉ là đếm lại: hàng S1 vẫn đã nhận. Hủy phiếu xuất thì S1 về kho, sổ seri phải ghi *Trong kho*."""
    world, client, doc_id = _received_env(db, client_as)
    _more(world)
    issue = make_doc(world, 2, "XUAT_KHAC", [{"qty": "1", "brand_id": _brand(world), "serial_nos": ["S1"]}])
    assert post(world, issue).posted
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct", json={"qty": "4", "reason": "đếm lại"})
    assert res.status_code == 200, res.text
    assert cancel(world, issue).posted
    assert int(_book(world, "S1").status) == IN_STOCK


# ── Nhận ĐMH gặp cảnh báo, dòng xuất trùng số, số lượng lớn ──────────────────────────────────────────

def test_nhan_dmh_seri_dang_trong_kho_khong_chan(db, client_as):  # noqa: F811
    from nhan_hang_factory import build_stock_env, keeper_env, make_po

    world = build_stock_env(db)
    _in(world, 1, ["S1"], warehouse_id=world.kho_2.id)
    po, item, (delivery,) = make_po(world)
    client = client_as(keeper_env(world))
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "delivery_id": delivery.id, "warehouse_code": "HL", "qty": "5",
                            "serial_nos": ["S1"]})
    assert res.status_code == 200, res.text
    assert _state(world, "S1") == [(IN_STOCK, world.kho.id)]
    assert any("S1" in w for w in res.json()["data"]["warnings"])


def test_xuat_trung_so_o_hai_dong_roi_huy(env):  # noqa: F811
    _in(env, 5, ["S1"])
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1", "serial_nos": ["S1"]}, {"qty": "2", "serial_nos": ["s1"]}])
    result = post(env, doc, ack=False)
    assert not result.posted and _serial_warnings(result) == [(41, "S1 có ở dòng 1 và dòng 2")]
    assert post(env, doc).posted and _state(env, "S1") == [(OUT, None)]
    assert cancel(env, doc).posted and _state(env, "S1") == [(IN_STOCK, env.kho.id)]


def test_20000_seri_mot_phieu_xac_nhan_va_huy(env):  # noqa: F811
    import time

    lines = [{"qty": "5000", "unit_cost": "1", "serial_nos": [f"N{k}-{i:05d}" for i in range(5000)]} for k in range(4)]
    doc = make_doc(env, 1, "NHAP_KHAC", lines)
    t = time.monotonic()
    assert post(env, doc).posted
    t1 = time.monotonic()
    out = make_doc(env, 2, "XUAT_KHAC", [{k: v for k, v in ln.items() if k != "unit_cost"} for ln in lines])
    t2 = time.monotonic()
    assert post(env, out).posted
    t3 = time.monotonic()
    assert cancel(env, out).posted
    print(f"THOIGIAN nhap={t1 - t:.1f} luu_xuat={t2 - t1:.1f} xuat={t3 - t2:.1f} huy={time.monotonic() - t3:.1f}")
    assert _state(env, "N0-00000", "N3-04999") == [(IN_STOCK, env.kho.id)] * 2


# ── Thực xuất ít hơn số seri; cảnh báo khi hủy lần nhận ──────────────────────────────────────────────

def test_thuc_xuat_it_hon_so_seri_phai_nhac(env):  # noqa: F811
    """A1 giao 22/12: dòng 4 seri, hộp xác nhận sửa *Thực xuất* còn 3. Không chặn, nhưng phải nhắc trước khi ghi."""
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDocLine

    _in(env, 4, ["S1", "S2", "S3", "S4"])
    doc = _out(env, 4, ["S1", "S2", "S3", "S4"])
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    result = posting_service.post_stock_doc(env.db, doc.id, 102, acknowledged=False, actual_qty={line.id: (D(3), None)})
    if result.posted:
        env.db.commit()
    assert not result.posted and any("seri" in i.message for i in result.warnings)


def test_huy_lan_nhan_co_seri_da_di_tiep_phai_bao(db, client_as):  # noqa: F811
    world, client, doc_id = _received_env(db, client_as)
    _more(world)
    issue = make_doc(world, 2, "XUAT_KHAC", [{"qty": "1", "brand_id": _brand(world), "serial_nos": ["S1"]}])
    assert post(world, issue).posted
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/cancel", json={"reason": "nhầm"})
    assert res.status_code == 200, res.text
    assert any("S1" in w for w in res.json()["data"].get("warnings", []))


def test_phan_du_khong_co_seri_chia_theo_han_va_luu_lai_khong_chia_khac(env):  # noqa: F811
    """V1: dòng ghi seri lô B trước lô A; phần dư theo hạn lấy lô A trước. Lưu lại nguyên phiếu, xác nhận: không chia lại."""
    from app.modules.stock import lot_service
    from app.modules.stock.model import StockDocLine

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1"], lot=b)
    doc = _out(env, 9, ["B1", "A1"])
    first = _lines(env, doc)
    assert first == [(b.id, D(4), ["B1"]), (a.id, D(5), ["A1"])]
    rows = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
    _update(env, doc, [{"id": ln.id, "product_id": ln.product_id, "brand_id": ln.brand_id, "qty": str(ln.qty), "lot_id": ln.lot_id,
                        "lot_source": int(ln.lot_source), "serial_nos": s} for ln, (_, _, s) in zip(rows, first)])
    assert _lines(env, doc) == first
    assert lot_service.refresh_auto_lots(env.db, doc.id) is False
    result = post(env, doc, ack=False)
    assert result.posted, [i.message for i in result.warnings]


def test_lo_cua_seri_het_hang_truoc_luc_xac_nhan_thi_chia_lai(env):  # noqa: F811
    """Phiếu khác lấy mất hàng lô A giữa lúc lưu và lúc xác nhận: máy chia lại, seri vẫn nằm ở dòng lô A."""
    from app.modules.stock import lot_service

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, [], lot=b)
    doc = _out(env, 4, ["A1"])
    assert _lines(env, doc) == [(a.id, D(4), ["A1"])]
    assert post(env, _out(env, 3, [], lot_id=a.id)).posted
    assert lot_service.refresh_auto_lots(env.db, doc.id) is True
    env.db.commit()
    assert _lines(env, doc) == [(a.id, D(2), ["A1"]), (b.id, D(2), [])]
    assert post(env, doc).posted


def test_them_seri_giu_don_vi_giao_dich_khi_khong_phai_tach(env):  # noqa: F811
    """Một lô đủ hàng: phần có seri và phần dư cùng lô nên vẫn một dòng, không đổi sang đơn vị tồn."""
    from app.modules.stock.model import StockDocLine

    lot = _lot(env, "LA")
    _in(env, 50, ["A1"], lot=lot)
    unit_id = env.db.query(StockDocLine.unit_id).first()[0]
    doc = _out(env, 20, ["A1"], entry_unit_id=unit_id, entry_qty="2", entry_factor="10")
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert (line.lot_id, D(line.qty), D(line.entry_qty), line.entry_unit_id) == (lot.id, D(20), D(2), unit_id)


def test_xoa_seri_nguoi_chon_lo_thi_giu_lo(env):  # noqa: F811
    from app.modules.stock.model import StockDocLine

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, [], lot=a)
    _in(env, 5, ["B1"], lot=b)
    doc = _out(env, 1, ["B1"], lot_id=b.id)
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    _update(env, doc, [{"id": line.id, "product_id": env.chai.id, "qty": "1", "lot_id": b.id, "serial_nos": []}])
    assert _lines(env, doc) == [(b.id, D(1), [])]


def test_sua_so_nhan_hai_lan_roi_huy_nguoc_het(db, client_as):  # noqa: F811
    """V2: sửa hai lần liền, hủy phiếu xuất, hủy lần nhận: S1 về *Trong kho* rồi *Chưa nhập*; phiếu mới có đủ hai seri."""
    from app.modules.stock import serial_service
    from app.modules.stock.model import StockDocLine

    world, client, doc_id = _received_env(db, client_as)
    _more(world)
    issue = make_doc(world, 2, "XUAT_KHAC", [{"qty": "1", "brand_id": _brand(world), "serial_nos": ["S1"]}])
    assert post(world, issue).posted
    for qty in ("4", "3"):
        res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct", json={"qty": qty, "reason": "đếm lại"})
        assert res.status_code == 200, res.text
        doc_id = res.json()["data"]["doc_id"]
    line_id = db.query(StockDocLine.id).filter(StockDocLine.doc_id == doc_id).scalar()
    assert sorted(serial_service.serials_by_line(db, [line_id])[line_id]) == ["S1", "S2"]
    assert int(_book(world, "S1").status) == OUT
    assert cancel(world, issue).posted
    row = _book(world, "S1")
    assert (int(row.status), row.last_doc_id, row.warehouse_id) == (IN_STOCK, doc_id, _book(world, "S2").warehouse_id)
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/cancel", json={"reason": "nhầm"})
    assert res.status_code == 200 and res.json()["data"]["warnings"] == []
    assert [int(_book(world, s).status) for s in ("S1", "S2")] == [NOT_IN, NOT_IN]


@pytest.mark.parametrize("serials,actual,warned", [(["S1", "S2", "S3", "S4"], 3, True), (["S1", "S2"], 3, False),
                                                   (["S1", "S2", "S3"], 3, False), (["S1", "S2", "S3", "S4"], 4, False)])
def test_thuc_xuat_chi_nhac_khi_nho_hon_so_seri(env, serials, actual, warned):  # noqa: F811
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDocLine

    _in(env, 4, ["S1", "S2", "S3", "S4"])
    doc = _out(env, 4, serials)
    line_id = env.db.query(StockDocLine.id).filter(StockDocLine.doc_id == doc.id).scalar()
    env.db.commit()

    def go(ack):
        return posting_service.post_stock_doc(env.db, doc.id, 102, acknowledged=ack, actual_qty={line_id: (D(actual), None)})

    result = go(False)
    assert _serial_warnings(result) == ([(42, f"Dòng 1 thực xuất {actual} nhưng ghi {len(serials)} seri")] if warned else [])
    assert result.posted is not warned
    if warned:
        assert go(True).posted           # đọc rồi thì xác nhận được


# ── Seri lạ (chưa có trong sổ): A1 chốt 22/12, chia theo hạn, chỉ nhắc luật 42 ───────────────────────

def test_seri_la_toan_bo_chia_theo_han_khong_bi_luat_7_chan(env):  # noqa: F811
    from app.modules.stock import lot_service

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 3, [], lot=a)
    _in(env, 20, [], lot=b)
    doc = _out(env, 10, ["X1", "X2"])
    first = _lines(env, doc)
    assert first == [(a.id, D(3), ["X1", "X2"]), (b.id, D(7), [])]
    assert lot_service.refresh_auto_lots(env.db, doc.id) is False
    result = post(env, doc, ack=False)
    assert not result.posted and result.errors == [] and _serial_warnings(result) == [(42, "X1, X2 chưa có trong sổ seri")]
    assert post(env, doc).posted and _lines(env, doc) == first
    assert _state(env, "X1", "X2") == [(OUT, None)] * 2
    assert_balance_matches_ledger(env)


def test_seri_la_mot_phan_di_theo_lo_da_biet_phan_du_theo_han(env):  # noqa: F811
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 3, [], lot=a)
    _in(env, 20, ["B1"], lot=b)
    doc = _out(env, 10, ["X1", "B1"])
    assert _lines(env, doc) == [(b.id, D(7), ["X1", "B1"]), (a.id, D(3), [])]
    result = post(env, doc, ack=False)
    assert result.errors == [] and _serial_warnings(result) == [(42, "X1 chưa có trong sổ seri")]
    assert post(env, doc).posted


def test_seri_la_nguoi_chon_lo_hay_khong_lo_thi_giu(env):  # noqa: F811
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, [], lot=a)
    _in(env, 5, [], lot=b)
    _in(env, 5, [])
    assert _lines(env, _out(env, 2, ["X1"], lot_id=b.id)) == [(b.id, D(2), ["X1"])]
    assert _lines(env, _out(env, 2, ["X1"], lot_id=None, lot_source=1)) == [(None, D(2), ["X1"])]


def test_seri_la_ngan_khong_co_lo_nao_thi_dong_khong_lo_nhu_cu(env):  # noqa: F811
    _in(env, 5, [])
    doc = _out(env, 2, ["X1"])
    assert _lines(env, doc) == [(None, D(2), ["X1"])]
    assert post(env, doc).posted


# ── Y2: lô của seri đã hết hàng ở ngăn (A1 chốt 22/12): chia theo hạn, luật 42 nhắc, không chặn ──────

def _emptied(env, lots, *, serial="A1"):  # noqa: F811
    """Lô LA nhập 3 có seri rồi xuất hết bằng phiếu không ghi seri: sổ seri còn ghi `serial` ở LA. `lots`: các lô khác còn hàng."""
    a = _lot(env, "LA")
    _in(env, 3, [serial], lot=a)
    others = []
    for name, qty, serials in lots:
        others.append(_lot(env, name))
        _in(env, qty, serials, lot=others[-1])
    assert post(env, _out(env, 3, [], lot_id=a.id)).posted
    return a, others


def test_lo_cua_seri_het_hang_luu_lai_va_xac_nhan_khong_chia_lai(env):  # noqa: F811
    from app.modules.stock import lot_service

    a, (b, c) = _emptied(env, [("LB", 4, []), ("LC", 15, [])])
    doc = _out(env, 6, ["A1"])
    first = _lines(env, doc)
    assert first == [(b.id, D(4), ["A1"]), (c.id, D(2), [])]
    for _ in range(2):
        assert lot_service.refresh_auto_lots(env.db, doc.id) is False
    result = post(env, doc, ack=False)
    assert not result.posted and result.errors == []
    assert _serial_warnings(result) == [(42, "A1 theo sổ seri thuộc lô LA, dòng ghi lô LB")]
    assert post(env, doc).posted and _lines(env, doc) == first
    assert _state(env, "A1") == [(OUT, None)]
    assert_balance_matches_ledger(env)


def test_lo_cua_seri_het_hang_lan_seri_lo_con_hang_khong_thanh_khong_ro_lo(env):  # noqa: F811
    """A1 ở lô đã hết, C1 ở lô còn: dòng C1 nhận cả hai seri với số lượng 1; lần tính sau không được coi là seri nhiều lô."""
    from app.modules.stock import lot_service

    a, (b, c) = _emptied(env, [("LB", 10, []), ("LC", 10, ["C1"])])
    doc = _out(env, 5, ["A1", "C1"])
    first = _lines(env, doc)
    assert first == [(c.id, D(1), ["A1", "C1"]), (b.id, D(4), [])]
    assert lot_service.refresh_auto_lots(env.db, doc.id) is False
    assert _lines(env, doc) == first
    assert post(env, doc).posted


def test_lo_cua_seri_bi_dong_khac_giu_het_thi_chia_theo_han(env):  # noqa: F811
    from app.modules.stock import lot_service

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 3, ["A1"], lot=a)
    _in(env, 20, [], lot=b)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "3", "lot_id": a.id}, {"qty": "5", "serial_nos": ["A1"]}])
    assert _lines(env, doc) == [(a.id, D(3), []), (b.id, D(5), ["A1"])]
    assert lot_service.refresh_auto_lots(env.db, doc.id) is False
    assert post(env, doc).posted


def test_lo_cua_seri_het_hang_nguoi_chon_lo_do_thi_giu_va_luat_7_chan(env):  # noqa: F811
    a, _ = _emptied(env, [("LB", 20, [])])
    doc = _out(env, 2, ["A1"], lot_id=a.id)
    assert _lines(env, doc) == [(a.id, D(2), ["A1"])]
    result = post(env, doc)
    assert not result.posted and {i.rule for i in result.errors} == {7}


def test_lo_cua_seri_het_hang_ca_ngan_thieu_thi_luat_7_van_chan(env):  # noqa: F811
    from app.modules.stock import lot_service

    a, (b,) = _emptied(env, [("LB", 2, [])])
    doc = _out(env, 5, ["A1"])
    assert _lines(env, doc) == [(b.id, D(5), ["A1"])]
    result = post(env, doc)
    assert not result.posted and {i.rule for i in result.errors} == {7}
    assert lot_service.refresh_auto_lots(env.db, doc.id) is False


def test_lo_cua_seri_co_hang_lai_thi_luc_xac_nhan_lay_dung_lo(env):  # noqa: F811
    """Dòng đã lưu lấy lô B vì lô A của A1 hết; lô A có hàng lại trước khi xác nhận thì A1 về đúng lô A, tính một lần rồi thôi."""
    from app.modules.stock import lot_service

    a, (b,) = _emptied(env, [("LB", 20, [])])
    doc = _out(env, 5, ["A1"])
    assert _lines(env, doc) == [(b.id, D(5), ["A1"])]
    _in(env, 2, [], lot=a)
    assert lot_service.refresh_auto_lots(env.db, doc.id) is True
    env.db.commit()
    assert sum(q for _, q, _ in _lines(env, doc)) == 5
    assert next(lot for lot, _, serials in _lines(env, doc) if serials) == a.id
    assert lot_service.refresh_auto_lots(env.db, doc.id) is False


def test_lo_da_luu_khong_con_du_thi_chia_lai_dong_do(env):  # noqa: F811
    from app.modules.stock import lot_service

    _, (b, c) = _emptied(env, [("LB", 5, []), ("LC", 20, [])])
    doc = _out(env, 5, ["A1"])
    assert _lines(env, doc) == [(b.id, D(5), ["A1"])]
    assert post(env, _out(env, 3, [], lot_id=b.id)).posted
    assert lot_service.refresh_auto_lots(env.db, doc.id) is True
    env.db.commit()
    assert _lines(env, doc) == [(b.id, D(2), ["A1"]), (c.id, D(3), [])]
    assert post(env, doc).posted
