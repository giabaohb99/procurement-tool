"""bao-CR-810, kiểm thử lần 2 N3 (chủ dự án chốt 15/12/2026): script dời dòng tồn chưa có thương hiệu
`scripts/kho_doi_ton_chua_thuong_hieu.py`.

- Mã HH về kho HH, mã khác về kho còn lại; kho con đến là ngăn Dùng được đang dùng của kho vật lý (plan 261216 rút gọn kho con:
  không còn chọn theo phân loại hàng khai ở kho con); dòng đã ở kho vật lý đích giữ kho con, chỉ đổi thương hiệu.
- Thương hiệu đến DEGO cho mọi mã; ghi bằng phiếu chuyển qua hàm xác nhận chung. Khác kho vật lý thì gửi qua Đang vận chuyển rồi
  nhận ngay (bản rà tích hợp 16/12/2026).
"""
from decimal import Decimal

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from test_pham_vi_cua_minh_theo_kho_cr810 import env  # noqa: F401

D = Decimal


def _product(env, code, group_id=None):
    from app.modules.product.model import Product

    product = Product(code=code, name=f"Mã {code}", unit="Cái", item_group_id=group_id)
    env.db.add(product)
    env.db.commit()
    return product


def _null_brand(env, sub, product, qty, value):
    from app.modules.stock.model import StockBalance

    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=env.subs[sub].id, product_id=product.id,
                            product_code=product.code, brand_id=None, condition=1, owner_type=1, owner_id=0,
                            qty=D(qty), value=D(value), avg_cost=D(value) / D(qty)))
    env.db.commit()


def _transit(env):
    """Kho Đang vận chuyển và một kho con (migration `stock815` dựng; SQLite của bài kiểm không chạy migration)."""
    from app.modules.catalog.model import Warehouse

    site = Warehouse(code="VANCHUYEN", name="Đang vận chuyển", address="", level=1, sub_kind=0, warehouse_type=4,
                     parent_id=env.total.id, is_group=True, uses_stock_ledger=False, is_active=True)
    env.db.add(site)
    env.db.flush()
    env.db.add(Warehouse(code="VANCHUYEN1", name="Hàng đang đi đường", address="", level=2, sub_kind=0, warehouse_type=4,
                         parent_id=site.id, is_group=False, uses_stock_ledger=True, is_active=True))
    env.db.commit()


def _setup(env):
    """Nhóm *Bao bì* gắn kho con NM2 (bảng cũ, máy không đọc nữa); mã HH thuộc nhóm đó, mã HH2 không nhóm, mã thường ở TM1 đã ở kho đích TM."""
    from app.modules.catalog.model import ItemGroup, WarehouseItemGroup
    from app.modules.product.model import ProductBrand

    _transit(env)
    group = ItemGroup(code="PLT1", name="Bao bì thử")
    env.db.add_all([group, ProductBrand(code="DEGO", name="DEGO", default_company_id=env.company.id)])
    env.db.flush()
    env.db.add(WarehouseItemGroup(warehouse_id=env.subs["NM2"].id, item_group_id=group.id))
    env.db.commit()
    hh = _product(env, "HH0001", group.id)
    hh2 = _product(env, "hh0002")
    _null_brand(env, "TM1", hh, 4, 400)
    _null_brand(env, "TM1", hh2, 2, 200)
    _null_brand(env, "TM1", env.chai, 3, 300)                     # mã thường đã ở kho vật lý TM: chỉ đổi thương hiệu
    return group, hh, hh2


def test_kho_con_nhan_mac_dinh_luon_la_ngan_dung_duoc_dau(env):
    #  Phân loại *Bao bì thử* vẫn gắn NM2 ở bảng cũ nhưng máy không đọc nữa: mọi mã về ngăn Dùng được đứng đầu NM1.
    from app.modules.stock.warehouse_tree import default_receiving_sub

    group, _, _ = _setup(env)
    assert default_receiving_sub(env.db, env.nm, group.id).id == env.subs["NM1"].id
    assert default_receiving_sub(env.db, env.nm, None).id == env.subs["NM1"].id
    assert default_receiving_sub(env.db, env.nm, 999999).id == env.subs["NM1"].id


def test_chay_thu_chon_kho_den(env):
    from scripts import kho_doi_ton_chua_thuong_hieu as script
    from app.modules.catalog.model import Warehouse

    _setup(env)
    nm, tm = env.db.get(Warehouse, env.nm), env.db.get(Warehouse, env.tm)
    moves, skipped = script.plan_moves(env.db, nm, tm)
    assert {m.product_code: m.to_code for m in moves} == {"HH0001": "NM1", "hh0002": "NM1", env.chai.code: "TM1"}
    assert all(m.from_code == "TM1" for m in moves) and skipped == []
    assert len(script.group_moves(moves)) == 2                  # HH0001 và hh0002 chung một phiếu TM1 -> NM1
    assert script.find_site(env.db, "TM").id == env.tm and script.find_site(env.db, str(env.nm)).id == env.nm


def test_apply_ghi_phieu_chuyen_thuong_hieu_dego(env):
    from scripts import kho_doi_ton_chua_thuong_hieu as script
    from app.core.stock_codes import StockDocStatus, StockDocType
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.model import StockBalance, StockDoc
    from app.modules.stock.receipt_brand import find_default_brand_id

    _setup(env)
    assert script.run(env.db, str(env.nm), "TM", True, env.admin.id) == 0
    dego = find_default_brand_id(env.db)
    rows = {(b.product_code, b.warehouse_id, b.brand_id): b for b in env.db.query(StockBalance).filter(StockBalance.qty != 0)}
    assert ("HH0001", env.subs["NM1"].id, dego) in rows and rows[("HH0001", env.subs["NM1"].id, dego)].qty == D(4)
    assert rows[("HH0001", env.subs["NM1"].id, dego)].value == D(400)
    assert ("hh0002", env.subs["NM1"].id, dego) in rows
    assert (env.chai.code, env.subs["TM1"].id, dego) in rows
    assert not any(brand is None for (_, _, brand) in rows)
    #  Nhóm khác kho vật lý đi hai bước (phiếu gửi + phiếu nhận), nhóm cùng kho vật lý một phiếu; không còn hàng đang đi.
    docs = env.db.query(StockDoc).filter(StockDoc.doc_type == int(StockDocType.TRANSFER)).all()
    assert len(docs) == 3 and all(int(d.status) == int(StockDocStatus.POSTED) for d in docs)
    transit_sub = env.db.query(Warehouse).filter(Warehouse.code == "VANCHUYEN1").one()
    assert not env.db.query(StockBalance).filter(StockBalance.warehouse_id == transit_sub.id, StockBalance.qty != 0).all()
    assert script.plan_moves(env.db, env.db.get(Warehouse, env.nm), env.db.get(Warehouse, env.tm)) == ([], [])


def test_dong_ton_tra_ngan_va_kho_vat_ly_cho_tab_ton_kho_cua_san_pham(env, client_as):  # noqa: F811
    """Bản rà tích hợp N3 (16/12/2026): `GET /api/stock/balances` trả `site_name`, `site_kind`, `bucket` theo luật màn Tồn kho,
    hàng giữ hộ và hàng ở Đang vận chuyển không mang ngăn *dùng được* của kho thường."""
    from app.core.stock_codes import SubWarehouseKind
    from app.modules.catalog.model import Warehouse
    from nhan_hang_factory import grant

    from app.modules.stock.model import StockBalance

    _transit(env)
    defect = next(w for w in env.subs.values() if w.parent_id == env.nm and int(w.sub_kind) == int(SubWarehouseKind.DEFECT))
    road = env.db.query(Warehouse).filter(Warehouse.code == "VANCHUYEN1").one()
    _null_brand(env, "NM1", env.chai, 5, 500)
    for warehouse in (defect, road):
        env.subs[warehouse.code] = warehouse
        _null_brand(env, warehouse.code, env.chai, 2, 200)
    #  Hàng giữ hộ cho khách nằm ở kho con Dùng được: chủ hàng quyết định ngăn.
    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=env.subs["NM2"].id, product_id=env.chai.id,
                            product_code=env.chai.code, brand_id=None, condition=1, owner_type=2, owner_id=9,
                            qty=D(3), value=D(0), avg_cost=D(0)))
    env.db.commit()
    grant(env, env.admin, "stock", "all", ("read",))
    items = client_as(env.admin).get("/api/stock/balances", params={"product_id": env.chai.id}).json()["data"]["items"]
    got = {i["warehouse_id"]: (i["site_kind"], i["bucket"]) for i in items}
    assert got[env.subs["NM1"].id] == ("site", "usable")
    assert got[defect.id] == ("site", "defect")
    assert got[env.subs["NM2"].id] == ("site", "held")
    assert got[road.id][0] == "transit"
    assert {i["site_name"] for i in items if i["warehouse_id"] == env.subs["NM1"].id} == {"Kho NM"}


def test_chay_thu_bo_qua_hang_dang_di_duong(env):
    """Bản rà mã 16/12 mục 5: dòng tồn chưa thương hiệu nằm ở kho Đang vận chuyển không lập phiếu (phiếu chuyển từ đó sẽ lỗi
    400 và làm script dừng giữa chừng); in vào danh sách bỏ qua."""
    from scripts import kho_doi_ton_chua_thuong_hieu as script
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.model import StockBalance

    _setup(env)
    road = env.db.query(Warehouse).filter(Warehouse.code == "VANCHUYEN1").one()
    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=road.id, product_id=env.chai.id, product_code=env.chai.code,
                            brand_id=None, condition=1, owner_type=1, owner_id=0, qty=D(5), value=D(50), avg_cost=D(10)))
    env.db.commit()
    moves, skipped = script.plan_moves(env.db, env.db.get(Warehouse, env.nm), env.db.get(Warehouse, env.tm))
    assert all(m.from_code != "VANCHUYEN1" for m in moves) and len(moves) == 3
    assert len(skipped) == 1 and "đi đường" in skipped[0]
