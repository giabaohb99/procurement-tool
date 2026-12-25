"""bao-CR-810 — sửa các điểm rà quy đổi đơn vị đợt 1 (doc/erp/kho/plans/261223-quy-doi-don-vi-tinh/ra-dot-1.md): V1, V2, N-a, N-b, N-c."""
from decimal import Decimal as D

import pytest
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import balance, cancel, days_ago, make_doc, post, receipt
from nhan_hang_factory import build_stock_env, grant, keeper_env, make_po, make_user, received

ACTOR = 7


@pytest.fixture
def env(db):
    from app.modules.catalog.model import Unit

    env = build_stock_env(db)
    env.units = {name: Unit(code=code, name=name, category=category, factor_to_base=factor) for code, name, category, factor in (
        ("KG", "Kg", 2, D(1000)), ("GRAM", "Gram", 2, D(1)), ("THUNG", "Thùng", 6, None), ("CHUYEN", "Chuyến", 6, None))}
    db.add_all(env.units.values())
    db.commit()
    env.box = env.units["Thùng"].id
    return env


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



def _box_receipt(env, factor, supplier=None, reason="NHAP_MUA"):
    """Phiếu nhập mua 1 Thùng × quy cách của nhà cung cấp `supplier` (mặc định nhà cung cấp của ĐMH mẫu)."""
    return receipt(env, 0, line={"entry_unit_id": env.box, "entry_qty": "1", "entry_factor": str(factor)},
                   partner_id=(supplier or env.supplier).id, reason=reason,
                   source_code="DMH-MAU" if reason == "NHAP_MUA" else "")   # Nhập mua bắt buộc chứng từ gốc


def _viewer(env):
    user = make_user(env, "xem_ton")
    for entity in ("stock", "stock_value", "purchase_order", "payment_request"):
        grant(env, user, entity, "all", ("read",))
    return user


# ── V1: phiếu tự sinh không lấy hệ số của phiếu nháp, phiếu đã hủy ───────────────────────────────────

def test_v1_phieu_nhap_24_roi_nhap_36_thi_phieu_tu_sinh_van_24(env):
    _box_receipt(env, 24)
    make_doc(env, 1, "NHAP_KHAC", [{"qty": "0", "entry_unit_id": env.box, "entry_qty": "1", "entry_factor": "36"}])
    po, _, (d1,) = make_po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    assert _purchasing_sets(env, po, d1, 2) == []
    assert balance(env, brand=None)[0] == 48


def test_v1_phieu_da_huy_khong_tinh(env):
    from app.modules.stock import po_receipt_sync

    _box_receipt(env, 24)
    wrong = _box_receipt(env, 36)
    assert cancel(env, wrong).posted
    assert po_receipt_sync.previous_factor(env.db, env.chai.id, env.box, env.supplier.id) == 24


def test_v2_1_quy_cach_phieu_xuat_khong_doi_so_tu_sinh_va_dang_ve(env):
    """Biên bản rà lượt 2 V2-1: nhập 1 Thùng × 24, rồi xuất 10 Thùng × 36 (thùng hỗn hợp). Thu mua ghi 2 Thùng: kho cộng 48."""
    from app.modules.stock.incoming_split import stock_factors

    receipt(env, 400)
    _box_receipt(env, 24)
    out = make_doc(env, 2, "XUAT_KHAC", [{"entry_unit_id": env.box, "entry_qty": "10", "entry_factor": "36"}])
    assert post(env, out).posted
    assert list(stock_factors(env.db, {(env.chai.code, "Thùng", env.supplier.code)}).values()) == [24]
    before = balance(env, brand=None)[0]
    po, _, (d1,) = make_po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    assert _purchasing_sets(env, po, d1, 2) == []
    assert balance(env, brand=None)[0] - before == 48


# ── A1 chốt 25/12: quy cách nhớ theo nhà cung cấp ─────────────────────────────────────────────────────

def _supplied_by(env, po, supplier) -> None:
    po.supplier_code, po.supplier_name = supplier.code, supplier.name
    env.db.commit()


def test_thung_24_nha_a_roi_thung_20_nha_b_kho_cong_200(env, client_as):  # noqa: F811
    """Nhà A giao thùng 24, nhà B giao thùng 20. Phiếu tự sinh, số ĐMH đang về, gợi ý hộp Ghi lần nhận của ĐMH nhà B không mượn 24
    của nhà A: chưa có quy cách của nhà B thì không tự áp (báo thủ kho), có rồi thì theo 20, kho cộng 200 chứ không 240."""
    from app.modules.stock import po_receipt_sync
    from app.modules.stock.incoming_split import stock_factors
    from app.modules.supplier.model import Supplier

    nha_b = Supplier(code="NCCB", name="Nhà cung cấp B")
    env.db.add(nha_b)
    env.db.commit()
    _box_receipt(env, 24)                                                    # nhà A (nhà cung cấp mẫu)
    po, item, (d1,) = make_po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    _supplied_by(env, po, nha_b)
    assert list(stock_factors(env.db, {(env.chai.code, "Thùng", nha_b.code)}).values()) == [None]
    plan = client_as(keeper_env(env)).get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0]["unit_plan"]
    assert plan["suggested_factor"] is None
    before = balance(env, brand=None)[0]
    errors = _purchasing_sets(env, po, d1, 10)
    assert errors and "nhà cung cấp" in errors[0], errors
    assert balance(env, brand=None)[0] == before                             # không tự áp 24
    _box_receipt(env, 20, nha_b)
    assert po_receipt_sync.previous_factor(env.db, env.chai.id, env.box, nha_b.id) == 20
    assert po_receipt_sync.previous_factor(env.db, env.chai.id, env.box, env.supplier.id) == 24
    assert list(stock_factors(env.db, {(env.chai.code, "Thùng", nha_b.code)}).values()) == [20]
    before = balance(env, brand=None)[0]
    assert po_receipt_sync.sync_po(env.db, po.id, ACTOR) == []
    assert balance(env, brand=None)[0] - before == 200


def test_quy_cach_goi_y_theo_nha_cung_cap_cua_dong_dmh(env, client_as):  # noqa: F811
    """`/pack-factors?po_item_id=`: quy cách nhà A chọn sẵn cho dòng ĐMH nhà A; với dòng ĐMH nhà B chỉ còn là gợi ý nhóm
    `supplier_other` kèm tên nhà A (tên ẩn khi không có quyền xem nhà cung cấp), không chọn sẵn."""
    from app.modules.supplier.model import Supplier

    nha_b = Supplier(code="NCCB2", name="Nhà cung cấp B")
    env.db.add(nha_b)
    env.db.commit()
    _box_receipt(env, 24)
    _, item_a, _ = make_po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    po_b, item_b, _ = make_po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    _supplied_by(env, po_b, nha_b)
    keeper = keeper_env(env)
    client = client_as(keeper)
    url = "/api/stock/pack-factors"
    got_a = client.get(url, params={"product_id": env.chai.id, "unit_id": env.box, "po_item_id": item_a.id}).json()["data"]
    assert got_a["selected_factor"] == 24 and got_a["items"][0]["source"] == "product"
    got_b = client.get(url, params={"product_id": env.chai.id, "unit_id": env.box, "po_item_id": item_b.id}).json()["data"]
    assert got_b["selected_factor"] is None
    other = next(i for i in got_b["items"] if i["factor"] == 24)
    assert other["source"] == "supplier_other"
    grant(env, keeper, "supplier", "all", ("read",))
    again = client.get(url, params={"product_id": env.chai.id, "unit_id": env.box, "po_item_id": item_b.id}).json()["data"]
    assert next(i for i in again["items"] if i["factor"] == 24)["supplier_name"] == env.supplier.name
    plain = client.get(url, params={"product_id": env.chai.id, "unit_id": env.box}).json()["data"]
    assert plain["selected_factor"] == 24                                    # không gửi dòng ĐMH: như cũ (phiếu kho lập tay)
    missing = client.get(url, params={"product_id": env.chai.id, "unit_id": env.box, "po_item_id": 999999})
    assert missing.status_code == 200 and missing.json()["data"]["selected_factor"] is None   # R5-2: không 404


def test_hai_nha_cung_thung_24_thi_dong_nha_b_van_chon_san_24(env, client_as):  # noqa: F811
    """Agent 6 báo 25/12: nhà A và nhà B cùng đã giao Thùng × 24. Hỏi theo dòng ĐMH nhà B: 24 là quy cách của chính nhà B (nhóm
    product, chọn sẵn), không bị nhóm nhà khác giành mất vì nhóm đó vào trước."""
    from app.modules.supplier.model import Supplier

    nha_b = Supplier(code="NCCB3", name="Nhà cung cấp B")
    env.db.add(nha_b)
    env.db.commit()
    _box_receipt(env, 24)
    _box_receipt(env, 24, nha_b)
    po_b, item_b, _ = make_po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    _supplied_by(env, po_b, nha_b)
    got = client_as(keeper_env(env)).get("/api/stock/pack-factors", params={
        "product_id": env.chai.id, "unit_id": env.box, "po_item_id": item_b.id}).json()["data"]
    assert got["selected_factor"] == 24
    assert got["items"][0]["source"] == "product" and got["items"][0]["used_count"] == 2
    assert [i["factor"] for i in got["items"]].count(24) == 1


def test_r5_1_phieu_nhap_khac_cua_nha_cung_cap_chi_goi_y_khong_tu_ap(env, client_as):  # noqa: F811
    """Biên bản rà R5-1: phiếu nhập khác (hàng trả về, nhập trả...) mang nhà cung cấp B, Thùng × 30, không phải lần nhà B giao
    hàng mua. Phiếu tự sinh, số ĐMH đang về, hệ số gợi ý không lấy 30; hộp Ghi lần nhận chỉ đưa 30 vào danh sách, không chọn sẵn."""
    from app.modules.stock import po_receipt_sync
    from app.modules.supplier.model import Supplier

    nha_b = Supplier(code="NCCB4", name="Nhà cung cấp B")
    env.db.add(nha_b)
    env.db.commit()
    _box_receipt(env, 30, nha_b, reason="NHAP_KHAC")
    assert po_receipt_sync.previous_factor(env.db, env.chai.id, env.box, nha_b.id) is None
    po_b, item_b, _ = make_po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    _supplied_by(env, po_b, nha_b)
    got = client_as(keeper_env(env)).get("/api/stock/pack-factors", params={
        "product_id": env.chai.id, "unit_id": env.box, "po_item_id": item_b.id}).json()["data"]
    assert got["selected_factor"] is None
    assert next(i for i in got["items"] if i["factor"] == 30)["source"] == "supplier_other"
    _box_receipt(env, 20, nha_b)
    assert po_receipt_sync.previous_factor(env.db, env.chai.id, env.box, nha_b.id) == 20


def test_r5_2_dong_dmh_ngoai_pham_vi_thi_khong_biet_nha_cung_cap(env, client_as):  # noqa: F811
    """Biên bản rà R5-2: người chỉ có quyền đọc phiếu kho, không thấy ĐMH, hỏi theo dòng ĐMH: trả như ĐMH không nhà cung cấp
    (không chọn sẵn, không 404), để không dò được đơn nào tồn tại hay đơn đó của nhà nào."""
    _box_receipt(env, 24)
    _, item_a, _ = make_po(env, unit="Thùng", qty=20, deliveries=((20, 0, None),))
    user = make_user(env, "chi_doc_phieu")
    grant(env, user, "stock_doc", "all", ("read",))
    res = client_as(user).get("/api/stock/pack-factors", params={
        "product_id": env.chai.id, "unit_id": env.box, "po_item_id": item_a.id})
    assert res.status_code == 200
    got = res.json()["data"]
    assert got["selected_factor"] is None and all(i["source"] != "product" for i in got["items"])
    assert next(i for i in got["items"] if i["factor"] == 24)["source"] == "supplier_other"


# ── N-c: hệ số chỉ của dòng có đơn vị tồn đúng đơn vị tồn hiện nay ───────────────────────────────────

def test_n_c_ma_doi_don_vi_ton_thi_he_so_cu_bo(env):
    from app.modules.stock import po_receipt_sync
    from app.modules.stock.incoming_split import stock_factors

    _box_receipt(env, 24)
    assert list(stock_factors(env.db, {(env.chai.code, "Thùng", env.supplier.code)}).values()) == [24]
    from app.modules.product.model import Product

    #  Đổi thẳng trong bảng: màn Mã hàng chặn đổi đơn vị tồn khi đã có tồn, nhưng dữ liệu cũ có thể đã đổi. Kho đọc đơn vị tồn theo
    #  id (plan 261224-don-vi-ton-theo-id), nên đổi `stock_unit_id`, không đổi chữ.
    env.db.query(Product).filter(Product.id == env.chai.id).update({"stock_unit_id": env.units["Kg"].id},
                                                                   synchronize_session=False)
    env.db.commit()
    assert list(stock_factors(env.db, {(env.chai.code, "Thùng", env.supplier.code)}).values()) == [None]
    assert po_receipt_sync.previous_factor(env.db, env.chai.id, env.box, env.supplier.id) is None


# ── V2: dòng đơn trống đơn vị là theo đơn vị tồn ─────────────────────────────────────────────────────

def test_v2_dong_trong_don_vi_khong_hoi_he_so_va_ghi_duoc(env, client_as):  # noqa: F811
    po, item, (d1,) = make_po(env, unit="", qty=100, deliveries=((100, 0, None),))
    client = client_as(keeper_env(env))
    row = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0]
    assert row["unit_plan"]["needs_factor"] is False
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "delivery_id": d1.id, "warehouse_code": "HL", "qty": "60"})
    assert res.status_code == 200, res.text
    assert received(env, d1) == 60 and balance(env, brand=None)[0] == 60


def test_v2_dong_trong_don_vi_van_cong_dang_ve(env, client_as):  # noqa: F811
    from app.modules.catalog.model import Warehouse

    #  Trang mã hàng đọc theo cây kho ba cấp: kho tổng, kho vật lý HLVL, ngăn HL.
    total = Warehouse(code="KHO-TONG", name="Kho tổng", level=0, sub_kind=0, is_group=True, is_active=True)
    site = Warehouse(code="HLVL", name="HLVL", level=1, sub_kind=0, is_group=True, is_active=True, warehouse_type=1)
    env.db.add_all([total, site])
    env.db.flush()
    site.parent_id, env.kho.parent_id, env.kho.level, env.kho.sub_kind = total.id, site.id, 2, 1
    _, item, _ = make_po(env, unit="", qty=100, deliveries=((100, 0, None),))
    item.qty_remaining = 100
    env.db.commit()
    kpi = client_as(_viewer(env)).get(f"/api/stock/items/{env.chai.code}").json()["data"]["kpi"]
    assert D(str(kpi["incoming_qty"])) == 100 and kpi["incoming_unconverted"] == []


def test_v2_thu_mua_go_so_nhan_dong_trong_don_vi(env):
    po, _, (d1,) = make_po(env, unit="", qty=100, deliveries=((100, 0, None),))
    assert _purchasing_sets(env, po, d1, 50) == []
    assert balance(env, brand=None)[0] == 50
    assert _purchasing_sets(env, po, d1, 30) == []
    assert balance(env, brand=None)[0] == 30


# ── N-a: lần giao khác đơn vị chỉ nhận phần còn lại sau các lần giao cùng đơn vị ─────────────────────

def _chuyen_po(env):
    po, item, (d1, d2) = make_po(env, qty=300, deliveries=((1, 100, None), (200, 0, None)))
    d1.ship_unit = "Chuyến"
    d1.promised_date = days_ago(3).isoformat()
    d2.promised_date = days_ago(-5).isoformat()
    item.qty_received, item.qty_remaining = 100, 200
    env.db.commit()
    return po, item, d1, d2


def test_n_a_lan_chuyen_da_nhan_khong_con_thieu(env):
    from app.modules.purchase_order.base_service import open_delivery_qtys

    _, item, d1, d2 = _chuyen_po(env)
    assert open_delivery_qtys([d1, d2], item.unit, 200) == {d1.id: 0.0, d2.id: 200.0}
    #  Lần giao cùng đơn vị không đủ phần còn lại: lần Chuyến nhận phần dư.
    d2.ship_qty = 150
    assert open_delivery_qtys([d1, d2], item.unit, 200) == {d1.id: 50.0, d2.id: 150.0}


def test_n_a_loc_tre_hen_khop_cot_hen_giao(env, client_as):  # noqa: F811
    from app.modules.purchase_order.delivery_service import recompute_effects

    po, _, d1, d2 = _chuyen_po(env)
    recompute_effects(env.db, po, ACTOR)
    env.db.commit()
    assert d1.status == "received"
    client = client_as(keeper_env(env))
    ids = [r["id"] for r in client.get("/api/goods-receipt/purchase-orders",
                                       params={"promised_to": days_ago(1).isoformat()}).json()["data"]["items"]]
    assert po.id not in ids


# ── N-b: đơn vị vận chuyển gõ thiếu dấu ──────────────────────────────────────────────────────────────

@pytest.mark.parametrize(("typed", "saved"), [("cai", "Cái"), (" CÁI ", "Cái"), ("Kiện", "Kiện"), ("", "")])
def test_n_b_luu_lan_giao_chuan_hoa_don_vi_van_chuyen(env, typed, saved):
    from app.modules.purchase_order.base_service import is_shipped_in_line_unit
    from app.modules.purchase_order.delivery_service import _save_deliveries
    from app.modules.purchase_order.schema import DeliveryIn

    po, item, _ = make_po(env, qty=300, deliveries=())
    _save_deliveries(env.db, po, item, [DeliveryIn(ship_qty=50, ship_unit=typed)], ACTOR)
    env.db.commit()
    (d,) = item_deliveries(env, item)
    assert d.ship_unit == saved
    assert is_shipped_in_line_unit(typed, "Cái") is (saved in ("Cái", ""))


def test_n_b_chu_d_khac_chu_dd_nhu_mysql():
    """Biên bản rà lượt 2 điểm nhỏ 1: MySQL `utf8mb4_unicode_ci` coi Đôi và Doi là hai đơn vị."""
    from app.modules.purchase_order.base_service import is_shipped_in_line_unit, normalize_ship_unit

    assert is_shipped_in_line_unit("Doi", "Đôi") is False and normalize_ship_unit("Doi", "Đôi") == "Doi"
    assert normalize_ship_unit("đôi", "Đôi") == "Đôi"


def item_deliveries(env, item):
    from app.modules.purchase_order.model import PODelivery

    return env.db.query(PODelivery).filter(PODelivery.po_item_id == item.id).all()
