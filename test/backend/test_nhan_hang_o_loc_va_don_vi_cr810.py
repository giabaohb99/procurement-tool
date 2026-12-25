"""bao-CR-810 — phần máy chủ bổ sung cho giao diện màn thủ kho (tài liệu Kho 03 mục 5, 6.2, 8.5).

Đường *kho của tôi* và giá trị ô lọc lấy từ chính các đơn thấy được (không đòi `warehouse.read` / `company.read` / `product.read`),
`unit_plan` theo TỪNG lần giao (đơn vị vận chuyển khác đơn vị dòng), bộ mã `receipt_state`, `product_id` ở ô chọn *Theo ĐMH*.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, grant, keeper_env, make_po, make_user, site_with_defect_sub


@pytest.fixture
def env(db):
    return build_stock_env(db)


def test_kho_cua_toi_va_gia_tri_o_loc_chi_tu_don_thay_duoc(env, client_as):
    site_with_defect_sub(env)                     # HL và HL-L là hai kho con của cùng một kho vật lý
    env.chai.brand_id = env.ida.id
    env.db.commit()
    make_po(env)
    make_po(env, warehouse="BS", company_id=env.company_b.id, product=env.nhan)   # kho khác, công ty khác: không thấy
    data = client_as(keeper_env(env)).get("/api/goods-receipt/filter-options").json()["data"]
    assert [w["code"] for w in data["my_warehouses"]] == ["HL", "HL-L"]
    assert data["my_warehouses"][1]["is_defect"] is True
    #  LOC-KHO 22/12: ô lọc mỗi kho vật lý một dòng, ngăn nằm trong `subs`.
    assert [(w["code"], w["is_site"], [s["code"] for s in w["subs"]]) for w in data["warehouses"]] == [("HLVL", True, ["HL", "HL-L"])]
    assert data["companies"] == [{"id": env.company.id, "name": "Công ty IDA"}]
    assert data["brands"] == [{"id": env.ida.id, "name": "IDA"}]


def test_o_loc_cua_nguoi_pham_vi_rong_co_thuong_hieu_dung_chung(env, client_as):
    make_po(env)
    make_po(env, warehouse="BS", company_id=env.company_b.id, product=env.nhan)
    boss = make_user(env, "quan_ly_kho")
    grant(env, boss, "goods_receipt", "all", ("read",))
    data = client_as(boss).get("/api/goods-receipt/filter-options").json()["data"]
    assert data["my_warehouses"] == []
    assert [w["code"] for w in data["warehouses"]] == ["BS", "HL"]
    assert {c["id"] for c in data["companies"]} == {env.company.id, env.company_b.id}
    assert data["brands"] == [{"id": 0, "name": "Chưa có thương hiệu (nhập kho là DEGO)"}]      # bản rà vòng 3 C4: nhập kho lấy DEGO


def test_unit_plan_theo_don_vi_dong_khong_theo_don_vi_van_chuyen(env, client_as):
    """Lần giao ghi theo Cuộn vẫn nhận theo Cái của dòng (plan 261223 mục 5.1); chỉ hỏi hệ số khi chính DÒNG đặt theo Cuộn."""
    po, item, (d1, d2) = make_po(env, deliveries=((60, 0, None), (40, 0, None)))
    d2.ship_unit = "Cuộn"
    env.db.commit()
    detail = client_as(keeper_env(env)).get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    row = detail["items"][0]
    assert row["unit_plan"]["needs_factor"] is False
    first, second = row["deliveries"]
    assert first["po_unit"] == "Cái" and first["unit_plan"]["needs_factor"] is False
    assert (second["po_unit"], second["ship_unit"]) == ("Cái", "Cuộn")
    assert second["unit_plan"] == {"po_unit": "Cái", "po_unit_id": None, "stock_unit": "Cái", "needs_factor": False, "auto_factor": None,
                                   "suggested_factor": None}
    item.unit = "Cuộn"
    env.db.commit()
    row = client_as(keeper_env(env)).get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0]
    for plan in (row["unit_plan"], row["deliveries"][0]["unit_plan"]):
        assert isinstance(plan.pop("po_unit_id"), int)  # id đơn vị Cuộn, để hộp Chọn quy cách hỏi /pack-factors
        assert plan == {"po_unit": "Cuộn", "stock_unit": "Cái", "needs_factor": True, "auto_factor": None, "suggested_factor": None}


def test_bo_ma_receipt_state_dang_ky_de_sinh_giao_dien(env):
    import app.core.code_sets  # noqa: F401 — nạp đủ bộ mã
    from app.core.status_catalog import get

    codes = get("receipt_state")
    assert [(c.value, c.label) for c in codes.codes] == [("1", "Chờ nhận"), ("2", "Nhận một phần"), ("3", "Đã nhận đủ")]


def test_o_chon_theo_dmh_tra_product_id(env, client_as):
    po, item, _ = make_po(env)
    clerk = make_user(env, "kho_lap_phieu")
    grant(env, clerk, "stock_doc", "all", ("read", "create"))
    rows = client_as(clerk).get("/api/stock/po-lines", params={"company_id": env.company.id}).json()["data"]["items"]
    assert [(r["po_item_id"], r["product_id"]) for r in rows] == [(item.id, env.chai.id)]


def test_o_chon_theo_dmh_tra_unit_plan_va_supplier_id_khong_lo_gia(env, client_as):
    """Hộp chọn *Theo ĐMH* không phải gọi API sản phẩm (cần `product.read`): mỗi dòng, mỗi lần giao có `unit_plan` như màn thủ kho."""
    from app.modules.purchase_order.model import PODelivery

    from test_nhan_hang_khong_lo_gia_cr810 import FORBIDDEN, _keys

    po, item, (d1, d2) = make_po(env, price=12345, deliveries=((60, 0, None), (40, 0, None)))
    env.db.query(PODelivery).filter(PODelivery.id == d2.id).one().ship_unit = "Cuộn"
    env.db.commit()
    clerk = make_user(env, "kho_lap_phieu")
    grant(env, clerk, "stock_doc", "all", ("read", "create"))
    client = client_as(clerk)
    res = client.get("/api/stock/po-lines", params={"company_id": env.company.id})
    (row,) = res.json()["data"]["items"]
    assert row["supplier_id"] == env.supplier.id
    assert row["unit_plan"] == {"po_unit": "Cái", "po_unit_id": None, "stock_unit": "Cái", "needs_factor": False, "auto_factor": None,
                                "suggested_factor": None}
    plans = {d["id"]: d["unit_plan"] for d in row["deliveries"]}
    assert plans[d1.id]["needs_factor"] is False
    assert plans[d2.id] == row["unit_plan"]              # đơn vị vận chuyển Cuộn không đổi đơn vị nhận
    assert {d["id"]: d["ship_unit"] for d in row["deliveries"]} == {d1.id: "Cái", d2.id: "Cuộn"}
    created = client.post(f"/api/stock/po-lines/{item.id}/deliveries", json={"warehouse_id": env.kho.id})
    assert created.json()["data"]["unit_plan"]["po_unit"] == "Cái"
    for r in (res, created):
        assert not (_keys(r.json()) & FORBIDDEN), _keys(r.json()) & FORBIDDEN
        assert "12345" not in r.text


def test_o_chon_theo_dmh_loc_mot_don_bang_po_id(env, client_as):
    po, item, _ = make_po(env)
    other, other_item, _ = make_po(env)
    clerk = make_user(env, "kho_lap_phieu")
    grant(env, clerk, "stock_doc", "all", ("read", "create"))
    client = client_as(clerk)
    data = client.get("/api/stock/po-lines", params={"company_id": env.company.id, "po_id": other.id}).json()["data"]
    assert data["total"] == 1 and [r["po_item_id"] for r in data["items"]] == [other_item.id]
    assert client.get("/api/stock/po-lines", params={"company_id": env.company.id}).json()["data"]["total"] == 2
    assert client.get("/api/stock/po-lines", params={"company_id": env.company.id, "po_id": "abc"}).status_code == 400
