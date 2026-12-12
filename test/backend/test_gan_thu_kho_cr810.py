"""bao-CR-810 — gán thủ kho cho kho (tài liệu Kho 03 mục 4.1): gán, gỡ cần `role.write`; trùng bị chặn; xóa kho thì dòng gán đi theo."""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, grant, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def test_gan_go_can_role_write_va_trung_bi_chan(env, client_as):
    from app.modules.catalog.model import WarehouseKeeper

    keeper = make_user(env, "thukho")
    reader = make_user(env, "chi_xem")
    grant(env, reader, "role", "all", ("read",))
    admin = make_user(env, "quan_tri")
    grant(env, admin, "role", "all", ("read", "write"))
    url = f"/api/warehouses/{env.kho.id}/keepers"
    assert client_as(reader).post(url, json={"user_id": keeper.id}).status_code == 403
    client = client_as(admin)
    res = client.post(url, json={"user_id": keeper.id, "note": "ca sáng"})
    assert res.status_code == 201 or res.status_code == 200, res.text
    assert client.post(url, json={"user_id": keeper.id}).status_code == 409
    assert client.post(url, json={"user_id": keeper.id, "company_id": env.company.id}).status_code in (200, 201)
    rows = client_as(reader).get(url).json()["data"]
    assert {r["company_name"] for r in rows} == {"Mọi công ty", env.company.name}
    keeper_id = rows[0]["id"]
    assert client_as(reader).delete(f"{url}/{keeper_id}").status_code == 403
    assert client.delete(f"{url}/{keeper_id}").status_code == 200
    assert env.db.query(WarehouseKeeper).count() == 1
    assert client.post(url, json={"user_id": 999999}).status_code == 400


def test_xoa_kho_co_thu_kho_xoa_duoc_dong_gan_di_theo(env):
    from app.modules.catalog.model import Warehouse, WarehouseKeeper
    from app.modules.catalog.warehouse_rules import before_delete_warehouse
    from nhan_hang_factory import assign_keeper

    kho = Warehouse(code="XOA", name="Kho sẽ xóa")
    env.db.add(kho)
    env.db.commit()
    keeper = make_user(env, "thukho")
    assign_keeper(env, kho, keeper.id)
    before_delete_warehouse(env.db, kho)
    env.db.delete(kho)
    env.db.commit()
    assert env.db.query(WarehouseKeeper).count() == 0
