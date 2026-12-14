"""bao-CR-810 phần A cụm (a) — mô hình kho ba cấp: tạo kho vật lý theo mẫu, khóa kho con, bảo vệ kho hệ thống, cây kho,
bảng tồn một kho vật lý, Kho tổng, tra cứu, tiền ẩn khi thiếu `stock_value.read`, tình trạng theo loại kho con, luật 31.

Plan: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md` (bản 0.4) mục 2, 3.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc, post
from nhan_hang_factory import build_stock_env, grant, make_user

D = Decimal


def _system(db):
    """Dựng các dòng máy tạo giống migration `stock815` (SQLite của bài kiểm không chạy migration)."""
    from app.modules.catalog.model import Warehouse

    def add(code, name, level, kind, wtype, parent):
        row = Warehouse(code=code, name=name, address="", level=level, sub_kind=kind, warehouse_type=wtype,
                        parent_id=parent.id if parent else None, is_group=level != 2, uses_stock_ledger=level == 2,
                        is_active=True)
        db.add(row)
        db.flush()
        return row

    total = add("KHOTONG", "Kho tổng", 0, 0, 0, None)
    transit = add("VANCHUYEN", "Đang vận chuyển", 1, 0, 4, total)
    transit_sub = add("VANCHUYEN1", "Hàng đang đi đường", 2, 0, 4, transit)   # N5: không mang loại kho con
    port = add("KHOCANG", "Kho cảng", 1, 0, 5, total)
    port_sub = add("KHOCANG1", "Hàng về cảng", 2, 1, 5, port)
    port_qc = add("KHOCANGQ", "Chờ thông quan", 2, 2, 5, port)
    db.commit()
    return total, transit, transit_sub, port, port_sub, port_qc


@pytest.fixture
def env(db):
    env = build_stock_env(db)
    (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc) = _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    grant(env, env.admin, "stock", "all", ("read",))
    env.money = make_user(env, "xem_tien")
    grant(env, env.money, "stock", "all", ("read",))
    grant(env, env.money, "stock_value", "all", ("read",))
    return env


def _site(env, client_as, **over):
    body = {"code": "NM", "name": "Nhà máy thử", "warehouse_type": 1, "company_id": env.company.id}
    body.update(over)
    res = client_as(env.admin).post("/api/stock/sites", json=body)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _subs(env, site_id):
    from app.modules.catalog.model import Warehouse

    env.db.expire_all()
    return {w.code: w for w in env.db.query(Warehouse).filter(Warehouse.parent_id == site_id).order_by(Warehouse.sort_order)}


def _bal(env, warehouse, qty, value, *, product=None, condition=1, owner_type=1, company=None):
    from app.modules.stock.model import StockBalance

    product = product or env.chai
    env.db.add(StockBalance(company_id=(company or env.company).id, warehouse_id=warehouse.id, product_id=product.id,
                            product_code=product.code, brand_id=env.ida.id, condition=condition, owner_type=owner_type,
                            owner_id=0 if owner_type == 1 else env.supplier.id, qty=D(qty), value=D(value),
                            avg_cost=D(value) / D(qty) if D(qty) else 0))
    env.db.commit()


def test_tao_kho_vat_ly_theo_mau_ma_goi_y_va_co_cu(env, client_as):
    data = _site(env, client_as)
    subs = _subs(env, data["id"])
    assert list(subs) == ["NM1", "NM2", "NM3", "NM4", "NMQ", "NML", "NMH"]
    assert [int(s.sub_kind) for s in subs.values()] == [1, 1, 1, 1, 2, 3, 5]
    for s in subs.values():   # N3 + cờ cũ chép theo cấp
        assert (s.company_id, int(s.warehouse_type), s.level, s.uses_stock_ledger, s.is_group) == (env.company.id, 1, 2, True, False)
    assert subs["NML"].is_defect and not subs["NM1"].is_defect
    from app.modules.catalog.model import Warehouse

    site = env.db.get(Warehouse, data["id"])
    assert (site.level, site.parent_id, site.is_group, site.uses_stock_ledger) == (1, env.total.id, True, False)
    #  Nơi gia công phải chọn nơi gia công; loại hệ thống không tạo tay
    res = client_as(env.admin).post("/api/stock/sites", json={"code": "GC", "name": "Gia công", "warehouse_type": 2})
    assert res.status_code == 400
    res = client_as(env.admin).post("/api/stock/sites", json={"code": "GC", "name": "Gia công", "warehouse_type": 4})
    assert res.status_code == 422
    gc = _site(env, client_as, code="GC", name="Gia công", warehouse_type=2, supplier_id=env.supplier.id)
    assert list(_subs(env, gc["id"])) == ["GC1", "GCL", "GCH", "GCG"]


def test_kho_con_co_phieu_khoa_ma_loai_va_khong_xoa(env, client_as):
    data = _site(env, client_as)
    subs = _subs(env, data["id"])
    client = client_as(env.admin)
    res = client.post(f"/api/stock/sites/{data['id']}/subs", json={"name": "Phụ liệu", "sub_kind": 1})
    assert res.status_code == 200, res.text
    extra_id = _subs(env, data["id"])["NM5"].id
    assert client.delete(f"/api/stock/subs/{extra_id}").status_code == 200
    used = subs["NM1"]
    make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "100"}], warehouse_id=used.id)
    assert client.patch(f"/api/stock/subs/{used.id}", json={"sub_kind": 3}).status_code == 400
    assert client.patch(f"/api/stock/subs/{used.id}", json={"code": "NMX"}).status_code == 400
    assert client.patch(f"/api/stock/subs/{used.id}", json={"name": "Nguyên liệu chính"}).status_code == 200
    assert client.delete(f"/api/stock/subs/{used.id}").status_code == 400


def test_kho_he_thong_khong_sua_khong_xoa(env, client_as):
    client = client_as(env.admin)
    assert client.patch(f"/api/stock/sites/{env.port.id}", json={"name": "Đổi"}).status_code in (400, 404)
    assert client.patch(f"/api/stock/subs/{env.port_sub.id}", json={"name": "Đổi"}).status_code == 400
    assert client.delete(f"/api/stock/subs/{env.transit_sub.id}").status_code == 400
    assert client.put(f"/api/warehouses/{env.total.id}", json={"code": "KHOTONG", "name": "Đổi"}).status_code in (400, 405)
    assert client.delete(f"/api/warehouses/{env.transit.id}").status_code in (400, 403)


def test_cay_kho_va_kho_cu_chua_xep(env, client_as):
    _site(env, client_as)
    data = client_as(env.admin).get("/api/stock/warehouse-tree").json()["data"]
    assert data["total"]["code"] == "KHOTONG"
    assert [s["code"] for s in data["sites"]] == ["NM"]
    assert [s["subs"][0]["code"] for s in data["sites"]] == ["NM1"]
    assert {s["code"]: s["kind"] for s in data["system_sites"]} == {"VANCHUYEN": "transit", "KHOCANG": "port"}


def test_bang_ton_kho_vat_ly_tach_giu_ho_va_huy(env, client_as):
    data = _site(env, client_as, code="GC", name="Gia công", warehouse_type=2, supplier_id=env.supplier.id)
    subs = _subs(env, data["id"])
    _bal(env, subs["GC1"], "10", "1000")
    _bal(env, subs["GCL"], "2", "200", condition=2)
    _bal(env, subs["GCH"], "1", "100", condition=2)
    _bal(env, subs["GCG"], "7", "0", owner_type=3)
    body = client_as(env.money).get(f"/api/stock/sites/{data['id']}/matrix").json()["data"]
    row = body["items"][0]
    assert row["by_sub"][str(subs["GC1"].id)] == 10 and row["by_sub"][str(subs["GCG"].id)] == 7
    assert (row["usable_qty"], row["defect_qty"], row["scrap_qty"], row["held_qty"]) == (10, 2, 1, 7)
    assert row["on_hand_qty"] == 12          # Giữ hộ và Hủy không cộng vào tồn
    assert row["value"] == 1200 and row["scrap_value"] == 100
    hidden = client_as(env.admin).get(f"/api/stock/sites/{data['id']}/matrix").json()["data"]
    assert hidden["items"][0]["value"] is None and hidden["can_see_value"] is False


def test_kho_tong_cong_cot_he_thong_va_kho_cu(env, client_as):
    data = _site(env, client_as)
    subs = _subs(env, data["id"])
    _bal(env, subs["NM1"], "10", "1000")
    _bal(env, env.transit_sub, "4", "400")
    _bal(env, env.port_sub, "3", "300")
    _bal(env, env.port_qc, "2", "200")
    _bal(env, env.kho, "5", "500")            # kho cũ chưa xếp: đứng thành một cột riêng
    body = client_as(env.money).get("/api/stock/total-matrix").json()["data"]
    cols = {c["code"]: c["kind"] for c in body["sites"]}
    assert cols["NM"] == "site" and cols["VANCHUYEN"] == "transit" and cols["KHOCANG"] == "port" and "HL" in cols
    row = body["items"][0]
    assert (row["transit_qty"], row["port_qty"], row["total_qty"]) == (4, 5, 24)
    assert row["arriving_qty"] == 7          # đang tới = đang vận chuyển thường + Hàng về cảng
    assert row["total_value"] == 2400
    hidden = client_as(env.admin).get("/api/stock/total-matrix").json()["data"]["items"][0]
    assert hidden["total_value"] is None and hidden["avg_cost"] is None
    look = client_as(env.money).get("/api/stock/lookup", params={"mode": "sub", "site_id": data["id"]}).json()["data"]
    assert [r["sub_id"] for r in look["items"]] == [subs["NM1"].id]
    assert {s["code"] for s in look["sites"]} >= {"NM", "VANCHUYEN", "KHOCANG"}
    item = client_as(env.money).get("/api/stock/lookup", params={"mode": "item", "product_group": "2"}).json()["data"]
    assert item["items"] == [] and item["sites"]   # mã thử chưa xếp loại nên lọc nguyên liệu ra rỗng


def test_tinh_trang_dong_theo_loai_kho_con_va_luat_31(env, client_as):
    from app.modules.stock.model import StockDocLine

    data = _site(env, client_as, code="GC", name="Gia công", warehouse_type=2, supplier_id=env.supplier.id)
    subs = _subs(env, data["id"])
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "3", "unit_cost": "10"}], warehouse_id=subs["GCL"].id)
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert int(line.condition) == 2          # kho con Lỗi: máy ghi tình trạng lỗi
    held = make_doc(env, 1, "NHAP_KHAC", [{"qty": "3", "unit_cost": "10"}], warehouse_id=subs["GCG"].id)
    result = post(env, held)
    assert not result.posted and any(i.rule == 31 for i in result.errors), [i.message for i in result.errors]


def test_danh_muc_cu_khoa_dong_he_thong_va_gan_co_chon_khi_mua(env, client_as):
    """N2, N3, N7 của bản rà bước 1: dòng máy tạo không sửa / xóa qua danh mục cũ, không tạo tay loại 4 / 5, cờ `purchasable`."""
    from app.modules.catalog.warehouse_rules import validate_warehouse_import_row

    data = _site(env, client_as)
    client = client_as(env.admin)
    for row in (env.transit_sub, env.port_qc, env.port, env.total):
        assert client.patch(f"/api/warehouses/{row.id}", json={"name": "Đổi"}).status_code == 400, row.code
        assert client.delete(f"/api/warehouses/{row.id}").status_code == 400, row.code
    for wtype in (4, 5):
        res = client.post("/api/warehouses", json={"code": f"X{wtype}", "name": "X", "warehouse_type": wtype})
        assert res.status_code == 400, res.text
    assert client.patch(f"/api/warehouses/{env.kho.id}", json={"warehouse_type": 5}).status_code == 400
    assert validate_warehouse_import_row(env.db, env.port_sub, {"code": "KHOCANG1", "name": "Đổi"})
    assert validate_warehouse_import_row(env.db, None, {"code": "MOI", "warehouse_type": "4"})
    assert validate_warehouse_import_row(env.db, None, {"code": "MOI", "warehouse_type": "1"}) is None
    rows = client.get("/api/warehouses", params={"page_size": 100}).json()["data"]["items"]
    flags = {r["code"]: r["purchasable"] for r in rows}
    assert flags["NM"] is True and flags["HL"] is True            # kho vật lý mới, kho cũ chưa xếp
    for code in ("NM1", "NMQ", "KHOTONG", "VANCHUYEN", "VANCHUYEN1", "KHOCANG", "KHOCANG1", "KHOCANGQ", "TONG"):
        assert flags[code] is False, code
    nm = next(r for r in rows if r["code"] == "NM")
    assert (nm["level"], nm["sub_kind"], nm["parent_id"]) == (1, 0, env.total.id)
    assert data["subs"][0]["item_count"] == 0


def test_so_ma_dang_co_ton_cua_kho_con(env, client_as):
    from app.modules.product.model import Product

    data = _site(env, client_as)
    subs = _subs(env, data["id"])
    _bal(env, subs["NM1"], "10", "1000")
    _bal(env, subs["NM1"], "3", "300", product=env.nhan)
    _bal(env, subs["NML"], "2", "200", condition=2)
    zero = Product(code="KHT9001", name="Hết hàng", unit="Cái")
    env.db.add(zero)
    env.db.commit()
    _bal(env, subs["NM2"], "0", "0", product=zero)
    tree = client_as(env.admin).get("/api/stock/warehouse-tree").json()["data"]
    counts = {s["code"]: (s["item_count"], s["has_stock"]) for s in tree["sites"][0]["subs"]}
    assert counts["NM1"] == (2, True) and counts["NML"] == (1, True) and counts["NM2"] == (0, False)
    res = client_as(env.admin).patch(f"/api/stock/subs/{subs['NM1'].id}", json={"name": "Nguyên liệu chính"})
    assert res.json()["data"]["item_count"] == 2


def test_xep_o_trong_xuong_cuoi_va_khoa_phu_on_dinh(env, client_as):
    """Bản rà phần C mục 3: ô trống cuối cả hai chiều; trùng giá trị thì thứ tự cố định qua các trang."""
    from app.modules.product.model import Product
    from app.modules.stock.model import StockLevel

    data = _site(env, client_as)
    subs = _subs(env, data["id"])
    products = [env.chai, env.nhan]
    for i in range(4):
        product = Product(code=f"THU900{i}", name=f"Mã thử {i}", unit="Cái")
        env.db.add(product)
        products.append(product)
    env.db.commit()
    for product in products:
        _bal(env, subs["NM1"], "5", "500", product=product)
    env.db.add(StockLevel(warehouse_id=env.total.id, product_id=env.chai.id, min_qty=D("20")))   # chỉ một mã có mức
    env.db.commit()
    client = client_as(env.admin)
    for direction in ("asc", "desc"):
        items = client.get("/api/stock/total-matrix", params={"sort_by": "short_qty", "sort_dir": direction}).json()["data"]["items"]
        assert items[0]["product_code"] == env.chai.code and all(r["short_qty"] is None for r in items[1:]), direction
    pages = [client.get("/api/stock/total-matrix", params={"sort_by": "total_qty", "page_size": 2, "page": p}).json()["data"]["items"]
             for p in (1, 2, 3)]
    codes = [r["product_code"] for page in pages for r in page]
    assert sorted(codes) == sorted(p.code for p in products) and len(set(codes)) == 6


def test_so_man_7_cu_truoc_va_chieu_phieu_dang_chuyen(env, client_as):
    from kho_factory import receipt

    nm = _site(env, client_as)
    tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    nm_subs, tm_subs = _subs(env, nm["id"]), _subs(env, tm["id"])
    receipt(env, "5", "100", warehouse_id=nm_subs["NM1"].id)
    receipt(env, "3", "100", warehouse_id=nm_subs["NM1"].id)
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "4"}], warehouse_id=nm_subs["NM1"].id,
                    to_warehouse_id=env.transit_sub.id, dest_warehouse_id=tm_subs["TM1"].id)
    result = post(env, send)
    assert result.posted, [i.message for i in result.errors]
    client = client_as(env.money)
    detail = client.get(f"/api/stock/items/{env.chai.code}", params={"site_id": nm["id"]}).json()["data"]
    assert [D(str(m["balance_qty"])) for m in detail["moves"]] == [D("5"), D("8"), D("4")]   # cũ trước
    assert [t["direction"] for t in detail["transit"]] == ["out"]
    assert client.get(f"/api/stock/items/{env.chai.code}", params={"site_id": tm["id"]}).json()["data"]["transit"][0][
        "direction"] == "in"
    docs = client.get("/api/stock/transit-docs").json()["data"]["items"]
    assert [d["direction"] for d in docs] == [None]
    assert client.get("/api/stock/transit-docs", params={"site_id": tm["id"]}).json()["data"]["items"][0]["direction"] == "in"
    assert client.get("/api/stock/transit-docs", params={"site_id": env.port.id}).json()["data"]["items"] == []


def test_loc_cach_xem_kho_con_va_giu_ho_o_kho_tong(env, client_as):
    from app.modules.stock.model import StockLevel

    gc = _site(env, client_as, code="GC", name="Gia công", warehouse_type=2, supplier_id=env.supplier.id)
    subs = _subs(env, gc["id"])
    _bal(env, subs["GC1"], "10", "1000")
    _bal(env, subs["GC1"], "2", "200", product=env.nhan)
    _bal(env, subs["GCG"], "7", "0", owner_type=3, product=env.nhan)
    env.db.add(StockLevel(warehouse_id=gc["id"], product_id=env.chai.id, min_qty=D("50")))
    env.db.commit()
    client = client_as(env.admin)
    url = f"/api/stock/sites/{gc['id']}/matrix"
    rows = client.get(url, params={"sub_id": subs["GC1"].id, "short": "1"}).json()["data"]["items"]
    assert [r["product_code"] for r in rows] == [env.chai.code]
    assert client.get(url, params={"sub_id": subs["GC1"].id, "defect": "1"}).json()["data"]["items"] == []
    assert len(client.get(url, params={"sub_id": subs["GCL"].id, "defect": "1"}).json()["data"]["items"]) == 0
    held = client.get("/api/stock/total-matrix", params={"sub_kind": 4}).json()["data"]["items"]
    assert [(r["product_code"], r["held_qty"]) for r in held] == [(env.nhan.code, 7)]
    rows = client.get("/api/stock/total-matrix").json()["data"]["items"]
    nhan = next(r for r in rows if r["product_code"] == env.nhan.code)
    assert (nhan["total_qty"], nhan["held_qty"]) == (2, 7)   # giữ hộ không cộng vào kho tổng
