"""bao-CR-810, kiểm thử lần 2 N3 (chủ dự án chốt 15/12/2026): script dời dòng tồn chưa có thương hiệu
`scripts/kho_doi_ton_chua_thuong_hieu.py`.

- Mã HH về kho HH, mã khác về kho còn lại; kho con đến là kho con nhận mặc định theo phân loại hàng, không có thì kho con Dùng
  được đầu tiên; dòng đã ở kho vật lý đích giữ kho con, chỉ đổi thương hiệu.
- Thương hiệu đến DEGO cho mọi mã; ghi bằng phiếu chuyển qua hàm xác nhận chung.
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


def _setup(env):
    """Nhóm *Bao bì* gắn kho con NM2; mã HH thuộc nhóm đó, mã HH2 không nhóm, mã thường ở TM1 đã ở kho đích TM."""
    from app.modules.catalog.model import ItemGroup, WarehouseItemGroup
    from app.modules.product.model import ProductBrand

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


def test_kho_con_nhan_mac_dinh_theo_phan_loai_roi_dung_duoc_dau_tien(env):
    from app.modules.stock.warehouse_tree import default_receiving_sub

    group, _, _ = _setup(env)
    assert default_receiving_sub(env.db, env.nm, group.id).id == env.subs["NM2"].id
    assert default_receiving_sub(env.db, env.nm, None).id == env.subs["NM1"].id
    assert default_receiving_sub(env.db, env.nm, 999999).id == env.subs["NM1"].id


def test_chay_thu_chon_kho_den(env):
    from scripts import kho_doi_ton_chua_thuong_hieu as script
    from app.modules.catalog.model import Warehouse

    _setup(env)
    nm, tm = env.db.get(Warehouse, env.nm), env.db.get(Warehouse, env.tm)
    moves, skipped = script.plan_moves(env.db, nm, tm)
    assert {m.product_code: m.to_code for m in moves} == {"HH0001": "NM2", "hh0002": "NM1", env.chai.code: "TM1"}
    assert all(m.from_code == "TM1" for m in moves) and skipped == []
    assert len(script.group_moves(moves)) == 3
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
    assert ("HH0001", env.subs["NM2"].id, dego) in rows and rows[("HH0001", env.subs["NM2"].id, dego)].qty == D(4)
    assert rows[("HH0001", env.subs["NM2"].id, dego)].value == D(400)
    assert ("hh0002", env.subs["NM1"].id, dego) in rows
    assert (env.chai.code, env.subs["TM1"].id, dego) in rows
    assert not any(brand is None for (_, _, brand) in rows)
    docs = env.db.query(StockDoc).filter(StockDoc.doc_type == int(StockDocType.TRANSFER)).all()
    assert len(docs) == 3 and all(int(d.status) == int(StockDocStatus.POSTED) for d in docs)
    assert script.plan_moves(env.db, env.db.get(Warehouse, env.nm), env.db.get(Warehouse, env.tm)) == ([], [])
