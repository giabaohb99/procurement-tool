"""bao-CR-810 — Số seri máy chủ cụm 6–7: hai bảng, lưu seri ở phiếu nháp và lần nhận ĐMH, `POST /api/stock/serials/parse`.

Hợp đồng: `doc/erp/kho/plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md` mục 1, 2, 3 và các điểm chốt P1..P5, N1..N7 ở
mục 8.3. Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 3.6, 6, 7. Ghi sổ seri lúc xác nhận, hủy thuộc
cụm 8, chưa kiểm ở đây.
"""
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả


# ── Tách chữ dán, sinh dải số ────────────────────────────────────────────────────────────────────────

def test_tach_chu_dan_theo_moi_dau_tach_va_sinh_dai_giu_so_chu_so():
    from app.modules.stock.serial_service import split_text

    serials, errors = split_text("SN-1\nSN-2, SN-3;SN-4\tSN 5, \t SN 6 \r\n\nA0098 .. A0101")
    assert serials == ["SN-1", "SN-2", "SN-3", "SN-4", "SN 5", "SN 6", "A0098", "A0099", "A0100", "A0101"]
    assert errors == []
    #  Không có dấu tách nào: tách theo khoảng trắng (xuống dòng ở cuối không tính).
    assert split_text(" SN-5  SN-6 A8..A9\n") == (["SN-5", "SN-6", "A8", "A9"], [])


@pytest.mark.parametrize("start,end,hint", [
    ("SN-5", "SN-1", "nhỏ hơn"),
    ("SN-1", "XX-5", "khác phần chữ"),
    ("SN-A", "SN-B", "chữ số"),
    ("", "SN-5", "cả số đầu và số cuối"),
    ("SN-1", "SN-6000", "quá 5.000"),
])
def test_dai_so_sai_bao_loi_khong_sinh_so(start, end, hint):
    from app.modules.stock.serial_service import expand_range

    serials, error = expand_range(start, end)
    assert serials == [] and hint in error


def test_dai_so_phan_chu_khac_hoa_thuong_van_la_mot_dai():
    from app.modules.stock.serial_service import expand_range

    assert expand_range("sn-08", "SN-10") == (["sn-08", "sn-09", "sn-10"], None)


def test_tach_chu_dan_bo_so_dai_qua_80_ky_tu_va_dai_sai_van_tra_phan_hop_le():
    from app.modules.stock.serial_service import split_text

    serials, errors = split_text(f"OK-1 {'x' * 81} B5..B1 OK-2")
    assert serials == ["OK-1", "OK-2"]
    assert len(errors) == 2 and "dài quá 80" in errors[0] and "nhỏ hơn" in errors[1]


def test_tach_chu_dan_du_tran_thi_dung_va_khong_sinh_dai_dau_cuoi(monkeypatch):
    """Rà K1: đủ 5.000 số thì dừng, không sinh tiếp; dải số đầu / số cuối cũng không sinh. Câu cắt bớt chỉ báo một lần."""
    from app.modules.stock import serial_service

    calls = []
    real = serial_service.expand_range
    monkeypatch.setattr(serial_service, "expand_range", lambda a, b: calls.append((a, b)) or real(a, b))
    text = " ".join(f"S{i}" for i in range(6000))
    result = serial_service.parse(None, None, product_id=None, text=text, range_from="R1", range_to="R9")
    assert result["serial_nos"] == [f"S{i}" for i in range(5000)]
    assert calls == [] and result["errors"] == ["Danh sách quá 5.000 số, chỉ lấy 5.000 số đầu"]
    #  Chưa đủ: dải đầu / cuối vẫn sinh, vượt thì cắt.
    result = serial_service.parse(None, None, product_id=None, text="X1 X2", range_from="R0001", range_to="R4999")
    assert len(result["serial_nos"]) == 5000 and result["serial_nos"][-1] == "R4998"
    assert result["errors"] == ["Danh sách quá 5.000 số, chỉ lấy 5.000 số đầu"]


def test_lam_sach_seri_mot_dong_cat_trang_bo_rong_bo_lap_theo_khoa_khong_dau():
    from fastapi import HTTPException

    from app.modules.stock.serial_service import clean_line_serials

    assert clean_line_serials([" A1 ", "", "a1", "B2", "Đ3", "d3", "B2"], "Dòng 1") == ["A1", "B2", "Đ3"]
    with pytest.raises(HTTPException) as exc:
        clean_line_serials(["x" * 81], "Dòng 2")
    assert exc.value.status_code == 422 and "Dòng 2" in exc.value.detail


# ── Lưu seri ở phiếu nháp ────────────────────────────────────────────────────────────────────────────

def _world(db, world, client_as, grants=None):  # noqa: F811
    from test_kho_lo_chon_theo_han_cr810 import _api_world, _client

    kho, chai, body = _api_world(db, world)
    client = _client(world, client_as, "a1", grants or {"stock_doc": ("read", "create", "write"), "stock": ("read",)})
    return kho, chai, body, client


def _detail_serials(client, doc_id):
    res = client.get(f"/api/stock/docs/{doc_id}")
    assert res.status_code == 200, res.text
    return [ln["serial_nos"] for ln in res.json()["data"]["lines"]]


def _line_payload(client, doc_id):
    """Dòng của phiếu ở dạng gửi lại khi sửa (chỉ ô cần cho bài kiểm)."""
    lines = client.get(f"/api/stock/docs/{doc_id}").json()["data"]["lines"]
    return [{"id": ln["id"], "product_id": ln["product_id"], "qty": str(ln["qty"])} for ln in lines]


def test_luu_nhap_seri_chuan_hoa_tra_ve_theo_thu_tu_go(db, world, client_as):  # noqa: F811
    _, _, body, client = _world(db, world, client_as)
    res = client.post("/api/stock/docs", json=body(1, "NHAP_KHAC", [
        {"qty": "3", "serial_nos": [" SN-3 ", "SN-1", "", "sn-1", "SN-2"]}, {"qty": "1"}]))
    assert res.status_code == 201, res.text
    doc_id = res.json()["data"]["id"]
    assert _detail_serials(client, doc_id) == [["SN-3", "SN-1", "SN-2"], []]


def test_sua_phieu_khong_gui_seri_thi_giu_gui_rong_thi_xoa(db, world, client_as):  # noqa: F811
    """P4: không gửi `serial_nos` thì giữ; gửi `[]` thì xóa."""
    _, _, body, client = _world(db, world, client_as)
    doc_id = client.post("/api/stock/docs", json=body(1, "NHAP_KHAC", [{"qty": "2", "serial_nos": ["A1", "A2"]}])).json()["data"]["id"]
    lines = _line_payload(client, doc_id)
    lines[0]["qty"] = "5"
    assert client.patch(f"/api/stock/docs/{doc_id}", json={"lines": lines}).status_code == 200
    assert _detail_serials(client, doc_id) == [["A1", "A2"]]
    lines[0]["serial_nos"] = ["A2", "A3"]
    assert client.patch(f"/api/stock/docs/{doc_id}", json={"lines": lines}).status_code == 200
    assert _detail_serials(client, doc_id) == [["A2", "A3"]]
    lines[0]["serial_nos"] = []
    assert client.patch(f"/api/stock/docs/{doc_id}", json={"lines": lines}).status_code == 200
    assert _detail_serials(client, doc_id) == [[]]


def test_bo_dong_co_seri_thi_seri_cua_dong_do_mat_theo(db, world, client_as):  # noqa: F811
    from app.modules.stock.model import StockSerialLine

    _, _, body, client = _world(db, world, client_as, {"stock_doc": ("read", "create", "write", "delete")})
    doc_id = client.post("/api/stock/docs", json=body(1, "NHAP_KHAC", [
        {"qty": "1", "serial_nos": ["X1"]}, {"qty": "1", "serial_nos": ["Y1"]}])).json()["data"]["id"]
    lines = _line_payload(client, doc_id)
    assert client.patch(f"/api/stock/docs/{doc_id}", json={"lines": lines[1:]}).status_code == 200
    assert _detail_serials(client, doc_id) == [["Y1"]]
    db.expire_all()
    assert sorted(r.serial_no for r in db.query(StockSerialLine).all()) == ["Y1"]
    assert client.delete(f"/api/stock/docs/{doc_id}").status_code == 200
    db.expire_all()
    assert db.query(StockSerialLine).count() == 0


def test_seri_dai_qua_80_ky_tu_bao_dung_so_dong(db, world, client_as):  # noqa: F811
    _, _, body, client = _world(db, world, client_as)
    res = client.post("/api/stock/docs", json=body(1, "NHAP_KHAC", [{"qty": "1"}, {"qty": "1", "serial_nos": ["x" * 81]}]))
    assert res.status_code == 422 and "Dòng 2" in res.text


def test_dong_kiem_ke_khong_ghi_seri(db, world, client_as):  # noqa: F811
    _, _, body, client = _world(db, world, client_as)
    res = client.post("/api/stock/docs", json=body(4, "DC_KIEM_KE", [{"counted_qty": "5", "serial_nos": ["K1"]}]))
    assert res.status_code == 400 and "kiểm kê" in res.text
    #  Danh sách rỗng ở dòng kiểm kê không có gì để ghi: cho qua.
    res = client.post("/api/stock/docs", json=body(4, "DC_KIEM_KE", [{"counted_qty": "5", "serial_nos": []}]))
    assert res.status_code == 201, res.text


def test_tran_so_seri_mot_phieu(db, world, client_as, monkeypatch):  # noqa: F811
    """P5: trần 20.000 số một phiếu (bài kiểm hạ trần xuống 3 cho nhanh). Vượt thì không lưu gì."""
    from app.modules.stock import serial_service
    from app.modules.stock.model import StockDoc, StockSerialLine

    monkeypatch.setattr(serial_service, "MAX_SERIALS_PER_DOC", 3)
    _, _, body, client = _world(db, world, client_as)
    res = client.post("/api/stock/docs", json=body(1, "NHAP_KHAC", [
        {"qty": "2", "serial_nos": ["A1", "A2"]}, {"qty": "2", "serial_nos": ["B1", "B2"]}]))
    assert res.status_code == 422 and "quá 3" in res.text
    db.expire_all()
    assert db.query(StockDoc).count() == 0 and db.query(StockSerialLine).count() == 0


def test_tran_so_seri_mot_dong_o_tang_schema_va_tang_dich_vu(monkeypatch):
    from fastapi import HTTPException
    from pydantic import ValidationError

    from app.modules.stock import serial_service
    from app.modules.stock.schema import StockDocLineIn

    with pytest.raises(ValidationError):
        StockDocLineIn(product_id=1, qty="1", serial_nos=["x"] * 20001)
    with pytest.raises(ValidationError):
        StockDocLineIn(product_id=1, qty="1", serial_nos=["x" * 201])
    monkeypatch.setattr(serial_service, "MAX_SERIALS_PER_LINE", 2)
    with pytest.raises(HTTPException) as exc:
        serial_service.clean_line_serials(["A", "B", "C"], "Dòng 4")
    assert exc.value.status_code == 422 and "Dòng 4" in exc.value.detail


def test_sao_chep_phieu_khong_chep_seri(db, world, client_as):  # noqa: F811
    """N3: chép seri sang phiếu mới thì gần như chắc trùng, luật 41 báo cả phiếu."""
    _, _, body, client = _world(db, world, client_as)
    doc_id = client.post("/api/stock/docs", json=body(1, "NHAP_KHAC", [{"qty": "1", "serial_nos": ["C1"]}])).json()["data"]["id"]
    res = client.post(f"/api/stock/docs/{doc_id}/copy")
    assert res.status_code in (200, 201), res.text
    assert _detail_serials(client, res.json()["data"]["id"]) == [[]]


def test_dong_xuat_seri_chua_co_trong_so_thi_chia_lo_theo_han(db, world, client_as):  # noqa: F811
    """P1 (sửa 22/12): seri chưa có trong sổ thì máy vẫn chọn lô theo hạn như dòng không seri, lúc tạo và lúc sửa phiếu."""
    from app.modules.stock import doc_service, lot_service, posting_service
    from app.modules.stock.schema import StockDocCreate

    _, chai, body, client = _world(db, world, client_as)
    lot = lot_service.ensure_lots(db, chai, None, [{"lot_no": "L1"}])[0]
    doc = doc_service.create_doc(db, StockDocCreate(**body(1, "NHAP_KHAC", [
        {"lot_id": lot.id, "qty": "10", "unit_cost": "1000"}])).model_dump(), world.user_id("a3"))
    db.commit()
    assert posting_service.post_stock_doc(db, doc.id, world.user_id("b1"), acknowledged=True).posted
    db.commit()

    res = client.post("/api/stock/docs", json=body(2, "XUAT_KHAC", [{"qty": "2", "serial_nos": ["S1", "S2"]}, {"qty": "3"}]))
    assert res.status_code == 201, res.text
    doc_id = res.json()["data"]["id"]
    lines = client.get(f"/api/stock/docs/{doc_id}").json()["data"]["lines"]
    assert [(ln["lot_id"], ln["serial_nos"]) for ln in lines] == [(lot.id, ["S1", "S2"]), (lot.id, [])]

    #  Dòng máy đã chọn lô (lot_source AUTO) nhận thêm seri lạ thì vẫn có lô.
    payload = [{"id": ln["id"], "product_id": ln["product_id"], "qty": str(ln["qty"])} for ln in lines]
    payload[1]["serial_nos"] = ["S3"]
    res = client.patch(f"/api/stock/docs/{doc_id}", json={"lines": payload})
    assert res.status_code == 200, res.text
    lines = client.get(f"/api/stock/docs/{doc_id}").json()["data"]["lines"]
    assert [(ln["lot_id"], ln["serial_nos"]) for ln in lines] == [(lot.id, ["S1", "S2"]), (lot.id, ["S3"])]


# ── Seri ở lần nhận ĐMH ──────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def env(db):
    from nhan_hang_factory import build_stock_env

    return build_stock_env(db)


def _receive(client, po, item, delivery, qty, lots=None, **body):
    payload = {"po_item_id": item.id, "delivery_id": delivery.id, "warehouse_code": "HL", "qty": qty, **body}
    if lots is not None:
        payload["lots"] = lots
    return client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts", json=payload)


def _doc_lines(env, doc_id):
    from app.modules.stock import serial_service
    from app.modules.stock.model import StockDocLine, StockLot

    env.db.expire_all()
    lots = {lot.id: lot.lot_no for lot in env.db.query(StockLot).all()}
    rows = (env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id)
            .order_by(StockDocLine.line_no, StockDocLine.id).all())
    serials = serial_service.serials_by_line(env.db, [ln.id for ln in rows])
    return [(lots.get(ln.lot_id), D(ln.qty), serials.get(ln.id, [])) for ln in rows]


def test_lan_nhan_seri_theo_lo_va_phan_khong_lo(env, client_as):  # noqa: F811
    from nhan_hang_factory import keeper_env, make_po

    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    res = _receive(client, po, item, d1, "10", [{"lot_no": "L1", "qty": "6", "serial_nos": ["A1", "A2"]},
                                                {"lot_no": "", "qty": "0.5", "serial_nos": ["Z9"]}],
                   serial_nos=["N1", " N2 ", "n1"])
    assert res.status_code == 200, res.text
    doc_id = res.json()["data"]["doc_id"]
    assert _doc_lines(env, doc_id) == [("L1", D(6), ["A1", "A2"]), (None, D(4), ["N1", "N2", "Z9"])]

    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    row = detail["items"][0]["deliveries"][0]["receipts"][0]
    assert row["serial_nos"] == ["N1", "N2", "Z9"]
    assert [(x["lot_no"], x["serial_nos"]) for x in row["lots"]] == [("L1", ["A1", "A2"]), ("", ["N1", "N2", "Z9"])]


def test_lan_nhan_khong_con_phan_khong_lo_ma_co_seri_khong_lo_bi_chan(env, client_as):  # noqa: F811
    from nhan_hang_factory import keeper_env, make_po, received

    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    res = _receive(client, po, item, d1, "10", [{"lot_no": "L1", "qty": "10"}], serial_nos=["N1"])
    assert res.status_code == 400 and "ghi seri vào từng lô" in res.text
    assert received(env, d1) == D(0)


def test_lan_nhan_seri_dai_qua_80_hoac_qua_tran_lan_nhan_bi_chan(env, client_as, monkeypatch):  # noqa: F811
    from nhan_hang_factory import keeper_env, make_po, received

    from app.modules.stock import serial_service

    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    res = _receive(client, po, item, d1, "10", [{"lot_no": "L1", "qty": "5", "serial_nos": ["x" * 81]}])
    assert res.status_code == 422 and "Lô L1" in res.text
    monkeypatch.setattr(serial_service, "MAX_SERIALS_PER_DOC", 2)
    res = _receive(client, po, item, d1, "10", [{"lot_no": "L1", "qty": "5", "serial_nos": ["A1", "A2"]}], serial_nos=["N1"])
    assert res.status_code == 422 and "quá 2" in res.text
    assert received(env, d1) == D(0)


def test_kho_chua_bat_so_bo_seri_kem_canh_bao(env, client_as):  # noqa: F811
    """N4: kho không có sổ thì không có phiếu để giữ seri; seri bỏ đi kèm cảnh báo, lần nhận vẫn ghi."""
    from nhan_hang_factory import keeper_env, make_po, received

    po, item, (d1,) = make_po(env, warehouse="CU")
    client = client_as(keeper_env(env, warehouse=env.kho_cu))
    res = _receive(client, po, item, d1, "3", serial_nos=["K1", "K2"], warehouse_code="CU")
    assert res.status_code == 200, res.text
    assert any("chưa bật sổ" in w and "seri" in w for w in res.json()["data"]["warnings"])
    assert received(env, d1) == D(3)


def test_sua_so_nhan_chep_seri_theo_tung_dong(env, client_as):  # noqa: F811
    """N2: sửa số nhận chép seri của từng dòng sang lần ghi mới; dòng ghi 0 thì seri của dòng đó không chép."""
    from nhan_hang_factory import keeper_env, make_po, received

    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    first = _receive(client, po, item, d1, "100", [{"lot_no": "M1", "qty": "60", "serial_nos": ["M-1"]},
                                                   {"lot_no": "M2", "qty": "30", "serial_nos": ["M-2"]}],
                     serial_nos=["R-1"]).json()["data"]
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    ids = {x["lot_no"]: x["line_id"] for x in detail["items"][0]["deliveries"][0]["receipts"][0]["lots"]}
    res = client.post(f"/api/goods-receipt/receipts/{first['doc_id']}/correct",
                      json={"reason": "đếm lại", "lots": [{"line_id": ids["M1"], "qty": "50"}, {"line_id": ids["M2"], "qty": "0"}]})
    assert res.status_code == 200, res.text
    assert _doc_lines(env, res.json()["data"]["doc_id"]) == [("M1", D(50), ["M-1"]), (None, D(10), ["R-1"])]
    assert received(env, d1) == D(60)


def test_sua_so_nhan_phieu_mot_dong_giu_seri(env, client_as):  # noqa: F811
    from nhan_hang_factory import keeper_env, make_po

    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    first = _receive(client, po, item, d1, "5", serial_nos=["P1", "P2"]).json()["data"]
    res = client.post(f"/api/goods-receipt/receipts/{first['doc_id']}/correct", json={"qty": "4", "reason": "đếm lại"})
    assert res.status_code == 200, res.text
    assert _doc_lines(env, res.json()["data"]["doc_id"]) == [(None, D(4), ["P1", "P2"])]


# ── POST /api/stock/serials/parse ────────────────────────────────────────────────────────────────────

def _serial_row(db, chai, kho, company_id, serial_no, status=1):
    from app.modules.stock.model import StockSerial

    row = StockSerial(product_id=chai.id, product_code=chai.code, serial_no=serial_no, status=status, company_id=company_id,
                      warehouse_id=kho.id, condition=1, owner_type=1, owner_id=0)
    db.add(row)
    db.commit()
    return row


def test_tach_seri_can_quyen_xem_phieu_kho_hoac_ghi_lan_nhan(db, world, client_as):  # noqa: F811
    from test_kho_lo_chon_theo_han_cr810 import _client

    _, chai, _, _ = _world(db, world, client_as)
    payload = {"product_id": chai.id, "text": "A1 A2"}
    assert _client(world, client_as, "a2", {"stock": ("read",)}).post("/api/stock/serials/parse", json=payload).status_code == 403
    for key, grants in (("a3", {"stock_doc": ("read",)}), ("b1", {"goods_receipt": ("write",)})):
        res = _client(world, client_as, key, grants).post("/api/stock/serials/parse", json=payload)
        assert res.status_code == 200, res.text
        assert res.json()["data"]["serial_nos"] == ["A1", "A2"]


def test_tach_seri_bao_trung_va_dai_so_va_loi(db, world, client_as):  # noqa: F811
    _, chai, _, client = _world(db, world, client_as)
    res = client.post("/api/stock/serials/parse", json={"product_id": chai.id, "text": "B1, B2\nB1, C3..C1",
                                                        "range_from": "D08", "range_to": "D10"})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["serial_nos"] == ["B1", "B2", "B1", "D08", "D09", "D10"]
    assert [(x["serial_no"], x["duplicate"]) for x in data["items"][:3]] == [("B1", True), ("B2", False), ("B1", True)]
    assert len(data["errors"]) == 1 and "nhỏ hơn" in data["errors"][0]


def test_tach_seri_chu_qua_200kb_bi_chan(db, world, client_as):  # noqa: F811
    _, chai, _, client = _world(db, world, client_as)
    #  Chữ có dấu: 100.000 ký tự nhưng hơn 200 KB khi mã hóa, máy đếm theo byte.
    res = client.post("/api/stock/serials/parse", json={"product_id": chai.id, "text": "Đ" * 110_000})
    assert res.status_code == 422


def test_tach_seri_cho_biet_cho_dung_khi_co_quyen_xem_ton_trong_pham_vi(db, world, client_as):  # noqa: F811
    from test_kho_lo_chon_theo_han_cr810 import _client

    kho, chai, _, client = _world(db, world, client_as)
    _serial_row(db, chai, kho, world.co["A"], "IN-1")
    _serial_row(db, chai, kho, world.co["B"], "OTHER-1")         # công ty khác: ngoài phạm vi
    _serial_row(db, chai, kho, world.co["A"], "OUT-1", status=2)
    _serial_row(db, chai, kho, world.co["A"], "NOTIN-1", status=3)
    payload = {"product_id": chai.id, "text": "IN-1 OTHER-1 OUT-1 NOTIN-1 NEW-1"}

    items = client.post("/api/stock/serials/parse", json=payload).json()["data"]["items"]
    assert [(x["serial_no"], x["status"], x["location"]) for x in items] == [
        ("IN-1", 1, kho.name), ("OTHER-1", 1, None), ("OUT-1", 2, None), ("NOTIN-1", None, None), ("NEW-1", None, None)]

    #  Không có `stock.read`: vẫn biết trạng thái, không biết chỗ đứng.
    blind = _client(world, client_as, "a2", {"stock_doc": ("read",)})
    items = blind.post("/api/stock/serials/parse", json=payload).json()["data"]["items"]
    assert [(x["status"], x["location"]) for x in items[:2]] == [(1, None), (1, None)]

    #  Không gửi mã hàng: chỉ tách, không tra sổ.
    items = client.post("/api/stock/serials/parse", json={"text": "IN-1"}).json()["data"]["items"]
    assert items == [{"serial_no": "IN-1", "duplicate": False, "location": None, "status": None}]


def test_ten_cho_dung_theo_kho_vat_ly_va_ngan(db):
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.serial_service import location_names

    site = Warehouse(code="VL1", name="Kho Hà Nội", level=1, is_group=True)
    db.add(site)
    db.flush()
    usable = Warehouse(code="VL1-D", name="Hà Nội dùng được", level=2, sub_kind=1, parent_id=site.id)
    defect = Warehouse(code="VL1-L", name="Hàng lỗi", level=2, sub_kind=3, parent_id=site.id)
    alone = Warehouse(code="LE", name="Kho lẻ")
    db.add_all([usable, defect, alone])
    db.commit()
    assert location_names(db, [usable.id, defect.id, alone.id, None]) == {
        usable.id: "Kho Hà Nội", defect.id: "Kho Hà Nội, Hàng lỗi", alone.id: "Kho lẻ"}


def test_ky_tu_an_bi_cat_o_moi_duong_vao():
    """V3: khoảng trắng rộng 0, dấu BOM không thấy bằng mắt; để lại thì MySQL coi hai dạng là một số và đụng khóa duy nhất."""
    from app.modules.stock.serial_service import clean_line_serials, normalize_serial, serial_key, split_text

    assert normalize_serial("\ufeff SN\u200b-1 \u200b") == "SN-1"
    assert serial_key("SN-1\u200b") == serial_key("sn-1")
    assert clean_line_serials(["SN-1", "SN-1\u200b", "\u200b"], "Dòng 1") == ["SN-1"]
    assert split_text("SN-1\u200b, \u200b,SN-2..\u200bSN-3") == (["SN-1", "SN-2", "SN-3"], [])
