"""bao-CR-810 — quy đổi đơn vị khi nhận hàng, đợt 1 (doc/erp/kho/plans/261223-quy-doi-don-vi-tinh/plan.md).

Số nhận của lần giao luôn theo đơn vị DÒNG ĐƠN; đơn vị vận chuyển (Kiện, Chuyến) chỉ để tính cước và đối chiếu. Kg với Gram, Lít với ML
tự đổi theo hệ số chung. Số ca trong tên bài là số dòng của bảng nghiệm thu mục 6, *thiếu n* là ca thiếu ở ra-doc-lap.md mục 5.
"""
from decimal import Decimal as D

import pytest
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import balance, days_ago, make_doc, post, receipt, today
from nhan_hang_factory import build_stock_env, grant, keeper_env, make_po, make_user, received

ACTOR = 7
RELOAD = "tải lại trang"


@pytest.fixture
def env(db):
    from app.modules.catalog.model import Unit

    env = build_stock_env(db)
    env.units = {name: Unit(code=code, name=name, category=category, factor_to_base=factor) for code, name, category, factor in (
        ("KG", "Kg", 2, D(1000)), ("GRAM", "Gram", 2, D(1)), ("LIT", "Lít", 3, D(1000)), ("ML", "ML", 3, D(1)),
        ("THUNG", "Thùng", 6, None), ("KIEN", "Kiện", 6, None), ("BAO", "Bao", 6, None))}
    db.add_all(env.units.values())
    db.commit()
    return env


def _po(env, *, ship_unit="", **over):
    """ĐMH một dòng; `ship_unit` ghi cho mọi lần giao."""
    po, item, rows = make_po(env, **over)
    for d in rows:
        d.ship_unit = ship_unit
    item.qty_received = sum(D(str(d.received_qty)) for d in rows)
    item.qty_remaining = D(str(item.qty_order)) - item.qty_received
    env.db.commit()
    return po, item, rows


def _receive(client, po, item, delivery, qty, **body):
    return client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                       json={"po_item_id": item.id, "delivery_id": delivery.id, "warehouse_code": "HL", "qty": str(qty), **body})


def _detail(client, po):
    res = client.get(f"/api/goods-receipt/purchase-orders/{po.id}")
    assert res.status_code == 200, res.text
    return res.json()["data"]["items"][0]


def _purchasing_sets(env, po, delivery, qty):
    """Thu mua gõ số đã nhận trên đơn rồi máy đồng bộ sang sổ kho. Trả các câu lỗi."""
    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock import po_receipt_sync, receipt_delta

    env.db.commit()
    before = receipt_delta.snapshot(env.db, po)
    env.db.query(PODelivery).filter(PODelivery.id == delivery.id).one().received_qty = qty
    env.db.flush()
    receipt_delta.capture(env.db, po, before, ACTOR, ReceiptDeltaCause.PO_SAVE)
    env.db.commit()
    return po_receipt_sync.sync_po(env.db, po.id, ACTOR)


def _receipt_lines(env, po):
    from app.modules.stock.model import StockDoc, StockDocLine

    env.db.expire_all()
    return (env.db.query(StockDocLine).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDoc.source_id == po.id, StockDoc.doc_type == 1, StockDoc.reverses_doc_id.is_(None))
            .order_by(StockDocLine.id).all())


def _stock_viewer(env):
    user = make_user(env, "xem_ton")
    for entity in ("stock", "stock_value", "purchase_order", "payment_request"):
        grant(env, user, entity, "all", ("read",))
    return user


def _tree(env):
    """Kho tổng gốc + HL, BS là kho con Dùng được của hai kho vật lý HLVL, BSVL."""
    from app.modules.catalog.model import Warehouse

    total = Warehouse(code="KHO-TONG", name="Kho tổng", level=0, sub_kind=0, is_group=True, is_active=True)
    sites = [Warehouse(code=code, name=code, level=1, sub_kind=0, is_group=True, is_active=True, warehouse_type=1)
             for code in ("HLVL", "BSVL")]
    env.db.add_all([total, *sites])
    env.db.flush()
    for site, sub in zip(sites, (env.kho, env.kho_2)):
        site.parent_id, sub.parent_id, sub.level, sub.sub_kind = total.id, site.id, 2, 1
    env.db.commit()
    return total, *sites


def _item(client, code, **params):
    res = client.get(f"/api/stock/items/{code}", params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _qty(value):
    return D(str(value))


# ── N1, N13: đơn vị vận chuyển chỉ để xem ────────────────────────────────────────────────────────────

def test_ca_7_lan_giao_ghi_kien_thi_nhan_theo_cai(env, client_as):  # noqa: F811
    po, item, (d1,) = _po(env, qty=300, deliveries=((3, 0, None),), ship_unit="Kiện")
    client = client_as(keeper_env(env))
    row = _detail(client, po)["deliveries"][0]
    assert (row["po_unit"], row["ship_qty"], row["ship_unit"]) == ("Cái", 3, "Kiện")
    assert row["unit_plan"]["needs_factor"] is False
    assert row["remaining_qty"] == 300                              # điền sẵn phần còn lại của dòng
    assert _receive(client, po, item, d1, 300).status_code == 200
    env.db.expire_all()
    assert received(env, d1) == 300 and po.status == "received" and item.line_status == "full" and d1.status == "received"
    assert balance(env, brand=None)[:2] == (300, 300_000)           # giá trị tồn khớp công nợ 300 × 1.000


def test_lan_giao_cung_don_vi_van_dien_so_cua_lan_giao(env, client_as):  # noqa: F811
    """N13: lần giao gửi 500 trên dòng 2.000 Cái vẫn điền 500, không thành 2.000."""
    po, _, _ = _po(env, qty=2000, deliveries=((500, 0, None), (1500, 200, None)), ship_unit="cái ")
    rows = _detail(client_as(keeper_env(env)), po)["deliveries"]
    assert [d["remaining_qty"] for d in rows] == [500, 1300]


def test_thieu_1_thu_mua_go_300_tren_lan_giao_ghi_kien_thi_kho_cong_300(env):
    """Mã này từng nhập theo Kiện hệ số 100: trước đây máy lấy 300 × 100 = 30.000."""
    receipt(env, 0, line={"entry_unit_id": env.units["Kiện"].id, "entry_qty": "1", "entry_factor": "100"})
    po, _, (d1,) = _po(env, qty=300, deliveries=((3, 0, None),), ship_unit="Kiện")
    assert _purchasing_sets(env, po, d1, 300) == []
    assert balance(env, brand=None)[0] == 300
    assert _purchasing_sets(env, po, d1, 0) == []
    assert balance(env, brand=None)[0] == 0


def test_o_chon_theo_dmh_cua_phieu_kho_cung_theo_don_vi_dong(env, client_as):  # noqa: F811
    _po(env, qty=300, deliveries=((3, 0, None),), ship_unit="Kiện")
    clerk = make_user(env, "kho_lap_phieu")
    grant(env, clerk, "stock_doc", "all", ("read", "create"))
    res = client_as(clerk).get("/api/stock/po-lines", params={"company_id": env.company.id})
    row = res.json()["data"]["items"][0]["deliveries"][0]
    assert (row["po_unit"], row["ship_unit"], row["remaining_qty"]) == ("Cái", "Kiện", 300)


@pytest.mark.parametrize(("ship_unit", "ship", "got", "expected"), [
    ("Kiện", 12, 5, "short"),          # trước đây so 5 với 12
    ("Kiện", 3, 5, "short"),           # trước đây 5 > 3 nên ra Đã nhận dù dòng mới có 5 trên 300
    ("Kiện", 3, 300, "received"),
    ("Kiện", 3, 0, "pending"),
    ("", 100, 60, "short"),
    ("", 100, 100, "received"),
])
def test_trang_thai_lan_giao_khong_so_kien_voi_cai(env, ship_unit, ship, got, expected):
    from app.modules.purchase_order.delivery_service import recompute_effects

    po, _, (d1,) = _po(env, qty=300, deliveries=((ship, got, None),), ship_unit=ship_unit)
    recompute_effects(env.db, po, ACTOR)
    assert d1.status == expected


def test_tro_ly_ghep_lan_giao_chi_khi_cung_don_vi():
    from app.modules.assistant.tools.po_receipt_tool import _pending_match

    def line(ship_unit):
        return {"unit": "Cái", "deliveries": [{"delivery_id": 1, "ship_qty": 12, "ship_unit": ship_unit, "received_qty": 0}]}

    assert _pending_match(line("Kiện"), 12, set()) is None          # 12 Kiện không phải 12 Cái
    assert _pending_match(line(""), 12, set())["delivery_id"] == 1
    assert _pending_match(line("cái"), 12, set())["delivery_id"] == 1


# ── N10: hộp mở từ trước bản mới ─────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("warehouse", ["HL", "CU"])
def test_hop_ban_cu_gui_he_so_thua_thi_bao_tai_lai_trang(env, client_as, warehouse):  # noqa: F811
    from app.modules.stock.model import StockDoc

    po, item, (d1,) = _po(env, qty=300, warehouse=warehouse, deliveries=((3, 0, None),), ship_unit="Kiện")
    keeper = keeper_env(env, warehouse=env.kho if warehouse == "HL" else env.kho_cu)
    res = _receive(client_as(keeper), po, item, d1, 3, entry_factor="100", warehouse_code=warehouse)
    assert res.status_code == 400 and RELOAD in res.json()["error"]["message"].lower()
    assert received(env, d1) == 0 and env.db.query(StockDoc).count() == 0


def test_hop_ban_cu_gui_dung_he_so_chung_thi_van_ghi_duoc(env, client_as):  # noqa: F811
    env.chai.unit = "Gram"
    po, item, (d1,) = _po(env, unit="Kg", qty=5, deliveries=((5, 0, None),))
    client = client_as(keeper_env(env))
    assert _receive(client, po, item, d1, 5, entry_factor="950").status_code == 400
    assert _receive(client, po, item, d1, 5, entry_factor="1000").status_code == 200
    assert balance(env, brand=None)[0] == 5000


# ── N7: Kg với Gram, Lít với ML ──────────────────────────────────────────────────────────────────────

def test_ca_1_dat_5_kg_ton_theo_gram(env, client_as):  # noqa: F811
    _tree(env)
    env.chai.unit = "Gram"
    po, item, (d1,) = _po(env, unit="Kg", qty=5, price=12_345, deliveries=((5, 0, None),))
    viewer = _stock_viewer(env)
    kpi = _item(client_as(viewer), env.chai.code)
    assert _qty(kpi["kpi"]["incoming_qty"]) == 5000 and kpi["kpi"]["incoming_unconverted"] == []
    (order,) = kpi["purchase_orders"]
    assert (order["unit_name"], _qty(order["remaining_qty"]), _qty(order["remaining_stock_qty"])) == ("Kg", 5, 5000)
    client = client_as(keeper_env(env))
    plan = _detail(client, po)["unit_plan"]
    assert plan["needs_factor"] is False and plan["auto_factor"] == 1000
    assert _receive(client, po, item, d1, 5).status_code == 200      # không hỏi hệ số
    assert received(env, d1) == 5
    assert balance(env, brand=None)[:2] == (5000, D("61725"))        # 5 × 12.345, giữ đúng thành tiền


@pytest.mark.parametrize(("unit", "stock", "qty", "expected"), [("Lít", "ML", 2, 2000), ("Gram", "Kg", 2500, D("2.5"))])
def test_cac_don_vi_do_luong_khac_cung_tu_doi(env, client_as, unit, stock, qty, expected):  # noqa: F811
    env.chai.unit = stock
    po, item, (d1,) = _po(env, unit=unit, qty=qty, deliveries=((qty, 0, None),))
    assert _receive(client_as(keeper_env(env)), po, item, d1, qty).status_code == 200
    assert balance(env, brand=None)[0] == expected and received(env, d1) == qty


def test_thieu_7_dat_500_kg_thi_don_du_kho_500000_gram_tien_khop_cong_no(env, client_as):  # noqa: F811
    from app.modules.payable.model import Payable

    env.chai.unit = "Gram"
    po, item, (d1,) = _po(env, unit="Kg", qty=500, price=D("33333.33"), deliveries=((1, 0, None),), ship_unit="Chuyến")
    assert _receive(client_as(keeper_env(env)), po, item, d1, 500).status_code == 200
    env.db.expire_all()
    assert po.status == "received"
    debt = env.db.query(Payable).filter(Payable.source_type == "goods", Payable.ref_id == d1.id).one()
    assert balance(env, brand=None)[:2] == (500_000, D("16666665"))
    assert _qty(debt.amount) == D("16666665")


def test_thu_mua_go_so_kg_thi_phieu_tu_sinh_vao_gram(env):
    env.chai.unit = "Gram"
    po, _, (d1,) = _po(env, unit="Kg", qty=5, deliveries=((5, 0, None),))
    assert _purchasing_sets(env, po, d1, 5) == []
    assert balance(env, brand=None)[0] == 5000


@pytest.mark.parametrize("line", [
    {"qty": "50000"},                                               # gõ thẳng theo Gram
    {"qty": "50000", "entry_qty": "2", "entry_factor": "25000"},    # gõ theo Bao: đơn vị thứ ba
])
def test_phieu_kho_khong_go_theo_kg_van_cong_kg_ve_don_va_co_gia(env, line):
    env.chai.unit = "Gram"
    po, _, (d1,) = _po(env, unit="Kg", qty=50, price=20_000, deliveries=((50, 0, None),))
    if "entry_qty" in line:
        line = {**line, "entry_unit_id": env.units["Bao"].id}
    doc = make_doc(env, 1, "NHAP_MUA", [{**line, "source_line_id": d1.id}], source_type=1, source_id=po.id, source_code=po.code)
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    assert received(env, d1) == 50
    assert balance(env)[:2] == (50_000, 1_000_000)


# ── N4: Thu mua giảm số nhận ─────────────────────────────────────────────────────────────────────────

def _boxes_with_238(env):
    """Đơn 20 Thùng, kho vào 10 Thùng quy cách 24 nhưng thực đếm 238 (đợt 2 cho gõ; ở đây sửa thẳng dòng nháp), rồi mã có hệ số mới 36."""
    po, _, (d1,) = _po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    box = {"entry_unit_id": env.units["Thùng"].id}
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "240", "entry_qty": "10", "entry_factor": "24", "source_line_id": d1.id, "brand_id": None,
                                         **box}], source_type=1, source_id=po.id, source_code=po.code)
    _receipt_lines(env, po)[0].qty = 238
    env.db.commit()
    assert post(env, doc).posted and received(env, d1) == 10
    receipt(env, 0, line={**box, "entry_qty": "1", "entry_factor": "36"})
    return po, d1


def test_n4_giam_ve_0_thi_tru_het_dung_so_da_vao(env):
    po, d1 = _boxes_with_238(env)
    assert balance(env, brand=None)[0] == 238
    assert _purchasing_sets(env, po, d1, 0) == []
    assert balance(env, brand=None)[0] == 0


def test_n4_giam_mot_phan_thi_theo_ty_le_cua_lan_giao_roi_ve_0_van_het(env):
    po, d1 = _boxes_with_238(env)
    assert _purchasing_sets(env, po, d1, 5) == []
    assert balance(env, brand=None)[0] == 119                       # 5 × 23,8, không phải 5 × 36
    assert _purchasing_sets(env, po, d1, 0) == []
    assert balance(env, brand=None)[0] == 0


def test_n4_phieu_tu_sinh_nhap_lai_dung_he_so_cua_phieu_vua_huy(env):
    receipt(env, 0, line={"entry_unit_id": env.units["Thùng"].id, "entry_qty": "1", "entry_factor": "24"}, partner_id=env.supplier.id,
            reason="NHAP_MUA", source_code="DMH-MAU")
    po, _, (d1,) = _po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    assert _purchasing_sets(env, po, d1, 10) == []
    assert balance(env, brand=None)[0] == 240
    receipt(env, 0, line={"entry_unit_id": env.units["Thùng"].id, "entry_qty": "1", "entry_factor": "36"}, partner_id=env.supplier.id,
            reason="NHAP_MUA", source_code="DMH-MAU")
    assert _purchasing_sets(env, po, d1, 8) == []
    assert balance(env, brand=None)[0] == 192                       # 8 × 24, không phải 8 × 36


# ── N8, N9 ───────────────────────────────────────────────────────────────────────────────────────────

def test_thieu_9_ma_chua_co_don_vi_thi_lay_don_vi_dong_khong_lay_kien(env, client_as):  # noqa: F811
    env.nhan.unit = ""
    po, item, (d1,) = _po(env, product=env.nhan, qty=300, deliveries=((3, 0, None),), ship_unit="Kiện")
    assert _receive(client_as(keeper_env(env)), po, item, d1, 300).status_code == 200
    env.db.expire_all()
    assert env.nhan.unit == "Cái"


def test_thieu_11_kb12_khong_bao_lech_gia_van_bat_lech_that(env, client_as):  # noqa: F811
    env.chai.unit = "Gram"
    receipt(env, 1, 1, reason="NHAP_DAU", doc_date=days_ago(30))
    client = client_as(keeper_env(env))
    ok, item, (d1,) = _po(env, unit="Kg", qty=5, price=200_000, warehouse="HL", deliveries=((5, 0, "HL"),))
    assert _receive(client, ok, item, d1, 5).status_code == 200
    bad, item2, (d2,) = _po(env, unit="Kg", qty=9, price=200_000, warehouse="HL", deliveries=((9, 0, "HL"),))
    assert _receive(client, bad, item2, d2, 4).status_code == 200
    d2.received_qty = 9                                             # sửa thẳng: đơn 9, kho 4
    d2.received_date = today().isoformat()
    item2.price = 210_000
    env.db.commit()
    rows = client_as(_stock_viewer(env)).get("/api/stock/reports/KB12").json()["data"]["items"]
    assert {r["po_code"] for r in rows} == {bad.code}
    got = {r["gap_label"]: (_qty(r["received_qty"]), _qty(r["stocked_qty"]), r["unit_name"], _qty(r["po_price"]), _qty(r["doc_price"]))
           for r in rows}
    assert got == {label: (9, 4, "Kg", 210_000, 200_000) for label in ("Số lượng khác", "Giá khác")}


# ── N11: đang về và Cần đặt thêm ─────────────────────────────────────────────────────────────────────

def test_ca_9_dat_theo_thung_chua_tung_nhan_thi_ghi_rieng(env, client_as):  # noqa: F811
    from app.modules.stock.model import StockLevel

    total, site, _ = _tree(env)
    for wid in (total.id, site.id):
        env.db.add(StockLevel(warehouse_id=wid, product_id=env.chai.id, min_qty=300))
    _po(env, qty=100, deliveries=((100, 0, None),))
    po, item, (d1,) = _po(env, unit="Thùng", qty=10, deliveries=((10, 0, None),))
    client = client_as(_stock_viewer(env))
    boxes = [{"unit_name": "Thùng", "qty": 10}]

    def check(incoming, reorder, other):
        rows = {"tong": client.get("/api/stock/total-matrix", params={"incoming": 1}).json()["data"]["items"][0],
                "kho": client.get(f"/api/stock/sites/{site.id}/matrix", params={"incoming": 1}).json()["data"]["items"][0],
                "tra": client.get("/api/stock/lookup", params={"mode": "item"}).json()["data"]["items"][0],
                "the": _item(client, env.chai.code)["kpi"], "the_kho": _item(client, env.chai.code, site_id=site.id)["kpi"]}
        for name, row in rows.items():
            assert _qty(row["incoming_qty"]) == incoming, name
            assert [{**u, "qty": _qty(u["qty"])} for u in row["incoming_unconverted"]] == other, name
        assert {_qty(rows[k]["reorder_qty"]) for k in ("tong", "tra", "the", "the_kho")} == {reorder}
        for r in client.get("/api/stock/reports/KB06", params={"only_need": 0}).json()["data"]["items"]:
            assert (_qty(r["incoming_qty"]), _qty(r["reorder_qty"])) == (incoming, reorder)
            assert (r.get("incoming_unconverted") or "") == ("10 Thùng" if other else "")

    check(100, 200, boxes)
    order = _item(client, env.chai.code)["purchase_orders"][0]
    assert (order["unit_name"], _qty(order["remaining_qty"]), order["remaining_stock_qty"]) == ("Thùng", 10, None)
    #  Nhận 4 Thùng quy cách 24: 6 Thùng còn lại đổi được thành 144; mức 300 trừ 96 đang có, trừ 244 đang về là đủ.
    keeper = keeper_env(env)
    res = _receive(client_as(keeper), po, item, d1, 4, entry_factor="24")
    assert res.status_code == 200, res.text
    client = client_as(_find_user(env, "xem_ton"))
    check(244, 0, [])


def _find_user(env, email):
    from app.modules.user.model import User

    return env.db.query(User).filter(User.email == email).one()


def test_ma_chi_co_dmh_chua_quy_doi_van_hien_o_ton_kho_tong(env, client_as):  # noqa: F811
    _tree(env)
    _po(env, product=env.nhan, unit="Thùng", qty=10, deliveries=((10, 0, None),))
    rows = client_as(_stock_viewer(env)).get("/api/stock/total-matrix").json()["data"]["items"]
    assert [(r["product_code"], _qty(r["incoming_qty"])) for r in rows] == [(env.nhan.code, 0)]


def test_ca_12_lan_giao_12_kien_ve_kho_b_thi_ca_dong_ve_kho_b(env, client_as):  # noqa: F811
    _, a, b = _tree(env)
    po, item, (d1,) = _po(env, qty=2000, deliveries=((12, 0, "BS"),), ship_unit="Kiện")
    client = client_as(_stock_viewer(env))

    def split():
        return [_qty(_item(client, env.chai.code, site_id=s.id)["kpi"]["incoming_qty"]) for s in (a, b)]

    assert split() == [0, 2000]
    #  Mới nhận 5 Cái: 1.995 còn lại vẫn của lần giao đó, không nhảy về kho A.
    d1.received_qty, item.qty_received, item.qty_remaining = 5, 5, 1995
    env.db.commit()
    assert split() == [0, 1995]


@pytest.mark.parametrize(("remaining", "deliveries", "expected"), [
    (2000, [("B", None, 0)], {"b": 2000}),
    (2000, [("", 500, 0), ("B", None, 0)], {"a": 500, "b": 1500}),          # lần giao tính được trừ trước
    (2000, [("B", None, 0), ("C", None, 0)], {"b": 2000}),                  # nhiều lần: lần đầu tiên chưa nhận gì
    (900, [("B", None, 1100), ("C", None, 0)], {"c": 900}),
    (900, [("B", None, 600), ("C", None, 500)], {"c": 900}),                # lần nào cũng nhận rồi: lần cuối cùng
    (0, [("B", None, 0)], {}),
])
def test_chia_con_ve_khi_lan_giao_khac_don_vi_dong(remaining, deliveries, expected):
    from app.modules.stock.incoming_split import split_remaining

    parts = split_remaining(D(remaining), "A", [(c, None if s is None else D(s), D(r)) for c, s, r in deliveries])
    assert parts == expected


# ── N12: hẹn giao, lọc trễ hẹn ───────────────────────────────────────────────────────────────────────

def test_hen_giao_cua_lan_giao_ghi_kien_theo_phan_con_lai_cua_dong(env, client_as):  # noqa: F811
    day = days_ago(3).isoformat()

    def order(qty, *rows):
        po, item, ds = _po(env, qty=qty, deliveries=tuple((ship, got, None) for ship, got in rows), ship_unit="Kiện")
        for i, d in enumerate(ds):
            d.promised_date = days_ago(3 - i).isoformat()
        env.db.commit()
        return po

    late = order(300, (3, 5))                   # mới 5 trên 300 Cái: vẫn trễ (trước đây 5 > 3 nên coi là đủ)
    done = order(300, (1000, 300))              # dòng đủ: hết trễ dù 300 < 1.000 Kiện
    second = order(300, (3, 100), (3, 0))       # lần 1 đã nhận, lần 2 chưa: hẹn của lần 2
    client = client_as(keeper_env(env))
    rows = {r["id"]: r["next_promised_date"] for r in client.get("/api/goods-receipt/purchase-orders").json()["data"]["items"]}
    assert rows == {late.id: day, done.id: "", second.id: days_ago(2).isoformat()}

    def ids(**params):
        return [r["id"] for r in client.get("/api/goods-receipt/purchase-orders", params=params).json()["data"]["items"]]

    assert set(ids(promised_to=days_ago(1).isoformat())) == {late.id, second.id}
    assert ids(promised_to=day) == [late.id]
    assert ids(sort_by="next_promised_date", sort_dir="asc") == [late.id, second.id, done.id]


# ── Sửa số nhận của phiếu cũ ghi theo Kiện ───────────────────────────────────────────────────────────

def test_sua_so_nhan_cua_phieu_cu_ghi_kien_khong_mang_he_so_cu(env, client_as):  # noqa: F811
    """Phiếu lập trước bản sửa: 3 Kiện × 100, dòng đơn 300 Cái. Sửa số nhận theo Cái, không gửi lại hệ số Kiện (nếu gửi thì bị chặn
    SAU khi đã hủy phiếu cũ)."""
    po, _, (d1,) = _po(env, qty=300, deliveries=((3, 0, None),), ship_unit="Kiện")
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "300", "entry_unit_id": env.units["Kiện"].id, "entry_qty": "3", "entry_factor": "100",
                                         "source_line_id": d1.id}], source_type=1, source_id=po.id, source_code=po.code)
    assert post(env, doc).posted
    res = client_as(keeper_env(env)).post(f"/api/goods-receipt/receipts/{doc.id}/correct", json={"qty": "290", "reason": "đếm lại"})
    assert res.status_code == 200, res.text
    assert received(env, d1) == 290
    line = _receipt_lines(env, po)[-1]
    assert (D(line.qty), line.entry_unit_id) == (290, None)


# ── Script dò dữ liệu ────────────────────────────────────────────────────────────────────────────────

def test_script_do_du_lieu_chi_doc(env):
    import importlib.util
    from pathlib import Path

    from app.core.audit import record

    backend = next(p for p in (Path(__file__).resolve().parents[2] / "backend", Path("/app")) if (p / "app").exists())   # repo hoặc container
    path = backend / "scripts/list_receipts_in_ship_unit.py"
    spec = importlib.util.spec_from_file_location("list_receipts_in_ship_unit", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    po, _, (d1,) = _po(env, qty=300, deliveries=((3, 0, None),), ship_unit="Kiện")
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "300", "entry_unit_id": env.units["Kiện"].id, "entry_qty": "3", "entry_factor": "100",
                                         "source_line_id": d1.id}], source_type=1, source_id=po.id, source_code=po.code)
    good, _, (d2,) = _po(env, unit="Thùng", qty=10, deliveries=((10, 0, None),))
    make_doc(env, 1, "NHAP_MUA", [{"qty": "24", "entry_unit_id": env.units["Thùng"].id, "entry_qty": "1", "entry_factor": "24",
                                   "source_line_id": d2.id}], source_type=1, source_id=good.id, source_code=good.code)
    env.nhan.unit = "Kiện"
    other, _, _ = _po(env, product=env.nhan, unit="Cái", qty=5, ship_unit="Kiện")
    record(env.db, ACTOR, "product", env.nhan.id, "update", f"Máy điền đơn vị từ ĐMH {other.code}: Kiện")
    record(env.db, ACTOR, "product", env.chai.id, "update", f"Máy điền đơn vị từ ĐMH {po.code}: Cái")
    assert [(r["po_code"], r["doc_code"], r["entry_unit"], r["line_unit"]) for r in module.find_ship_unit_receipts(env.db)] == [
        (po.code, doc.code, "Kiện", "Cái")]
    assert [(r["product_code"], r["filled_unit"], r["line_units"]) for r in module.find_wrong_stock_units(env.db)] == [
        (env.nhan.code, "Kiện", ["Cái"])]
    assert not env.db.dirty and not env.db.new
