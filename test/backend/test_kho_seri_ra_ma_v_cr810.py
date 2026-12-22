"""bao-CR-810 — Rà độc lập bản sửa V1–V6, W1, W2 (biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 20).

Y2, Y3 đã sửa cùng ngày nên đã gỡ dấu `xfail`. Y4 (mục 21) chưa sửa: sửa xong gỡ dấu.
"""
from decimal import Decimal as D

import pytest
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import CHECKER, assert_balance_matches_ledger, cancel, make_doc, post
from test_kho_seri_cum_8_cr810 import (  # noqa: F401
    IN_STOCK,
    NOT_IN,
    OUT,
    _book,
    _in,
    _lines,
    _lot,
    _out,
    _serial_warnings,
    _update,
    env,
)
from test_kho_seri_ra_ma_cum_8_cr810 import _brand, _more


def _payload(env, doc, change=None):  # noqa: F811
    """Dòng đang có của phiếu, đúng như biểu mẫu gửi lại; `change`: số dòng -> bộ seri mới."""
    from app.modules.stock.model import StockDocLine

    rows = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
    serials = [s for _, _, s in _lines(env, doc)]
    rows = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
    return [{"id": ln.id, "product_id": ln.product_id, "brand_id": ln.brand_id, "qty": str(ln.qty), "lot_id": ln.lot_id,
             "lot_source": int(ln.lot_source), "serial_nos": (change or {}).get(ln.line_no, s)} for ln, s in zip(rows, serials)]


def _total(env, doc):  # noqa: F811
    return sum(q for _, q, _ in _lines(env, doc))


# ── V1: seri không được làm phiếu đủ hàng bị chặn ────────────────────────────────────────────────────

def test_lo_cua_seri_da_het_hang_o_so_kho_ma_kho_con_lo_khac(env):  # noqa: F811
    """Xuất trước không ghi seri nên sổ seri còn ghi A1 ở lô A dù lô A đã hết. Lô B còn 20, xuất 5 có quét A1 phải qua."""
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 3, ["A1"], lot=a)
    _in(env, 20, [], lot=b)
    assert post(env, _out(env, 3, [], lot_id=a.id)).posted
    assert post(env, _out(env, 5, [])).posted            # không ghi seri thì qua
    result = post(env, _out(env, 5, ["A1"]))
    assert result.posted, [i.message for i in result.errors]


def _emptied_lot_a(env, a, b):  # noqa: F811
    """Lô A nhập 3 có A1 rồi xuất hết không ghi seri, lô B còn 20: sổ seri còn ghi A1 ở lô A."""
    _in(env, 3, ["A1"], lot=a)
    _in(env, 20, [], lot=b)
    assert post(env, _out(env, 3, [], lot_id=a.id)).posted


@pytest.mark.parametrize("serials", [
    pytest.param(["A1"], marks=pytest.mark.xfail(strict=True, reason="Y4: lô của A1 đã hết nên dòng bị chọn lô lại mỗi lần xác nhận")),
    ["LA-X"], []])
def test_lo_da_luu_con_du_thi_xac_nhan_khong_doi_sang_lo_moi_ve(env, serials):  # noqa: F811
    """Phiếu nháp đã lưu lấy lô B. Lô C hạn gần hơn nhập về sau đó: B vẫn đủ hàng thì giữ B, như dòng không ghi seri."""
    from datetime import date, timedelta

    from app.modules.stock import lot_service

    def lot(no, days):
        return lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": no, "exp_date": date.today() + timedelta(days=days)}])[0]

    b = lot("LB", 300)
    _emptied_lot_a(env, lot("LA", 50), b)
    doc = _out(env, 5, serials)
    first = _lines(env, doc)
    assert first == [(b.id, D(5), serials)]
    _in(env, 9, [], lot=lot("LC", 100))
    changed = lot_service.refresh_auto_lots(env.db, doc.id)
    env.db.commit()
    assert (changed, _lines(env, doc)) == (False, first)


def test_lo_cua_seri_da_het_huy_phieu_va_chuyen_kho(env):  # noqa: F811
    from app.modules.stock.model import StockDocLine

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _emptied_lot_a(env, a, b)
    out = _out(env, 5, ["A1"])
    assert post(env, out).posted and cancel(env, out).posted
    assert int(_book(env, "A1").status) == IN_STOCK
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "6", "to_brand_id": env.ida.id, "serial_nos": ["A1"]}],
                    to_warehouse_id=env.kho_2.id)
    lines = env.db.query(StockDocLine).filter(StockDocLine.doc_id == move.id).all()
    assert [(ln.lot_id, ln.to_lot_id, D(ln.qty)) for ln in lines] == [(b.id, b.id, D(6))]
    assert post(env, move).posted
    assert (_book(env, "A1").warehouse_id, _book(env, "A1").lot_id) == (env.kho_2.id, b.id)
    assert_balance_matches_ledger(env)


def test_hai_dong_cung_lo_cung_ghi_seri_khong_lay_trung_hang(env):  # noqa: F811
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 3, ["A1", "A2"], lot=a)
    _in(env, 20, [], lot=b)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "4", "serial_nos": ["A1"]}, {"qty": "4", "serial_nos": ["A2"]}])
    lines = _lines(env, doc)
    assert sum(q for lot, q, _ in lines if lot == a.id) == 3 and sum(q for _, q, _ in lines) == 8
    assert sorted(s for lot, _, ss in lines if lot == a.id for s in ss) == ["A1", "A2"]
    assert post(env, doc, ack=False).posted
    assert_balance_matches_ledger(env)


def test_luu_di_luu_lai_doi_thu_tu_bot_them_seri_giu_tong(env):  # noqa: F811
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1", "B2"], lot=b)
    doc = _out(env, 7, ["B1", "B2", "A1"])
    assert _total(env, doc) == 7
    line = next(i for i, (lot, _, _) in enumerate(_lines(env, doc), 1) if lot == b.id)
    for serials in (["B2", "B1"], ["B1"], [], ["B2", "B1"], ["B1", "B2"]):
        _update(env, doc, _payload(env, doc, {line: serials}))
        lines = _lines(env, doc)
        assert _total(env, doc) == 7, (serials, lines)
        assert sorted(s for _, _, ss in lines for s in ss) == sorted(["A1", *serials])
    result = post(env, doc, ack=False)
    assert result.posted, [i.message for i in result.errors + result.warnings]
    assert_balance_matches_ledger(env)


def test_chuyen_mot_buoc_nhieu_lo_thieu_o_lo_seri_chia_ca_lo_nhan(env):  # noqa: F811
    from app.modules.stock.model import StockDocLine

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 2, ["A1"], lot=a)
    _in(env, 9, [], lot=b)
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "6", "to_brand_id": env.ida.id, "serial_nos": ["A1", "LA-X"]}],
                   to_warehouse_id=env.kho_2.id)
    lines = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all()
    assert {(ln.lot_id, ln.to_lot_id, D(ln.qty)) for ln in lines} == {(a.id, a.id, D(2)), (b.id, b.id, D(4))}
    assert post(env, doc).posted and _book(env, "A1").warehouse_id == env.kho_2.id
    assert cancel(env, doc).posted and _book(env, "A1").warehouse_id == env.kho.id
    assert_balance_matches_ledger(env)


def test_thieu_hang_that_thi_van_chan_dung_luat_7(env):  # noqa: F811
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 2, ["A1"], lot=a)
    _in(env, 3, [], lot=b)
    for serials in (["A1"], ["LA-X"], ["A1", "LA-X"]):
        doc = _out(env, 6, serials)
        assert _total(env, doc) == 6
        result = post(env, doc)
        assert not result.posted and {i.rule for i in result.errors} == {7}


def test_seri_nhieu_lo_hon_so_luong_doi_so_luong_len_thi_tu_chia(env):  # noqa: F811
    """Ban đầu xuất 1 mà quét A1, B1: để trống lô. Sửa số thành 2 thì máy chia được, không kẹt ở trạng thái cũ."""
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1"], lot=b)
    doc = _out(env, 1, ["A1", "B1"])
    assert _lines(env, doc) == [(None, D(1), ["A1", "B1"])]
    payload = _payload(env, doc)
    payload[0]["qty"] = "2"
    _update(env, doc, payload)
    assert sorted(_lines(env, doc)) == sorted([(a.id, D(1), ["A1"]), (b.id, D(1), ["B1"])])


# ── V2: sửa số nhận xen giữa ─────────────────────────────────────────────────────────────────────────

def _received(db, client_as, **body):  # noqa: F811
    from nhan_hang_factory import build_stock_env, keeper_env, make_po

    world = build_stock_env(db)
    po, item, (delivery,) = make_po(world)
    client = client_as(keeper_env(world))
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "delivery_id": delivery.id, "warehouse_code": "HL", "qty": "5", **body})
    assert res.status_code == 200, res.text
    return world, client, res.json()["data"]["doc_id"]


def _correct(client, doc_id, **body):
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct", json={"reason": "đếm lại", **body})
    assert res.status_code == 200, res.text
    return res.json()["data"]["doc_id"]


def test_sua_so_nhan_hai_lo_seri_ve_dung_lo(db, client_as):  # noqa: F811
    from app.modules.stock.model import StockDocLine

    world, client, doc_id = _received(db, client_as, lots=[{"lot_no": "LA", "qty": "2", "serial_nos": ["A1", "A2"]},
                                                           {"lot_no": "LB", "qty": "3", "serial_nos": ["B1", "B2"]}])
    lots = {s: _book(world, s).lot_id for s in ("A1", "B1")}
    assert lots["A1"] != lots["B1"]
    for lot_id in lots.values():
        extra = make_doc(world, 1, "NHAP_KHAC", [{"qty": "9", "unit_cost": "1", "brand_id": _brand(world), "lot_id": lot_id}])
        assert post(world, extra).posted
    issue = make_doc(world, 2, "XUAT_KHAC", [{"qty": "2", "brand_id": _brand(world), "serial_nos": ["A1", "B1"]}])
    assert post(world, issue).posted
    rows = db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id).order_by(StockDocLine.line_no).all()
    new_id = _correct(client, doc_id, lots=[{"line_id": ln.id, "qty": str(D(ln.entry_qty or ln.qty) + 1)} for ln in rows])
    assert [int(_book(world, s).status) for s in ("A1", "B1", "A2", "B2")] == [OUT, OUT, IN_STOCK, IN_STOCK]
    assert cancel(world, issue).posted
    for serial in ("A1", "B1"):
        row = _book(world, serial)
        assert (int(row.status), row.lot_id, row.last_doc_id) == (IN_STOCK, lots[serial], new_id)


def test_sua_so_nhan_sau_chuoi_chuyen_roi_xuat_huy_nguoc(db, client_as):  # noqa: F811
    world, client, doc_id = _received(db, client_as, serial_nos=["S1", "S2"])
    _more(world)
    home = _book(world, "S1").warehouse_id
    move = make_doc(world, 3, "CHUYEN_KHO", [{"qty": "1", "brand_id": _brand(world), "to_brand_id": _brand(world),
                                              "serial_nos": ["S1"]}], to_warehouse_id=world.kho_2.id)
    assert post(world, move).posted
    issue = make_doc(world, 2, "XUAT_KHAC", [{"qty": "1", "brand_id": _brand(world), "serial_nos": ["S1"]}],
                     warehouse_id=world.kho_2.id)
    assert post(world, issue).posted
    new_id = _correct(client, doc_id, qty="6")
    assert int(_book(world, "S1").status) == OUT
    assert cancel(world, issue).posted and _book(world, "S1").warehouse_id == world.kho_2.id
    assert cancel(world, move).posted
    row = _book(world, "S1")
    assert (int(row.status), row.warehouse_id, row.last_doc_id) == (IN_STOCK, home, new_id)
    res = client.post(f"/api/goods-receipt/receipts/{new_id}/cancel", json={"reason": "nhầm"})
    assert res.status_code == 200, res.text
    assert int(_book(world, "S1").status) == NOT_IN


def test_sua_so_nhan_co_phieu_xuat_da_huy_truoc_do(db, client_as):  # noqa: F811
    """S1 xuất, hủy, xuất lại; sửa số nhận; hủy phiếu xuất sau: vẫn về *Trong kho* theo phiếu nhận mới."""
    world, client, doc_id = _received(db, client_as, serial_nos=["S1"])
    _more(world)
    docs = []
    for _ in range(2):
        docs.append(make_doc(world, 2, "XUAT_KHAC", [{"qty": "1", "brand_id": _brand(world), "serial_nos": ["S1"]}]))
        assert post(world, docs[-1]).posted
        if len(docs) == 1:
            assert cancel(world, docs[0]).posted
    new_id = _correct(client, doc_id, qty="4")
    assert int(_book(world, "S1").status) == OUT
    assert cancel(world, docs[1]).posted
    row = _book(world, "S1")
    assert (int(row.status), row.last_doc_id) == (IN_STOCK, new_id)


# ── V4: Thực xuất ít hơn số seri ─────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("doc_type", [2, 3])
def test_thuc_xuat_theo_don_vi_giao_dich_va_phieu_chuyen_cung_nhac(env, doc_type):  # noqa: F811
    """1 thùng = 2 cái: xuất 2 thùng ghi 4 seri, bốc 1 thùng. Lần gửi chưa đọc cảnh báo thì chưa ghi sổ, số trên phiếu giữ nguyên."""
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDocLine

    serials = ["S1", "S2", "S3", "S4"]
    _in(env, 4, serials)
    unit_id = env.db.query(StockDocLine.unit_id).first()[0]
    line = {"qty": "4", "entry_unit_id": unit_id, "entry_qty": "2", "entry_factor": "2", "serial_nos": serials}
    doc = (make_doc(env, 2, "XUAT_KHAC", [line]) if doc_type == 2 else
           make_doc(env, 3, "CHUYEN_KHO", [{**line, "to_brand_id": env.ida.id}], to_warehouse_id=env.kho_2.id))
    line_id = env.db.query(StockDocLine.id).filter(StockDocLine.doc_id == doc.id).scalar()
    env.db.commit()
    result = posting_service.post_stock_doc(env.db, doc.id, CHECKER, acknowledged=False, actual_qty={line_id: (None, D(1))})
    assert not result.posted and _serial_warnings(result) == [(42, "Dòng 1 thực xuất 2 nhưng ghi 4 seri")]
    env.db.expire_all()
    assert D(env.db.get(StockDocLine, line_id).qty) == 4 and _book(env, "S1").warehouse_id == env.kho.id


# ── V3, W1: dọn số seri ──────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("raw,clean", [("\u200bSN1", "SN1"), ("SN\u00ad1", "SN1"), ("\ufeffSN1\u200f", "SN1"), ("\u200b\u200d", None)])
def test_ky_tu_an_bi_bo_ky_tu_thuong_giu(raw, clean):
    from app.modules.stock import serial_service

    out = serial_service.clean_line_serials([raw], "Dòng 1")
    assert out == ([clean] if clean else [])


@pytest.mark.parametrize("text,expected", [("SN 001, SN 002", ["SN 001", "SN 002"]), ("SN 001\nSN 002\r\n", ["SN 001", "SN 002"]),
                                           ("A1 A2  A3", ["A1", "A2", "A3"]), (" ; ,\n", []), ("SN 001,", ["SN 001"])])
def test_tach_chuoi_dan(text, expected):
    from app.modules.stock import serial_service

    assert serial_service.split_text(text) == (expected, [])


def test_khoang_trang_dinh_lien_so_nhu_khoang_trang_thuong():
    """Chép từ trang web hay Excel ra khoảng trắng dính liền (U+00A0): MySQL coi bằng khoảng trắng thường, máy phải so như vậy."""
    from app.modules.stock import serial_service

    assert serial_service.clean_line_serials(["SN\u00a01", "SN 1"], "Dòng 1") == ["SN\u00a01"]


# ── W2: tệp tồn ban đầu ──────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("cell,ok", [(24001, True), (24001.0, True),
                                     (999_999_999_999_999, True), (10 ** 15, False),
                                     (1.23456789012346e17, False), ("123456789012345678", True), ("0024001", True), (None, True)])
def test_o_seri_kieu_so_qua_dai_thi_bao_loi(cell, ok):
    import importlib

    module = importlib.import_module("scripts.import_stock_opening")
    out = module._serial_cell(cell)
    text, error = out if isinstance(out, tuple) else (out, "")
    assert (not error) is ok, out
    if ok and cell is not None:
        assert "." not in str(text) and "e" not in str(text).lower()


@pytest.mark.parametrize("cell,text", [(24001.0, "24001"), (24001, "24001"), ("24001.0", "24001.0"), ("0024001", "0024001"),
                                       (24001.5, "24001.5"), (0.0, "0")])
def test_o_seri_so_nguyen_bo_phan_thap_phan_chu_giu_nguyen(cell, text):
    import importlib

    assert importlib.import_module("scripts.import_stock_opening")._serial_cell(cell) == (text, "")
