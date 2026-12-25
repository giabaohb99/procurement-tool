"""bao-CR-810 — quy đổi đơn vị đợt 2: nhập theo quy cách, số vào kho sửa tay được (doc/erp/kho/plans/261223-quy-doi-don-vi-tinh/
hop-dong-api.md). Số ca trong tên bài là số dòng bảng nghiệm thu mục 6 của plan, *thiếu n* là ca thiếu ở ra-doc-lap.md mục 5.

Mã tồn theo Cái. Thủ kho đếm 10 Thùng, quy cách 24, máy nhân 240; thủ kho sửa tay 238 khi thiếu 2 Cái.
"""
from decimal import Decimal as D

import pytest
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import balance, cancel, make_doc, post, receipt
from nhan_hang_factory import build_stock_env, grant, keeper_env, make_po, make_user, received

SHORT = "Thiếu 2 Cái so với 10 Thùng × 24"


@pytest.fixture
def env(db):
    from app.modules.catalog.model import Unit

    env = build_stock_env(db)
    env.units = {name: Unit(code=code, name=name, category=category, factor_to_base=factor) for code, name, category, factor in (
        ("KG", "Kg", 2, D(1000)), ("GRAM", "Gram", 2, D(1)), ("THUNG", "Thùng", 6, None), ("KIEN", "Kiện", 6, None),
        ("BAO", "Bao", 6, None))}
    db.add_all(env.units.values())
    db.commit()
    env.box = env.units["Thùng"].id
    return env


def _po(env, **over):
    po, item, rows = make_po(env, **over)
    return po, item, rows


def _receive(client, po, item, delivery, qty, warehouse="HL", **body):
    return client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                       json={"po_item_id": item.id, "delivery_id": delivery.id, "warehouse_code": warehouse, "qty": str(qty), **body})


def _boxes(env, stock=None, entry=10, factor="24"):
    """Bộ trường quy cách của hộp Ghi lần nhận: 10 Thùng × 24, `stock` là số sửa tay."""
    body = {"entry_unit_id": env.box, "entry_qty": str(entry), "entry_factor": factor}
    if stock is not None:
        body.update(stock_qty=str(stock), qty_overridden=True)
    return body


def _lines(env, doc_id):
    from app.modules.stock.model import StockDocLine

    env.db.expire_all()
    return env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id).order_by(StockDocLine.line_no, StockDocLine.id).all()


def _detail(client, po):
    res = client.get(f"/api/goods-receipt/purchase-orders/{po.id}")
    assert res.status_code == 200, res.text
    return res.json()["data"]["items"][0]


def _clerk(env):
    user = make_user(env, "lap_phieu")
    grant(env, user, "stock_doc", "all", ("read", "create", "write"))
    return user


def _factors(client, product, unit_id=None):
    res = client.get("/api/stock/pack-factors", params={"product_id": product.id, **({"unit_id": unit_id} if unit_id else {})})
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _box_doc(env, factor="24", qty=None, doc_type=1, reason="NHAP_KHAC", product=None, **line):
    """Phiếu kho lập tay một dòng 10 Thùng × quy cách; `qty` là số sửa tay."""
    body = {"entry_unit_id": env.box, "entry_qty": "10", "entry_factor": factor, **line}
    if product is not None:
        body["product_id"] = product.id
    if qty is not None:
        body.update(qty=str(qty), qty_overridden=True)
    extra = {"source_code": "DMH-MAU"} if reason == "NHAP_MUA" else {}          # Nhập mua bắt buộc chứng từ gốc
    return make_doc(env, doc_type, reason, [body], partner_id=env.supplier.id, **extra)   # quy cách nhớ theo nhà cung cấp (A1 chốt 25/12)


def _q(value):
    return D(str(value))


# ── Hộp Ghi lần nhận ─────────────────────────────────────────────────────────────────────────────────

def test_ca_2_dat_480_cai_nhan_10_thung_quy_cach_24(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, qty=480, deliveries=((480, 0, None),))
    res = _receive(client_as(keeper_env(env)), po, item, d1, 240, **_boxes(env))
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert (_q(data["stock_qty"]), data["stock_unit"]) == (240, "Cái")
    assert received(env, d1) == 240 and balance(env, brand=None)[0] == 240
    (line,) = _lines(env, data["doc_id"])
    assert (_q(line.entry_qty), _q(line.entry_factor), _q(line.pack_qty), line.pack_size) == (10, 24, 10, 24)   # hai ô in máy điền


def test_ca_3_sua_240_thanh_238_va_doc_lai_thieu_2(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, qty=480, deliveries=((480, 0, None),))
    client = client_as(keeper_env(env))
    res = _receive(client, po, item, d1, 238, **_boxes(env, 238))
    assert res.status_code == 200, res.text
    assert received(env, d1) == 238 and balance(env, brand=None)[0] == 238
    (line,) = _lines(env, res.json()["data"]["doc_id"])
    assert (_q(line.entry_qty), _q(line.entry_factor), _q(line.qty)) == (10, 24, 238)
    delivery = _detail(client, po)["deliveries"][0]
    (row,) = delivery["receipts"]
    assert (row["entry_unit_name"], _q(row["entry_qty"]), _q(row["entry_factor"]), row["stock_unit"]) == ("Thùng", 10, 24, "Cái")
    assert (_q(row["pack_expected_qty"]), _q(row["pack_diff_qty"]), row["pack_diff_text"]) == (240, -2, SHORT)
    assert (delivery["stock_unit"], _q(delivery["stock_unit_qty"]), _q(delivery["pack_diff_qty"])) == ("Cái", 238, -2)
    assert delivery["pack_diff_text"] == "Kho thực nhập 238 Cái, thiếu 2"
    viewer = make_user(env, "xem_phieu")
    grant(env, viewer, "stock_doc", "all", ("read",))
    doc = client_as(viewer).get(f"/api/stock/docs/{line.doc_id}").json()["data"]
    got = doc["lines"][0]
    assert (got["qty_overridden"], _q(got["entry_factor"]), _q(got["pack_expected_qty"]), got["pack_diff_text"]) == (True, 24, 240, SHORT)


def test_ca_10_huy_lan_nhan_238_thi_kho_tru_dung_238(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, qty=480, deliveries=((480, 0, None),))
    client = client_as(keeper_env(env))
    doc_id = _receive(client, po, item, d1, 238, **_boxes(env, 238)).json()["data"]["doc_id"]
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/cancel", json={"reason": "nhập nhầm"})
    assert res.status_code == 200, res.text
    assert received(env, d1) == 0 and balance(env, brand=None)[0] == 0


def test_ca_8_dat_20_thung_nhan_10_thung_238_cai(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    client = client_as(keeper_env(env))
    bad = _receive(client, po, item, d1, 238, **_boxes(env, 238))         # qty phải là số theo đơn vị ĐMH: 10 Thùng
    assert bad.status_code == 400 and "tải lại trang" in bad.json()["error"]["message"]
    assert _receive(client, po, item, d1, 10, **_boxes(env, 238)).status_code == 200
    assert received(env, d1) == 10 and balance(env, brand=None)[0] == 238


def test_dat_thung_ma_dem_theo_kien_thi_chan(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    body = {**_boxes(env), "entry_unit_id": env.units["Kiện"].id}
    res = _receive(client_as(keeper_env(env)), po, item, d1, 10, **body)
    assert res.status_code == 400 and "Đơn đặt theo Thùng" in res.json()["error"]["message"]


def test_ca_11_khong_quy_cach_go_tong_2150(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, qty=2000, deliveries=((2000, 0, None),))
    client = client_as(keeper_env(env))
    kien = env.units["Kiện"].id
    body = {"entry_unit_id": kien, "entry_qty": "3", "entry_factor": None}
    assert _receive(client, po, item, d1, 2150, **body).status_code == 400          # không quy cách phải gõ số vào kho
    res = _receive(client, po, item, d1, 2150, **body, stock_qty="2150", qty_overridden=True)
    assert res.status_code == 200, res.text
    assert received(env, d1) == 2150 and balance(env, brand=None)[0] == 2150
    (line,) = _lines(env, res.json()["data"]["doc_id"])
    assert (_q(line.entry_factor), line.pack_qty) == (0, None)                       # Kiện không điền hai ô in
    row = _detail(client, po)["deliveries"][0]["receipts"][0]
    assert (row["entry_factor"], row["pack_diff_text"]) == (None, "")
    assert _factors(client, env.chai, kien)["items"] == []                         # không thêm số nào cho Kiện


def test_thieu_7_dat_500_kg_nhan_20_bao_25_kg(env, client_as):  # noqa: F811
    from app.modules.payable.model import Payable

    env.chai.unit = "Gram"
    po, item, (d1,) = _po(env, unit="Kg", qty=500, price=D("33333.33"), deliveries=((500, 0, None),))
    body = {"entry_unit_id": env.units["Bao"].id, "entry_qty": "20", "entry_factor": "25000"}
    res = _receive(client_as(keeper_env(env)), po, item, d1, 500, **body)
    assert res.status_code == 200, res.text
    env.db.expire_all()
    assert received(env, d1) == 500 and po.status == "received"
    debt = env.db.query(Payable).filter(Payable.source_type == "goods", Payable.ref_id == d1.id).one()
    assert balance(env, brand=None)[:2] == (500_000, D("16666665")) and _q(debt.amount) == D("16666665")


def test_kg_voi_gram_may_tu_dat_quy_cach(env, client_as):  # noqa: F811
    env.chai.unit = "Gram"
    po, item, (d1,) = _po(env, unit="Gram", qty=5000, deliveries=((5000, 0, None),))
    client = client_as(keeper_env(env))
    kg = {"entry_unit_id": env.units["Kg"].id, "entry_qty": "5"}
    assert _receive(client, po, item, d1, 5000, **kg, entry_factor="900").status_code == 400
    assert _receive(client, po, item, d1, 5000, **kg, entry_factor=None).status_code == 200
    assert balance(env, brand=None)[0] == 5000


def test_n14_kho_chua_bat_so_thi_nhap_thang(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, qty=480, warehouse="CU", deliveries=((480, 0, None),))
    client = client_as(keeper_env(env, warehouse=env.kho_cu))
    res = _receive(client, po, item, d1, 240, warehouse="CU", **_boxes(env))
    assert res.status_code == 400 and "Kho chưa bật sổ kho" in res.json()["error"]["message"]
    assert _receive(client, po, item, d1, 240, warehouse="CU").status_code == 200


@pytest.mark.parametrize("body", [{"stock_qty": "5"}, {"qty_overridden": True}, {"entry_qty": "3"},
                                  {"entry_unit_id": 1, "stock_qty": "5", "qty_overridden": False, "entry_qty": None}])
def test_bo_truong_quy_cach_thieu_thi_422(env, client_as, body):  # noqa: F811
    po, item, (d1,) = _po(env, qty=480, deliveries=((480, 0, None),))
    assert _receive(client_as(keeper_env(env)), po, item, d1, 240, **body).status_code == 422


def test_n15_hai_lo_100_va_138_chia_so_thung_dong_cuoi_lay_phan_du(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, qty=480, deliveries=((480, 0, None),))
    lots = [{"lot_no": "L1", "qty": "100"}, {"lot_no": "L2", "qty": "138"}]
    res = _receive(client_as(keeper_env(env)), po, item, d1, 238, **_boxes(env, 238), lots=lots)
    assert res.status_code == 200, res.text
    rows = [(_q(ln.qty), _q(ln.entry_qty)) for ln in _lines(env, res.json()["data"]["doc_id"])]
    assert rows == [(100, D("4.202")), (138, D("5.798"))]
    assert received(env, d1) == 238


# ── Sửa số nhận (N5) ─────────────────────────────────────────────────────────────────────────────────

def _received_238(env, client):
    po, item, (d1,) = _po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    doc_id = _receive(client, po, item, d1, 10, **_boxes(env, 238)).json()["data"]["doc_id"]
    return po, d1, doc_id


def test_thieu_3_hop_ban_cu_sua_10_con_9_theo_ty_le_that(env, client_as):  # noqa: F811
    client = client_as(keeper_env(env))
    po, d1, doc_id = _received_238(env, client)
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct", json={"qty": "9", "reason": "trả lại 1 thùng"})
    assert res.status_code == 200, res.text
    assert received(env, d1) == 9 and balance(env, brand=None)[0] == D("214.2")          # 238 / 10 × 9
    (line,) = _lines(env, res.json()["data"]["doc_id"])
    assert (line.entry_unit_id, _q(line.entry_qty), _q(line.entry_factor)) == (env.box, 9, 24)


def test_n5_sua_so_nhan_gui_lai_bo_quy_cach(env, client_as):  # noqa: F811
    client = client_as(keeper_env(env))
    po, d1, doc_id = _received_238(env, client)
    url = f"/api/goods-receipt/receipts/{doc_id}/correct"
    same = client.post(url, json={"qty": "10", "reason": "x", **_boxes(env, 238)})
    assert same.status_code == 400 and "bằng số đang ghi" in same.json()["error"]["message"]
    res = client.post(url, json={"qty": "10", "reason": "đếm lại", **_boxes(env, 239)})
    assert res.status_code == 200, res.text
    assert received(env, d1) == 10 and balance(env, brand=None)[0] == 239


def test_n5_sua_so_nhan_gui_null_thi_bo_quy_cach(env, client_as):  # noqa: F811
    client = client_as(keeper_env(env))
    po, item, (d1,) = _po(env, qty=480, deliveries=((480, 0, None),))
    doc_id = _receive(client, po, item, d1, 238, **_boxes(env, 238)).json()["data"]["doc_id"]
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct", json={"qty": "236", "reason": "đếm lại", "entry_unit_id": None})
    assert res.status_code == 200, res.text
    (line,) = _lines(env, res.json()["data"]["doc_id"])
    assert (_q(line.qty), line.entry_unit_id) == (236, None) and balance(env, brand=None)[0] == 236


# ── Danh sách quy cách ───────────────────────────────────────────────────────────────────────────────

def test_ca_4_ca_5_ca_6_danh_sach_quy_cach(env, client_as):  # noqa: F811
    client = client_as(_clerk(env))
    first = _factors(client, env.chai, env.box)
    assert first["selected_factor"] is None
    assert [(i["factor"], i["source"]) for i in first["items"]] == [(f, "preset") for f in (20, 30, 40, 50, 100)]
    post(env, _box_doc(env, "24"))
    got = _factors(client, env.chai, env.box)
    assert got["selected_factor"] == 24 and got["items"][0] == {"factor": 24, "source": "product", "used_count": 1}   # ca 4
    post(env, _box_doc(env, "36"))
    other = _factors(client, env.nhan, env.box)                                  # ca 5: mã khác thấy 36
    assert other["selected_factor"] is None
    assert {(i["factor"], i["source"]) for i in other["items"]} >= {(24, "other"), (36, "other")}
    assert _factors(client, env.chai, env.roll.id)["items"] == []                # ca 6
    names = [u["name"] for u in got["units"]]
    assert "Cái" not in names and names.index("Thùng") < names.index("Kg")      # đơn vị tồn bị bỏ, đóng gói trước
    assert next(u for u in got["units"] if u["name"] == "Kg")["auto_factor"] is None   # Cái không đổi ra Kg


def test_quy_cach_goi_y_khong_tinh_nhap_va_phieu_huy(env, client_as):  # noqa: F811
    client = client_as(_clerk(env))
    post(env, _box_doc(env, "24", reason="NHAP_MUA"))                            # tự áp chỉ lấy phiếu nhập mua (rà R5-1)
    _box_doc(env, "50")                                                          # nháp
    cancelled = _box_doc(env, "60")
    post(env, cancelled)
    assert cancel(env, cancelled).posted
    items = {i["factor"] for i in _factors(client, env.chai, env.box)["items"] if i["source"] == "product"}
    assert items == {24}
    po, item, _ = _po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    assert client_as(keeper_env(env)).get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0][
        "unit_plan"]["suggested_factor"] == 24


def test_danh_sach_quy_cach_can_quyen(env, client_as):  # noqa: F811
    nobody = make_user(env, "khong_quyen")
    assert client_as(nobody).get("/api/stock/pack-factors", params={"product_id": env.chai.id}).status_code == 403
    keeper = make_user(env, "chi_nhan_hang")
    grant(env, keeper, "goods_receipt", "own", ("read",))
    assert client_as(keeper).get("/api/stock/pack-factors", params={"product_id": env.chai.id}).status_code == 200
    assert client_as(keeper).get("/api/stock/pack-factors", params={"product_id": 999999}).status_code == 404


# ── Phiếu kho lập tay (N2, N7, N16) ──────────────────────────────────────────────────────────────────

def _update(env, doc, line, **values):
    from app.modules.stock import doc_service
    from app.modules.stock.schema import StockDocUpdate

    row = {"id": line.id, "product_id": line.product_id, "brand_id": line.brand_id, "entry_unit_id": line.entry_unit_id,
           "entry_qty": str(line.entry_qty), "entry_factor": str(line.entry_factor), "qty": str(line.qty), **values}
    data = StockDocUpdate(lines=[row]).model_dump(exclude_unset=True)
    doc_service.update_doc(env.db, doc, data, 101)
    env.db.commit()
    return _lines(env, doc.id)[0]


def test_thieu_4_thieu_5_luu_lai_giu_238_doi_12_thung_ra_288(env):
    doc = _box_doc(env, qty=238)
    (line,) = _lines(env, doc.id)
    assert _q(line.qty) == 238
    line = _update(env, doc, line, qty="240")                                     # bản cũ lưu lại, không cờ: vẫn 238
    assert _q(line.qty) == 238
    line = _update(env, doc, line, entry_qty="12")
    assert _q(line.qty) == 288


def test_thieu_4_sao_chep_phieu_giu_238(env):
    from app.modules.stock import doc_service

    doc = _box_doc(env, qty=238)
    copy = doc_service.copy_doc(env.db, doc, 101)
    env.db.commit()
    (line,) = _lines(env, copy.id)
    assert (_q(line.qty), _q(line.entry_qty), _q(line.entry_factor)) == (238, 10, 24)


def test_dong_khong_quy_cach_phai_co_so_vao_kho(env):
    from fastapi import HTTPException

    with pytest.raises(HTTPException) as err:
        make_doc(env, 1, "NHAP_KHAC", [{"entry_unit_id": env.box, "entry_qty": "3", "entry_factor": None, "qty": "70"}])
    assert "không quy cách thì gõ số vào kho" in err.value.detail
    env.db.rollback()
    doc = make_doc(env, 1, "NHAP_KHAC", [{"entry_unit_id": env.box, "entry_qty": "3", "entry_factor": None, "qty": "70",
                                          "qty_overridden": True}])
    (line,) = _lines(env, doc.id)
    assert (_q(line.qty), _q(line.entry_factor)) == (70, 0)


def test_n7_don_gia_bang_thanh_tien_chia_so_vao_kho(env):
    doc = _box_doc(env, qty=238, entry_unit_cost="240000")
    (line,) = _lines(env, doc.id)
    assert (_q(line.amount), _q(line.unit_cost)) == (2_400_000, D("10084.0336"))
    assert post(env, doc).posted
    assert balance(env)[:2] == (238, 2_400_000)


# ── Xuất 10 Thùng / 238 (N6), trả nhà cung cấp ───────────────────────────────────────────────────────

def test_thieu_6_xuat_10_thung_khi_ton_238(env):
    receipt(env, 238, 1000)
    result = post(env, _box_doc(env, qty=238, doc_type=2, reason="XUAT_KHAC"))
    assert result.posted, [i.message for i in result.errors]
    assert balance(env)[0] == 0


def test_thieu_12_tra_nha_cung_cap_10_thung_khi_ton_238(env, client_as):  # noqa: F811
    client = client_as(keeper_env(env))
    po, d1, doc_id = _received_238(env, client)
    (line,) = _lines(env, doc_id)
    back = make_doc(env, 2, "XUAT_TRA", [{"entry_unit_id": env.box, "entry_qty": "10", "entry_factor": "24", "qty": "238",
                                          "qty_overridden": True, "brand_id": None, "source_line_id": d1.id, "ref_line_id": line.id}],
                    source_type=1, source_id=po.id, source_code=po.code, partner_id=env.supplier.id)
    result = post(env, back)
    assert result.posted, [i.message for i in result.errors]
    assert balance(env, brand=None)[0] == 0 and received(env, d1) == 0


def test_n6_thuc_xuat_dong_sua_tay_theo_don_vi_ton(env):
    from app.modules.stock import posting_service

    receipt(env, 238, 1000)
    doc = _box_doc(env, qty=238, doc_type=2, reason="XUAT_KHAC")
    (line,) = _lines(env, doc.id)
    bad = posting_service.post_stock_doc(env.db, doc.id, 102, acknowledged=True, actual_qty={line.id: (None, D(9))})
    assert not bad.posted and "số vào kho đã sửa tay" in bad.errors[0].message
    env.db.rollback()
    ok = posting_service.post_stock_doc(env.db, doc.id, 102, acknowledged=True, actual_qty={line.id: (D(214), None)})
    assert ok.posted, [i.message for i in ok.errors]
    env.db.commit()
    assert balance(env)[0] == 24


# ── Bản in, KB12, sửa giá đơn ────────────────────────────────────────────────────────────────────────

def test_ban_in_co_so_thung_va_cau_thieu_sau_ghi_chu(env):
    from app.modules.stock import print_service

    doc = _box_doc(env, qty=238, note="hàng móp")
    assert post(env, doc).posted                                                  # phiếu nháp in cột thực để trống
    data = print_service.build_print(env.db, doc, None, False, value_allowed=False)
    line = data["sheets"][0]["lines"][0]
    assert (_q(line["entry_qty"]), line["entry_unit_name"], _q(line["pack_qty"]), _q(line["qty"])) == (10, "Thùng", 10, 238)
    assert line["note"] == f"hàng móp; {SHORT}"


def test_ban_in_ghi_quy_cach_ca_khi_du_so(env):
    """Rà N24: nhận đủ 10 Thùng × 24 = 240 thì cột Ghi chú vẫn ghi quy cách, không để trống."""
    from app.modules.stock import print_service

    doc = _box_doc(env, qty=240)
    assert post(env, doc).posted
    line = print_service.build_print(env.db, doc, None, False, value_allowed=False)["sheets"][0]["lines"][0]
    assert line["note"] == "10 Thùng × 24"


def test_thieu_11_kb12_khong_bao_lech_gia(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, unit="Thùng", qty=20, price=240_000, deliveries=((20, 0, None),))
    assert _receive(client_as(keeper_env(env)), po, item, d1, 10, **_boxes(env, 238)).status_code == 200
    viewer = make_user(env, "xem_ton")
    for entity in ("stock", "stock_value", "purchase_order", "payment_request"):
        grant(env, viewer, entity, "all", ("read",))
    rows = client_as(viewer).get("/api/stock/reports/KB12").json()["data"]["items"]
    assert [r for r in rows if r["po_code"] == po.code] == []
    assert balance(env, brand=None)[:2] == (238, 2_400_000)                       # 10 Thùng × 240.000, không phải 238 × 10.000


def test_thieu_13_sua_gia_don_sau_khi_nhan_238(env, client_as):  # noqa: F811
    from app.modules.stock import po_receipt_sync

    po, item, (d1,) = _po(env, unit="Thùng", qty=20, price=240_000, deliveries=((20, 0, None),))
    assert _receive(client_as(keeper_env(env)), po, item, d1, 10, **_boxes(env, 238)).status_code == 200
    item.price = 250_000
    env.db.commit()
    assert po_receipt_sync.sync_po(env.db, po.id, 7) == []
    env.db.commit()
    assert balance(env, brand=None)[:2] == (238, 2_500_000)


def test_n5_sua_so_nhan_nhieu_lo_theo_quy_cach_don_theo_don_vi_ton(env, client_as):  # noqa: F811
    """Hộp Sửa số nhận của Agent 2 (1ebed4e0f): đơn Cái, đếm 10 Thùng × 24, hai lô; gửi bộ quy cách cũ, stock_qty bằng tổng lô,
    lots[].qty theo Cái, không gửi qty."""
    po, item, (d1,) = _po(env, qty=480, deliveries=((480, 0, None),))
    client = client_as(keeper_env(env))
    doc_id = _receive(client, po, item, d1, 238, **_boxes(env, 238), lots=[{"lot_no": "L1", "qty": "100"},
                                                                          {"lot_no": "L2", "qty": "138"}]).json()["data"]["doc_id"]
    ids = [ln.id for ln in _lines(env, doc_id)]
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct",
                      json={"reason": "đếm lại", **_boxes(env, 230), "lots": [{"line_id": ids[0], "qty": "100"},
                                                                             {"line_id": ids[1], "qty": "130"}]})
    assert res.status_code == 200, res.text
    assert received(env, d1) == 230 and _total(env) == 230
    rows = [(_q(ln.qty), _q(ln.entry_qty), ln.entry_unit_id) for ln in _lines(env, res.json()["data"]["doc_id"])]
    assert rows == [(100, D("4.348"), env.box), (130, D("5.652"), env.box)]
    bad = client.post(f"/api/goods-receipt/receipts/{res.json()['data']['doc_id']}/correct",
                      json={"reason": "x", **_boxes(env, 999), "lots": [{"line_id": ln.id, "qty": "100"}
                                                                       for ln in _lines(env, res.json()["data"]["doc_id"])]})
    assert bad.status_code == 400 and "không khớp tổng các lô" in bad.json()["error"]["message"]


def test_n2_1_sua_so_nhan_nhieu_lo_don_thung_hop_ban_cu_bi_chan(env, client_as):  # noqa: F811
    """Biên bản rà lượt 2 N2-1: đơn Thùng, hai lô 100 và 138 Cái của 10 Thùng. Hộp bản cũ không gửi entry_unit_id, gõ số Thùng từng lô
    (4,798) thì đơn và kho ra số lẻ: chặn, báo tải lại trang; phiếu cũ còn nguyên."""
    po, item, (d1,) = _po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    client = client_as(keeper_env(env))
    doc_id = _receive(client, po, item, d1, 10, **_boxes(env, 238), lots=[{"lot_no": "L1", "qty": "100"},
                                                                         {"lot_no": "L2", "qty": "138"}]).json()["data"]["doc_id"]
    first, second = _lines(env, doc_id)
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct",
                      json={"reason": "đếm lại", "lots": [{"line_id": second.id, "qty": "4.798"}]})
    assert res.status_code == 400 and "tải lại trang" in res.json()["error"]["message"]
    assert received(env, d1) == 10 and _total(env) == 238


def test_n2_1_sua_so_nhan_nhieu_lo_don_thung_theo_don_vi_ton(env, client_as):  # noqa: F811
    """Hộp mới: lô theo Cái, ô số Thùng sửa được. Đếm lại lô 2 còn 130 Cái, trả 1 thùng: đơn 9 Thùng nguyên, kho 230 Cái."""
    po, item, (d1,) = _po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    client = client_as(keeper_env(env))
    doc_id = _receive(client, po, item, d1, 10, **_boxes(env, 238), lots=[{"lot_no": "L1", "qty": "100"},
                                                                         {"lot_no": "L2", "qty": "138"}]).json()["data"]["doc_id"]
    first, second = _lines(env, doc_id)
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct",
                      json={"reason": "đếm lại", **_boxes(env, 230, entry=9),
                            "lots": [{"line_id": first.id, "qty": "100"}, {"line_id": second.id, "qty": "130"}]})
    assert res.status_code == 200, res.text
    assert received(env, d1) == 9 and _total(env) == 230
    assert [_q(ln.entry_qty) for ln in _lines(env, res.json()["data"]["doc_id"])] == [D("3.913"), D("5.087")]
    (row,) = [r for r in _detail(client, po)["deliveries"][0]["receipts"] if r["status"] == 2]
    assert [(lot["qty"], lot["stock_qty"]) for lot in row["lots"]] == [(3.913, 100.0), (5.087, 130.0)]   # lô theo đơn vị tồn


def test_n2_1_sua_so_thung_khong_doi_lo_gui_lots_rong(env, client_as):  # noqa: F811
    """Hộp của Agent 2 (f171688e1): chỉ đổi số kiện, không đổi lô thì gửi lots rỗng kèm bộ quy cách; lô giữ số cũ."""
    po, item, (d1,) = _po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    client = client_as(keeper_env(env))
    doc_id = _receive(client, po, item, d1, 10, **_boxes(env, 238), lots=[{"lot_no": "L1", "qty": "100"},
                                                                         {"lot_no": "L2", "qty": "138"}]).json()["data"]["doc_id"]
    res = client.post(f"/api/goods-receipt/receipts/{doc_id}/correct",
                      json={"reason": "đếm lại thùng", **_boxes(env, 238, entry=11), "lots": []})
    assert res.status_code == 200, res.text
    assert received(env, d1) == 11 and _total(env) == 238
    assert [_q(ln.qty) for ln in _lines(env, res.json()["data"]["doc_id"])] == [100, 138]


def _total(env):
    """Tồn của mã cộng mọi lô (`balance` chỉ đọc dòng tồn không lô)."""
    from sqlalchemy import func

    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    return D(str(env.db.query(func.sum(StockBalance.qty)).filter(StockBalance.product_id == env.chai.id).scalar() or 0))
