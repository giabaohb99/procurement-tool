"""bao-CR-810 phần A cụm (a) — mô hình kho ba cấp: tạo kho vật lý theo mẫu, khóa kho con, bảo vệ kho hệ thống, cây kho,
bảng tồn một kho vật lý, Kho tổng, tra cứu, tiền ẩn khi thiếu `stock_value.read`, tình trạng theo loại kho con, luật 43 (Giữ hộ; trước 21/12 mang số 31).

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


#  Kho con của nhà máy theo mẫu CŨ (trước plan 261216 rút gọn kho con): thêm Bao bì, Bán thành phẩm, Thành phẩm (Dùng được) và
#  Chờ kiểm sau ngăn Dùng được NM1. Dựng thẳng (bỏ qua luật *một ngăn Dùng được* của màn) để các bài cũ dùng NM2, NMQ... vẫn chạy:
#  đó đúng là trạng thái DB chưa chạy script gộp `kho_gop_ngan_dung_duoc.py`.
_LEGACY_FACTORY_SUBS = (("NM2", "Bao bì", 1, 2), ("NM3", "Bán thành phẩm", 1, 3), ("NM4", "Thành phẩm", 1, 4),
                        ("NMQ", "Chờ kiểm", 2, 5))


def _add_legacy_subs(env, site_id) -> None:
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.warehouse_admin import _new_sub

    site = env.db.get(Warehouse, site_id)
    base = site.code
    for code, name, kind, order in _LEGACY_FACTORY_SUBS:
        _new_sub(env.db, site, code=base + code[2:], name=name, kind=kind, sort_order=order, actor_id=0)
    for sub in env.db.query(Warehouse).filter(Warehouse.parent_id == site_id, Warehouse.sub_kind.in_((3, 5))):
        sub.sort_order = int(sub.sort_order or 0) + 4          # Lỗi, Hủy đứng sau như mẫu cũ
    env.db.commit()


def _site(env, client_as, *, legacy_subs: bool = True, **over):
    """Tạo kho vật lý qua API. Nhà máy tạo theo mẫu mặc định mà `legacy_subs` (mặc định) thì thêm các ngăn của mẫu cũ."""
    body = {"code": "NM", "name": "Nhà máy thử", "warehouse_type": 1, "company_id": env.company.id}
    body.update(over)
    res = client_as(env.admin).post("/api/stock/sites", json=body)
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    if legacy_subs and int(body["warehouse_type"]) == 1 and not body.get("subs"):
        _add_legacy_subs(env, data["id"])
    return data


def _subs(env, site_id):
    from app.modules.catalog.model import Warehouse

    env.db.expire_all()
    return {w.code: w for w in env.db.query(Warehouse).filter(Warehouse.parent_id == site_id).order_by(Warehouse.sort_order)}


def _bal(env, warehouse, qty, value, *, product=None, condition=1, owner_type=1, company=None, brand=None):
    from app.modules.stock.model import StockBalance

    product = product or env.chai
    env.db.add(StockBalance(company_id=(company or env.company).id, warehouse_id=warehouse.id, product_id=product.id,
                            product_code=product.code, brand_id=(brand or env.ida).id, condition=condition, owner_type=owner_type,
                            owner_id=0 if owner_type == 1 else env.supplier.id, qty=D(qty), value=D(value),
                            avg_cost=D(value) / D(qty) if D(qty) else 0))
    env.db.commit()


def test_tao_kho_vat_ly_theo_mau_ma_goi_y_va_co_cu(env, client_as):
    #  Plan 261216 rút gọn kho con mục 2.2: nhà máy chỉ còn ngăn Dùng được, Lỗi, Hủy (không còn bốn ngăn theo loại hàng, Chờ kiểm).
    data = _site(env, client_as, legacy_subs=False)
    subs = _subs(env, data["id"])
    assert list(subs) == ["NM1", "NML", "NMH"]
    assert [int(s.sub_kind) for s in subs.values()] == [1, 3, 5]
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
    data = _site(env, client_as, legacy_subs=False)
    subs = _subs(env, data["id"])
    client = client_as(env.admin)
    #  Plan 261216 rút gọn kho con: không thêm ngăn Dùng được thứ hai; thử khóa mã, loại, xóa bằng ngăn Lỗi thêm mới.
    res = client.post(f"/api/stock/sites/{data['id']}/subs", json={"name": "Lỗi phụ", "sub_kind": 3})
    assert res.status_code == 200, res.text
    extra_id = _subs(env, data["id"])["NML1"].id
    assert client.delete(f"/api/stock/subs/{extra_id}").status_code == 200
    used = subs["NM1"]
    make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "100"}], warehouse_id=used.id)
    assert client.patch(f"/api/stock/subs/{used.id}", json={"sub_kind": 3}).status_code == 400
    assert client.patch(f"/api/stock/subs/{used.id}", json={"code": "NMX"}).status_code == 400
    assert client.patch(f"/api/stock/subs/{used.id}", json={"name": "Nguyên liệu chính"}).status_code == 200
    assert client.delete(f"/api/stock/subs/{used.id}").status_code == 400


def test_n3_gan_cong_ty_lan_dau_duoc_doi_hay_bo_thi_chan(env, client_as):  # noqa: F811
    """A1 chốt 25/12: kho vật lý trống công ty, ngăn đã có phiếu: gắn công ty được, mọi ngăn kể cả ngăn đã tắt chép theo. Đổi
    A sang B, hoặc bỏ về trống, khi ngăn đã có phiếu thì vẫn 400. Chưa có phiếu thì đổi tự do như cũ."""
    data = _site(env, client_as, legacy_subs=False, company_id=None)
    subs = _subs(env, data["id"])
    assert all(not s.company_id for s in subs.values())
    client = client_as(env.admin)
    url = f"/api/stock/sites/{data['id']}"
    assert client.patch(url, json={"company_id": env.company_b.id}).status_code == 200   # chưa có phiếu: đổi tự do
    assert client.patch(url, json={"company_id": None}).status_code == 200
    make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "100"}], warehouse_id=subs["NM1"].id)
    assert client.patch(f"/api/stock/subs/{subs['NMH'].id}", json={"is_active": False}).status_code == 200
    res = client.patch(url, json={"company_id": env.company.id})
    assert res.status_code == 200, res.text
    after = _subs(env, data["id"])
    assert {s.code: s.company_id for s in after.values()} == dict.fromkeys(after, env.company.id)
    assert after["NMH"].is_active is False
    for body in ({"company_id": env.company_b.id}, {"company_id": None}):
        res = client.patch(url, json=body)
        assert res.status_code == 400 and "không đổi hay bỏ công ty" in res.json()["error"]["message"], res.text
    assert {s.company_id for s in _subs(env, data["id"]).values()} == {env.company.id}
    assert client.patch(url, json={"company_id": env.company.id, "name": "Đổi tên"}).status_code == 200   # gửi lại đúng công ty


def test_duong_cu_khong_doi_cong_ty_noi_gia_cong_loai_cua_kho_vat_ly_va_ngan(env, client_as):  # noqa: F811
    """A1 chốt 25/12: PATCH /api/warehouses không có khóa đã có phiếu và không chép công ty xuống ngăn, nên từ chối đổi công ty,
    nơi gia công, loại của kho vật lý và ngăn (chỉ sang màn Danh mục kho). Tên, bật tắt vẫn được; gửi lại đúng giá trị cũ cũng
    được; kho cũ chưa xếp (không cha) đổi như cũ."""
    data = _site(env, client_as, legacy_subs=False)
    nm1 = _subs(env, data["id"])["NM1"]
    client = client_as(env.admin)
    for wid in (data["id"], nm1.id):
        for body in ({"company_id": env.company_b.id}, {"company_id": None}, {"supplier_id": env.supplier.id},
                     {"warehouse_type": 2}):
            res = client.patch(f"/api/warehouses/{wid}", json=body)
            assert res.status_code == 400 and "màn Danh mục kho" in res.json()["error"]["message"], (wid, body, res.text)
        assert client.patch(f"/api/warehouses/{wid}", json={"name": "Đổi tên", "company_id": env.company.id}).status_code == 200
    assert {s.company_id for s in _subs(env, data["id"]).values()} == {env.company.id}
    res = client.patch(f"/api/warehouses/{env.kho.id}", json={"company_id": env.company_b.id})   # kho cũ chưa xếp
    assert res.status_code == 200, res.text


def test_kho_he_thong_khong_sua_khong_xoa(env, client_as):
    client = client_as(env.admin)
    assert client.patch(f"/api/stock/sites/{env.port.id}", json={"name": "Đổi"}).status_code in (400, 404)
    assert client.patch(f"/api/stock/subs/{env.port_sub.id}", json={"name": "Đổi"}).status_code == 400
    assert client.delete(f"/api/stock/subs/{env.transit_sub.id}").status_code == 400
    #  Bản rà cụm (a) C5: đường cũ dùng PATCH (PUT trả 405 nên bài cũ xanh giả).
    for row in (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc):
        assert client.patch(f"/api/warehouses/{row.id}", json={"name": "Đổi"}).status_code == 400, row.code
        assert client.delete(f"/api/warehouses/{row.id}").status_code == 400, row.code
    assert client.patch(f"/api/warehouses/{env.kho.id}", json={"warehouse_type": 5}).status_code == 400
    nm = _site(env, client_as)
    nm1 = _subs(env, nm["id"])["NM1"]
    assert client.patch(f"/api/warehouses/{nm1.id}", json={"warehouse_type": 2}).status_code == 400   # G2-2
    grant(env, env.admin, "warehouse", "all", ("import",))
    csv_bytes = "Mã,Tên kho,Hành động\nKHOTONG,Tổng đổi tên,\nKHOCANG,,ngừng\nKHOCANGQ,,xóa\n".encode("utf-8")
    res = client.post("/api/warehouses/import/csv", files={"file": ("kho.csv", csv_bytes, "text/csv")})
    assert res.status_code in (200, 400), res.text
    env.db.expire_all()
    assert (env.total.name, env.port.is_active, env.port_qc.is_active) == ("Kho tổng", True, True)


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
    item = client_as(env.money).get("/api/stock/lookup", params={"mode": "item", "item_role": "2"}).json()["data"]
    assert item["items"] == [] and item["sites"]   # mã thử chưa xếp loại nên lọc nguyên liệu ra rỗng


def test_tinh_trang_dong_theo_loai_kho_con_va_luat_43(env, client_as):
    from app.modules.stock.model import StockDocLine

    data = _site(env, client_as, code="GC", name="Gia công", warehouse_type=2, supplier_id=env.supplier.id)
    subs = _subs(env, data["id"])
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "3", "unit_cost": "10"}], warehouse_id=subs["GCL"].id)
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert int(line.condition) == 2          # kho con Lỗi: máy ghi tình trạng lỗi
    held = make_doc(env, 1, "NHAP_KHAC", [{"qty": "3", "unit_cost": "10"}], warehouse_id=subs["GCG"].id)
    result = post(env, held)
    assert not result.posted and any(i.rule == 43 for i in result.errors), [i.message for i in result.errors]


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
    assert "màn Danh sách kho mới" in validate_warehouse_import_row(env.db, None, {"code": "MOI", "warehouse_type": "1"})
    assert validate_warehouse_import_row(env.db, env.kho, {"code": "HL", "name": "Đổi"}) is None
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
    assert [(t["direction"], t["from_site_id"], t["to_site_id"]) for t in detail["transit"]] == [("out", nm["id"], tm["id"])]
    assert client.get(f"/api/stock/items/{env.chai.code}", params={"site_id": tm["id"]}).json()["data"]["transit"][0][
        "direction"] == "in"
    docs = client.get("/api/stock/transit-docs").json()["data"]["items"]
    assert [(d["direction"], d["from_site_id"], d["to_site_id"]) for d in docs] == [(None, nm["id"], tm["id"])]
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


def test_muc_chung_so_voi_tong_cac_thuong_hieu(env, client_as):
    """Bản rà cụm (a) C2: IDA 30, ABA 50, mức chung 60 thì không thiếu; màn 1, màn 2, Kho tổng cùng một luật."""
    from app.modules.stock.model import StockLevel

    data = _site(env, client_as)
    subs = _subs(env, data["id"])
    _bal(env, subs["NM1"], "30", "300")
    _bal(env, subs["NM1"], "50", "500", brand=env.aba)
    env.db.add(StockLevel(warehouse_id=data["id"], product_id=env.chai.id, min_qty=D("60")))
    env.db.add(StockLevel(warehouse_id=env.total.id, product_id=env.chai.id, min_qty=D("100")))
    env.db.commit()
    grant(env, env.admin, "purchase_order", "all", ("read",))
    client = client_as(env.admin)
    body = client.get(f"/api/stock/sites/{data['id']}/matrix").json()["data"]
    assert body["kpi"]["short_items"] == 0
    assert [(r["short_qty"], r["level_common"]) for r in body["items"] if r["min_qty"] is not None] == [(0, True)]
    kpi = client.get(f"/api/stock/items/{env.chai.code}", params={"site_id": data["id"]}).json()["data"]["kpi"]
    assert (kpi["min_qty"], kpi["level_common"]) == (60, True)     # ô mức màn 7 cũng ghi *mức chung*
    tree = client.get("/api/stock/warehouse-tree").json()["data"]
    assert tree["sites"][0]["short_count"] == 0
    rows = client.get("/api/stock/total-matrix").json()["data"]["items"]
    assert [(r["short_qty"], r["reorder_qty"]) for r in rows if r["min_qty"] is not None] == [(20, 20)]
    #  Mức riêng của IDA không bị mức chung ghi đè; mức chung chỉ so với các dòng chưa có mức riêng (ABA).
    env.db.add(StockLevel(warehouse_id=data["id"], product_id=env.chai.id, brand_id=env.ida.id, min_qty=D("40")))
    env.db.commit()
    items = client.get(f"/api/stock/sites/{data['id']}/matrix").json()["data"]["items"]
    by_brand = {r["brand_id"]: (r["min_qty"], r["short_qty"], r["level_common"]) for r in items}
    assert by_brand[env.ida.id] == (40, 10, False) and by_brand[env.aba.id] == (60, 10, True)
    assert client.get("/api/stock/warehouse-tree").json()["data"]["sites"][0]["short_count"] == 2
    #  N2-1: mọi thương hiệu đã có mức riêng thì bỏ qua mức chung, không sinh dòng trống.
    env.db.add(StockLevel(warehouse_id=data["id"], product_id=env.chai.id, brand_id=env.aba.id, min_qty=D("55")))
    env.db.commit()
    body = client.get(f"/api/stock/sites/{data['id']}/matrix").json()["data"]
    assert sorted((r["brand_id"], r["min_qty"], r["short_qty"], r["level_common"]) for r in body["items"]) == sorted(
        [(env.ida.id, 40, 10, False), (env.aba.id, 55, 5, False)])
    assert body["kpi"]["short_items"] == 2


def test_man_1_tru_dang_toi_va_an_so_thieu_khi_khong_xem_ton(env, client_as):
    """N-c: số mã thiếu ở màn 1 trừ cả đang tới như màn 2. G3: chỉ có `warehouse.read` thì `short_count` là null."""
    from kho_factory import receipt

    from app.modules.stock.model import StockLevel

    nm = _site(env, client_as)
    tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    nm_subs, tm_subs = _subs(env, nm["id"]), _subs(env, tm["id"])
    receipt(env, "150", "10", warehouse_id=nm_subs["NM1"].id)
    receipt(env, "60", "10", warehouse_id=tm_subs["TM1"].id)
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "60"}], warehouse_id=tm_subs["TM1"].id,
                    to_warehouse_id=env.transit_sub.id, dest_warehouse_id=nm_subs["NM1"].id)
    assert post(env, send).posted
    env.db.add(StockLevel(warehouse_id=nm["id"], product_id=env.chai.id, min_qty=D("200")))
    env.db.commit()
    client = client_as(env.admin)
    site = next(s for s in client.get("/api/stock/warehouse-tree").json()["data"]["sites"] if s["code"] == "NM")
    body = client.get(f"/api/stock/sites/{nm['id']}/matrix").json()["data"]
    assert site["short_count"] == body["kpi"]["short_items"] == 0
    keeper = make_user(env, "thu_kho_mau")
    grant(env, keeper, "warehouse", "all", ("read",))
    tree = client_as(keeper).get("/api/stock/warehouse-tree").json()["data"]
    assert all(s["short_count"] is None for s in tree["sites"]) and tree["total"]["short_count"] is None


def test_pham_vi_cong_ty_phieu_dang_chuyen_va_dmh(env, world, client_as):
    """C3, C4: người phạm vi công ty A không thấy phiếu đang vận chuyển, ĐMH, ĐMH đang về của công ty B."""
    from kho_factory import receipt
    from nhan_hang_factory import make_po

    from app.modules.company.model import Company

    env.company = env.db.query(Company).filter(Company.id == world.co["A"]).one()
    env.company_b = env.db.query(Company).filter(Company.id == world.co["B"]).one()
    nm = _site(env, client_as)
    tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    nm_subs, tm_subs = _subs(env, nm["id"]), _subs(env, tm["id"])
    receipt(env, "9", "10", warehouse_id=tm_subs["TM1"].id, company_id=env.company_b.id)
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "5"}], company_id=env.company_b.id, warehouse_id=tm_subs["TM1"].id,
                    to_warehouse_id=env.transit_sub.id, dest_warehouse_id=nm_subs["NM1"].id)
    assert post(env, send).posted
    make_po(env, company_id=env.company_b.id, warehouse="NM", deliveries=((40, 0, None),))
    from app.modules.purchase_order.model import POItem

    env.db.query(POItem).update({"qty_remaining": 40})
    env.db.commit()
    a1 = world.actor("a1")
    for entity in ("stock", "stock_value", "purchase_order", "payment_request"):
        a1.grant(entity, "company", actions=("read",))
    grant(env, env.admin, "purchase_order", "all", ("read",))
    mine, boss = client_as(a1), client_as(env.admin)
    assert mine.get("/api/stock/transit-docs").json()["data"]["items"] == []
    assert len(boss.get("/api/stock/transit-docs").json()["data"]["items"]) == 1
    row = mine.get(f"/api/stock/sites/{nm['id']}/matrix").json()["data"]
    assert row["items"] == [] or all(r["arriving_qty"] == 0 and r["incoming_qty"] == 0 for r in row["items"])
    assert row["kpi"]["arriving_docs"] == 0
    boss_rows = boss.get(f"/api/stock/sites/{nm['id']}/matrix").json()["data"]["items"]
    assert [(r["arriving_qty"], r["incoming_qty"]) for r in boss_rows] == [(5, 40)]
    total = mine.get("/api/stock/total-matrix", params={"company_id": env.company.id}).json()["data"]["items"]
    assert all(r["incoming_qty"] == 0 for r in total)
    detail = mine.get(f"/api/stock/items/{env.chai.code}", params={"company_id": env.company.id}).json()["data"]
    assert detail["purchase_orders"] in ([], None) and detail["transit"] == []


def test_ton_kho_con_tra_han_dung_cua_lo(env, client_as):
    """Thiết kế lô 08 mục 3.3 (cụm D): dòng tồn của kho con trả `exp_date` của lô để màn hiện cột Hạn dùng cạnh cột Lô."""
    from datetime import date

    from kho_factory import receipt

    from app.modules.stock import lot_service

    nm = _site(env, client_as)
    sub = _subs(env, nm["id"])["NM1"]
    lot = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "B0910", "exp_date": date(2027, 1, 10)}])[0]
    receipt(env, "2", "10", warehouse_id=sub.id, line={"lot_id": lot.id})
    receipt(env, "3", "10", warehouse_id=sub.id)
    rows = client_as(env.admin).get(f"/api/stock/sites/{nm['id']}/matrix", params={"sub_id": sub.id}).json()["data"]["items"]
    assert sorted((r["lot_code"], r["exp_date"]) for r in rows) == [("", None), ("B0910", "2027-01-10")]


def test_tra_cuu_theo_kho_con_khong_cong_huy_vao_gia_tri(env, client_as):
    """N-f: `lookup?mode=sub` không cộng giá trị kho con Hủy vào `total_value`, khớp `mode=item`."""
    data = _site(env, client_as)
    subs = _subs(env, data["id"])
    _bal(env, subs["NM1"], "10", "1000")
    _bal(env, subs["NMH"], "7", "70", condition=2)
    client = client_as(env.money)
    by_sub = client.get("/api/stock/lookup", params={"mode": "sub"}).json()["data"]["kpi"]
    by_item = client.get("/api/stock/lookup", params={"mode": "item"}).json()["data"]["kpi"]
    assert by_sub["total_value"] == by_item["total_value"] == 1000 and by_sub["scrap_value"] == 70


def test_ghi_phieu_doc_loai_theo_kho_cha(env, client_as):
    """N-a: DB chạy `stock815` bản cũ (kho con VANCHUYEN1 loại 0): hàng lỗi gửi đi vẫn giữ tình trạng lỗi, hàng của khách không
    bị luật 31 chặn, vì loại địa điểm đọc theo kho cha."""
    from app.modules.stock.model import StockDocLine

    env.transit_sub.warehouse_type = 0
    env.db.commit()
    gc = _site(env, client_as, code="GC", name="Gia công", warehouse_type=2, supplier_id=env.supplier.id)
    tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    subs, tm_subs = _subs(env, gc["id"]), _subs(env, tm["id"])
    from kho_factory import receipt

    receipt(env, "4", "10", warehouse_id=subs["GCL"].id)
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "4"}], warehouse_id=subs["GCL"].id, to_warehouse_id=env.transit_sub.id,
                    dest_warehouse_id=tm_subs["TM1"].id)
    result = post(env, send)
    assert result.posted, [i.message for i in result.errors]
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == send.id).one()
    assert (int(line.condition), int(line.to_condition)) == (2, 2)


def test_so_man_7_trang_moi_nhat_truoc_kem_ton_dau_trang(env, client_as):
    """Rà phần C vòng 2 mục 1: trang 1 là các dòng mới nhất của kỳ, trong trang cũ trước; mỗi trang có tồn đầu của trang."""
    from kho_factory import receipt

    nm = _site(env, client_as)
    sub = _subs(env, nm["id"])["NM1"]
    for qty in ("1", "2", "3", "4", "5"):
        receipt(env, qty, "10", warehouse_id=sub.id)
    client = client_as(env.money)
    url = f"/api/stock/items/{env.chai.code}"
    pages = [client.get(url, params={"site_id": nm["id"], "page_size": 2, "page": p}).json()["data"] for p in (1, 2, 3)]
    assert [[D(str(m["in_qty"])) for m in p["moves"]] for p in pages] == [[D(4), D(5)], [D(2), D(3)], [D(1)]]
    assert [D(str(p["moves_opening_qty"])) for p in pages] == [D(6), D(1), D(0)]
    assert [D(str(m["balance_qty"])) for m in pages[0]["moves"]] == [D(10), D(15)]
    assert pages[0]["moves_total"] == 5 and pages[0]["moves"][0]["id"] < pages[0]["moves"][1]["id"]
    assert pages[0]["moves_opening_value"] == 60


def test_tra_cuu_theo_kho_con_loc_thieu_loi_cho_kiem(env, client_as):
    """Màn 8 cách xem kho con: `short`, `defect`, `pending_qc` áp như màn 2; `kpi.short_items` đếm đúng."""
    from app.modules.stock.model import StockLevel

    data = _site(env, client_as)
    subs = _subs(env, data["id"])
    _bal(env, subs["NM1"], "10", "1000")
    _bal(env, subs["NM1"], "5", "500", product=env.nhan)
    _bal(env, subs["NML"], "2", "200", condition=2)
    _bal(env, subs["NMQ"], "3", "300", product=env.nhan, condition=3)
    env.db.add(StockLevel(warehouse_id=data["id"], product_id=env.chai.id, min_qty=D("50")))
    env.db.commit()
    client = client_as(env.admin)

    def codes(**params):
        body = client.get("/api/stock/lookup", params={"mode": "sub", **params}).json()["data"]
        return sorted((r["product_code"], r["sub_id"]) for r in body["items"]), body["kpi"]["short_items"]

    assert codes(short=1) == (sorted([(env.chai.code, subs["NM1"].id), (env.chai.code, subs["NML"].id)]), 1)
    assert codes(defect=1)[0] == [(env.chai.code, subs["NML"].id)]
    assert codes(pending_qc=1)[0] == [(env.nhan.code, subs["NMQ"].id)]
    assert codes()[1] == 1


def test_ton_kho_con_kem_phieu_va_ly_do_lan_vao_gan_nhat(env, client_as):
    """05-man-hinh D6: cách xem kho con trả số phiếu và lý do của lần vào gần nhất của mỗi dòng tồn."""
    from kho_factory import receipt

    from app.modules.stock.model import StockDoc, StockReason

    nm = _site(env, client_as)
    sub = _subs(env, nm["id"])["NM1"]
    receipt(env, "2", "10", warehouse_id=sub.id)
    last = receipt(env, "3", "10", warehouse_id=sub.id)
    env.db.expire_all()
    doc = env.db.get(StockDoc, last.id)
    reason = env.db.get(StockReason, doc.reason_id).name
    rows = client_as(env.admin).get(f"/api/stock/sites/{nm['id']}/matrix", params={"sub_id": sub.id}).json()["data"]["items"]
    assert [(r["last_in_doc_id"], r["last_in_doc_code"], r["last_in_reason"]) for r in rows] == [
        (doc.id, doc.doc_no or doc.code, reason)]
    #  Agent 4 mở phiếu chuyển Lỗi / Hủy từ một dòng tồn: dòng mang đủ khóa tồn (công ty, lô, chủ hàng).
    assert [(r["company_id"], r["lot_id"], r["owner_id"]) for r in rows] == [(env.company.id, None, 0)]


def test_phieu_lan_vao_gan_nhat_khong_lo_cong_ty_khac_o_kho_con_he_thong(env, world, client_as):
    """C6 bản rà vòng 2: kho con hệ thống chứa hàng nhiều công ty; số phiếu lần vào gần nhất chỉ lấy phiếu của công ty người xem thấy."""
    from kho_factory import receipt

    from app.modules.company.model import Company

    env.company = env.db.query(Company).filter(Company.id == world.co["A"]).one()
    env.company_b = env.db.query(Company).filter(Company.id == world.co["B"]).one()
    mine = receipt(env, "5", "10", warehouse_id=env.port_sub.id)
    receipt(env, "7", "10", warehouse_id=env.port_sub.id, company_id=env.company_b.id)
    a1 = world.actor("a1")
    a1.grant("stock", "company", actions=("read",))
    client = client_as(a1)
    rows = client.get("/api/stock/lookup", params={"mode": "sub"}).json()["data"]["items"]
    assert [(r["qty"], r["last_in_doc_id"]) for r in rows] == [(5, mine.id)]
    detail = client.get(f"/api/stock/items/{env.chai.code}").json()["data"]
    assert [s["last_in_doc_id"] for s in detail["subs"]] == [mine.id]


def test_dong_con_tren_duong_tinh_theo_tung_dong_gui(env, client_as):
    """N2-3: phiếu nhận đủ dòng này, thiếu dòng kia thì dòng thiếu vẫn còn trên đường. Từ phase-02 phần A phiếu nhận chỉ lập
    qua đường *Nhận hàng* (lập tay ra khỏi Đang vận chuyển bị chặn; nhận vượt một dòng bị luật 23 chặn)."""
    from kho_factory import receipt

    from app.modules.stock import transit_receive_service
    from app.modules.stock.model import StockDocLine
    from app.modules.stock.schema import TransitReceiveIn

    nm = _site(env, client_as)
    tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    nm1, tm1 = _subs(env, nm["id"])["NM1"], _subs(env, tm["id"])["TM1"]
    receipt(env, "15", "10", warehouse_id=nm1.id)
    receipt(env, "10", "10", warehouse_id=nm1.id, line={"product_id": env.nhan.id})
    ida = {"to_brand_id": env.ida.id}
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "10", **ida}, {"qty": "10", "product_id": env.nhan.id, **ida}], warehouse_id=nm1.id,
                    dest_warehouse_id=tm1.id)
    assert post(env, send).posted
    other = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "5", **ida}], warehouse_id=nm1.id, dest_warehouse_id=tm1.id)
    assert post(env, other).posted
    line_ids = [ln.id for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == send.id).order_by(StockDocLine.line_no)]
    data = TransitReceiveIn(to_sub_id=tm1.id, lines=[{"line_id": line_ids[0], "usable_qty": "10"},
                                                     {"line_id": line_ids[1], "usable_qty": "8", "shortage_action": 1}])
    result = transit_receive_service.receive(env.db, send.id, data, 102)
    assert result.posted, [i.message for i in result.errors]
    env.db.commit()
    docs = {d["id"]: d["item_count"] for d in client_as(env.admin).get("/api/stock/transit-docs").json()["data"]["items"]}
    assert docs == {send.id: 1, other.id: 1}
    detail = client_as(env.admin).get(f"/api/stock/items/{env.nhan.code}", params={"site_id": tm["id"]}).json()["data"]
    assert [(t["doc_id"], t["qty"]) for t in detail["transit"]] == [(send.id, 2)]


def test_thieu_quyen_dmh_thi_dmh_dang_ve_va_can_dat_them_la_null(env, client_as):
    """N2-5: người chỉ có `stock.read` thấy *ĐMH đang về*, *Cần đặt thêm* là null kèm `can_see_incoming` = false."""
    from nhan_hang_factory import make_po

    from app.modules.purchase_order.model import POItem
    from app.modules.stock.model import StockLevel

    data = _site(env, client_as)
    _bal(env, _subs(env, data["id"])["NM1"], "30", "300")
    env.db.add(StockLevel(warehouse_id=env.total.id, product_id=env.chai.id, min_qty=D("100")))
    make_po(env, warehouse="NM", deliveries=((50, 0, None),))
    env.db.query(POItem).update({"qty_remaining": 50})
    env.db.commit()
    grant(env, env.money, "purchase_order", "all", ("read",))
    seen = client_as(env.money).get("/api/stock/total-matrix").json()["data"]
    row = seen["items"][0]
    assert seen["can_see_incoming"] is True and (row["short_qty"], row["incoming_qty"], row["reorder_qty"]) == (70, 50, 20)
    blind = client_as(env.admin).get("/api/stock/total-matrix", params={"incoming": 1}).json()["data"]
    row = blind["items"][0]
    assert blind["can_see_incoming"] is False and (row["short_qty"], row["incoming_qty"], row["reorder_qty"]) == (70, None, None)
    kpi = client_as(env.admin).get(f"/api/stock/items/{env.chai.code}").json()["data"]
    assert (kpi["can_see_incoming"], kpi["kpi"]["incoming_qty"], kpi["kpi"]["reorder_qty"]) == (False, None, None)


def test_muc_chung_khi_ma_chua_co_ton_va_dong_chi_giu_ho(env, client_as):
    """N3-1: mã chưa có dòng tồn, có mức riêng IDA lẫn mức chung: vẫn áp mức chung (dòng không thương hiệu).
    G3-2: dòng chỉ có hàng giữ hộ không mang mức chung."""
    from app.modules.stock.model import StockLevel

    data = _site(env, client_as)
    env.db.add(StockLevel(warehouse_id=data["id"], product_id=env.chai.id, brand_id=env.ida.id, min_qty=D("40")))
    env.db.add(StockLevel(warehouse_id=data["id"], product_id=env.chai.id, min_qty=D("60")))
    env.db.commit()
    client = client_as(env.admin)

    def levels():
        rows = client.get(f"/api/stock/sites/{data['id']}/matrix").json()["data"]["items"]
        return sorted(((r["brand_id"] or 0), r["min_qty"], r["short_qty"], r["level_common"]) for r in rows if r["min_qty"] is not None)

    assert levels() == [(0, 60, 60, True), (env.ida.id, 40, 40, False)]
    #  Hàng giữ hộ của ABA ở kho con Giữ hộ (nơi gia công có kho con Giữ hộ): mức chung không gắn vào dòng đó.
    gc = _site(env, client_as, code="GC", name="Gia công", warehouse_type=2, supplier_id=env.supplier.id)
    env.db.add(StockLevel(warehouse_id=gc["id"], product_id=env.chai.id, min_qty=D("50")))
    env.db.commit()
    _bal(env, _subs(env, gc["id"])["GCG"], "7", "0", owner_type=3, brand=env.aba)
    rows = client.get(f"/api/stock/sites/{gc['id']}/matrix").json()["data"]["items"]
    by_brand = {r["brand_id"]: (r["held_qty"], r["min_qty"], r["level_common"]) for r in rows}
    assert by_brand == {env.aba.id: (7, None, False), None: (0, 50, True)}


def test_dong_ton_kho_con_tra_ten_chu_hang_theo_loai(env, client_as):
    """A1 chốt 15/12: `owner_name` theo `owner_type` — của mình: tên công ty của dòng; của nơi gia công: tên nhà cung cấp gia
    công; của khách (chưa có danh mục) hoặc id không tra được: trống. Hai dòng Giữ hộ khác chủ hàng có tên khác nhau."""
    from app.modules.stock.model import StockBalance
    from app.modules.supplier.model import Supplier

    gc = _site(env, client_as, code="GC", name="Gia công", warehouse_type=2, supplier_id=env.supplier.id)
    subs = _subs(env, gc["id"])
    other = Supplier(code="GC2", name="Xưởng gia công thứ hai")
    env.db.add(other)
    env.db.commit()
    _bal(env, subs["GCG"], "7", "0", owner_type=3, product=env.nhan)                  # chủ hàng là env.supplier
    for owner_type, owner_id in ((3, other.id), (2, 55), (3, 999999)):
        env.db.add(StockBalance(company_id=env.company.id, warehouse_id=subs["GCG"].id, product_id=env.nhan.id,
                                product_code=env.nhan.code, brand_id=env.ida.id, condition=1, owner_type=owner_type,
                                owner_id=owner_id, qty=D(1), value=D(0), avg_cost=D(0)))
    env.db.commit()
    _bal(env, subs["GC1"], "10", "1000")
    url = f"/api/stock/sites/{gc['id']}/matrix"
    rows = client_as(env.admin).get(url, params={"sub_id": subs["GCG"].id}).json()["data"]["items"]
    names = {(r["owner_type"], r["owner_id"], r["company_id"]): r["owner_name"] for r in rows}
    assert names == {(3, env.supplier.id, env.company.id): env.supplier.name, (3, other.id, env.company.id): other.name,
                     (2, 55, env.company.id): "", (3, 999999, env.company.id): ""}
    own = client_as(env.admin).get(url, params={"sub_id": subs["GC1"].id}).json()["data"]["items"]
    assert [(r["owner_type"], r["owner_name"]) for r in own] == [(1, env.company.name)]


def test_n12_dmh_ngoai_te_quy_doi_vnd_va_chi_phieu_nhap_cua_ma(env, client_as):
    """N12 (chạy thử demo 21/12): bảng *Đơn mua hàng có mã này* ghi giá nguyên tệ (0,72 USD hiện thành 1) và liệt kê cả phiếu
    nhập của mã khác cùng đơn. Giá và thành tiền phải quy ra đồng (giá x tỷ giá, `base_amount`); chỉ phiếu có dòng mã này."""
    from nhan_hang_factory import make_po

    from app.modules.purchase_order.model import POItem
    from app.modules.stock.model import StockDoc

    po, item, _ = make_po(env, qty=5000, price=0.72, deliveries=((4000, 4000, None),))
    item.currency, item.exchange_rate, item.amount, item.base_amount = "USD", 26150, 3600, 94140000
    env.db.add(POItem(po_id=po.id, product_code=env.nhan.code, product_name=env.nhan.name, unit="Cái", qty_order=3000,
                      price=0.91, currency="USD", exchange_rate=26150, amount=2730, base_amount=71389500, created_by=999))
    env.db.commit()
    own = make_doc(env, 1, "NHAP_MUA", [{"qty": "4000"}], source_type=1, source_id=po.id)
    other = make_doc(env, 1, "NHAP_MUA", [{"qty": "3000", "product_id": env.nhan.id}], source_type=1, source_id=po.id)
    for name in ("stock_value", "purchase_order", "payment_request"):
        grant(env, env.admin, name, "all", ("read",))

    detail = client_as(env.admin).get(f"/api/stock/items/{env.chai.code}").json()["data"]

    (row,) = detail["purchase_orders"]
    assert (D(str(row["unit_price"])), D(str(row["amount"]))) == (D("18828"), D("94140000")), row
    codes = {r["code"] for r in row["receipts"]}
    own_code, other_code = (env.db.get(StockDoc, d.id) for d in (own, other))
    assert (own_code.doc_no or own_code.code) in codes and (other_code.doc_no or other_code.code) not in codes, row["receipts"]



def test_con_ve_cua_tung_dmh_cong_lai_bang_the_dmh_dang_ve(env, client_as):
    """S-VE (soát dev 22/12, BTPM0126: thẻ 5.300, cộng cột *Còn về* 6.300): đơn đã hoàn thành, dòng tạm ngưng, dòng hủy vẫn liệt
    kê kèm nhãn nhưng *Còn về* là 0; xem tại một kho thì chỉ đơn giao về kho đó; dòng còn về luôn có đủ dù đã quá 20 đơn mới hơn."""
    from nhan_hang_factory import make_po

    from app.modules.catalog.model import Warehouse

    hl = _site(env, client_as, code="KVE", name="Kho nhận hàng")
    other = _site(env, client_as, code="KVX", name="Kho khác")
    sub = next(iter(_subs(env, hl["id"]).values()))
    site_code, other_code = (env.db.get(Warehouse, s["id"]).code for s in (hl, other))

    def order(remaining, *, warehouse=site_code, progress="ordered", status="approved", received=0):
        po, item, _ = make_po(env, qty=1000, warehouse=warehouse, status=status, deliveries=())
        item.qty_received, item.qty_remaining, item.progress_status = received, remaining, progress
        env.db.commit()
        return po.code

    oldest_open = order(5000)                                        # cũ nhất, vẫn phải có mặt
    in_sub = order(300, warehouse=sub.code)                          # giao thẳng về kho con của kho
    done = order(1000, status="completed", received=0)
    paused = order(70, progress="paused")
    dropped = order(80, progress="cancelled")
    elsewhere = order(40, warehouse=other_code)
    for _ in range(21):
        order(0, progress="received", received=1000)
    over = order(-5, received=1005)                                  # nhận dư: không trừ vào phần còn về
    draft = order(9, status="draft")
    for name in ("stock_value", "purchase_order", "payment_request"):
        grant(env, env.admin, name, "all", ("read",))

    def detail(**params):
        return client_as(env.admin).get(f"/api/stock/items/{env.chai.code}", params=params).json()["data"]

    for params, expected in (({}, D(5340)), ({"site_id": hl["id"]}, D(5300)), ({"site_id": other["id"]}, D(40))):
        data = detail(**params)
        assert D(str(data["kpi"]["incoming_qty"])) == expected, params
        assert sum(D(str(r["remaining_qty"])) for r in data["purchase_orders"]) == expected, params

    rows = {r["po_code"]: r for r in detail(site_id=hl["id"])["purchase_orders"]}
    assert {oldest_open, in_sub, over} <= set(rows) and not {elsewhere, draft} & set(rows)
    assert rows[over]["closed_label"] == "" and D(str(rows[over]["remaining_qty"])) == 0
    assert rows[oldest_open]["closed_label"] == ""
    assert len({r["po_item_id"] for r in rows.values()}) == len(rows)

    #  Nhãn của đơn đã đóng: thu gọn dữ liệu bằng mã khác để ba dòng đó nằm trong 20 dòng gần nhất.
    from app.modules.purchase_order.model import POItem, PurchaseOrder
    ids = [po.id for po in env.db.query(PurchaseOrder).filter(PurchaseOrder.code.in_((done, paused, dropped)))]
    env.db.query(POItem).filter(POItem.po_id.in_(ids)).update({"product_code": env.nhan.code}, synchronize_session=False)
    env.db.commit()
    data = client_as(env.admin).get(f"/api/stock/items/{env.nhan.code}").json()["data"]
    assert {r["po_code"]: (r["closed_label"], D(str(r["remaining_qty"]))) for r in data["purchase_orders"]} == {
        done: ("Hoàn thành", D(0)), paused: ("Tạm ngưng", D(0)), dropped: ("Hủy đơn", D(0))}
    assert not data["kpi"]["incoming_qty"]
