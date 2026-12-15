"""bao-CR-810 — Kho sản xuất: đường đọc loại nhập xuất và tồn kho hiện tại (màn M4), phạm vi và che giá theo công ty."""
from decimal import Decimal as D

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import build_stock_env, make_doc, post, receipt


def _grant(world, key, *, value_scope=None, stock_scope="company", doc=False):
    actor = world.actor(key)
    actor.grant("stock", stock_scope, actions=("read",))
    if value_scope:
        actor.grant("stock_value", value_scope, actions=("read",))
    if doc:
        actor.grant("stock_doc", "company", actions=("read",))
    return actor


def _env_on_world(db, world):
    """Kho thử, mã, thương hiệu dựng trên hai công ty A, B của thế giới mẫu."""
    from app.modules.company.model import Company

    env = build_stock_env(db)
    env.company = db.query(Company).filter(Company.id == world.co["A"]).one()
    env.company_b = db.query(Company).filter(Company.id == world.co["B"]).one()
    return env


def test_loai_nhap_xuat_loc_theo_loai_phieu_va_dang_dung(db, world, client_as):
    build_stock_env(db)
    client = client_as(_grant(world, "a1", doc=True))
    data = client.get("/api/stock/reasons").json()["data"]
    assert data["total"] == 38      # thêm CHUYEN_HUY (phase-02 mục 11.3)
    xuat = client.get("/api/stock/reasons", params={"doc_type": 2, "is_active": 1}).json()["data"]["items"]
    assert xuat and all(r["doc_type"] == 2 and r["is_active"] for r in xuat)
    assert xuat[0]["doc_type_label"] == "Phiếu xuất"
    assert client_as(world.actor("a3")).get("/api/stock/reasons").status_code == 403


def test_ton_kho_pham_vi_cong_ty_va_che_gia_theo_cong_ty(db, world, client_as):
    env = _env_on_world(db, world)
    receipt(env, 100, 2000)
    receipt(env, 40, 3000, company_id=env.company_b.id, line={"brand_id": env.aba.id})

    chi_a = client_as(_grant(world, "a1", value_scope="company"))
    items = chi_a.get("/api/stock/balances").json()["data"]["items"]
    assert [(i["company_id"], D(str(i["qty"]))) for i in items] == [(world.co["A"], D("100"))]   # không thấy tồn công ty B
    assert items[0]["can_see_value"] and D(str(items[0]["value"])) == D("200000")
    assert items[0]["brand_name"] == "IDA" and items[0]["condition_label"] == "Dùng được" and items[0]["unit_name"] == "Cái"

    #  Thấy tồn cả hai công ty nhưng chỉ được xem giá công ty A: dòng công ty B không có cột tiền.
    tat_ca = client_as(_grant(world, "a2", stock_scope="all", value_scope="company"))
    rows = {i["company_id"]: i for i in tat_ca.get("/api/stock/balances").json()["data"]["items"]}
    assert "value" in rows[world.co["A"]] and "value" not in rows[world.co["B"]] and "avg_cost" not in rows[world.co["B"]]

    khong_gia = client_as(_grant(world, "b1"))
    item = khong_gia.get("/api/stock/balances").json()["data"]["items"][0]
    assert item["company_id"] == world.co["B"] and "value" not in item and not item["can_see_value"]
    #  Người không có quyền xem giá xếp theo giá trị thì bị bỏ qua, không lộ thứ tự.
    assert khong_gia.get("/api/stock/balances", params={"sort_by": "value"}).status_code == 200


def test_ton_kho_loc_kho_tong_thuong_hieu_dung_chung_con_hang_va_tu_khoa(db, world, client_as):
    from app.modules.catalog.model import Warehouse

    env = _env_on_world(db, world)
    tong = Warehouse(code="TONG2", name="Nhà máy", is_group=True)
    db.add(tong)
    db.commit()
    db.query(Warehouse).filter(Warehouse.id.in_([env.kho.id, env.kho_2.id])).update({"parent_id": tong.id})
    db.commit()
    receipt(env, 100, 1000)
    receipt(env, 5, 1000, warehouse_id=env.kho_2.id, line={"product_id": env.nhan.id, "brand_id": None})
    xuat = make_doc(env, 2, "XUAT_KHAC", [{"qty": "100"}])
    assert post(env, xuat).posted
    client = client_as(_grant(world, "a1"))

    def codes(**params):
        return sorted((i["product_code"], i["warehouse_id"]) for i in
                      client.get("/api/stock/balances", params=params).json()["data"]["items"])

    assert codes(warehouse_id=tong.id) == [("CHT9001", env.kho.id), ("NHD9001", env.kho_2.id)]
    assert codes(warehouse_id=tong.id, has_stock=1) == [("NHD9001", env.kho_2.id)]
    assert codes(brand_id=0) == [("NHD9001", env.kho_2.id)]
    assert codes(q="Nhãn") == [("NHD9001", env.kho_2.id)] and codes(q="CHT") == [("CHT9001", env.kho.id)]
    assert client.get("/api/stock/balances", params={"warehouse_id": "abc"}).status_code == 400
    assert client_as(world.actor("a3")).get("/api/stock/balances").status_code == 403
