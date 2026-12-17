"""bao-CR-810 phần A cụm b — thủ kho gán theo kho vật lý (A1 chốt 14/12, phương án A).

- Đường mới `/api/stock/sites/{id}/keepers` (xem, gán, gỡ; `role.read` / `role.write`), kho hệ thống không gán được.
- Đường cũ `/api/warehouses/{id}/keepers` gán vào kho con đã xếp: 400 kèm tên kho vật lý cha; kho cũ chưa xếp gán như trước.
- *Kho mình* = kho vật lý được gán cùng mọi kho con; dòng gán ở kho con tính lên cả kho vật lý cha. Ca màn nhận hàng theo luật mới.
- Script dời dòng gán ở kho con lên kho vật lý (`keeper_service.plan_keeper_moves` / `apply_keeper_moves`): tên, ghi chú gộp bị
  cắt thì báo, có nhật ký.
- Lượt 2 (A1 rà lượt 1, N1..N5): hai đường gán chung một luật `ensure_assignable`; nhận hàng không vào kho Giữ hộ, Hủy.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import assign_keeper, build_stock_env, grant, make_po, make_user


def _system(db):
    """Kho tổng và Kho cảng giống migration `stock815` (SQLite không chạy migration)."""
    from app.modules.catalog.model import Warehouse

    total = Warehouse(code="KHOTONG", name="Kho tổng", level=0, sub_kind=0, warehouse_type=0, is_group=True, is_active=True)
    db.add(total)
    db.flush()
    port = Warehouse(code="KHOCANG", name="Kho cảng", level=1, sub_kind=0, warehouse_type=5, parent_id=total.id, is_group=True,
                     is_active=True)
    db.add(port)
    db.commit()
    return total, port


@pytest.fixture
def env(db, client_as):
    env = build_stock_env(db)
    env.total, env.port = _system(db)
    env.admin = make_user(env, "quan_tri")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write"))
    grant(env, env.admin, "role", "all", ("read", "write"))
    res = client_as(env.admin).post("/api/stock/sites", json={"code": "NM", "name": "Nhà máy thử", "warehouse_type": 1,
                                                               "company_id": env.company.id})
    assert res.status_code == 200, res.text
    env.site_id = res.json()["data"]["id"]
    from test_kho_ba_cap_cr810 import _add_legacy_subs

    _add_legacy_subs(env, env.site_id)          # plan 261216: mẫu mới chỉ một ngăn Dùng được; bài này dựng dữ liệu chưa gộp (NM2..NMQ)
    return env


def _subs(env):
    from app.modules.catalog.model import Warehouse

    env.db.expire_all()
    return {w.code: w for w in env.db.query(Warehouse).filter(Warehouse.parent_id == env.site_id)}


def test_duong_moi_xem_gan_go_thu_kho_kho_vat_ly(env, client_as):
    from app.modules.catalog.model import WarehouseKeeper

    keeper = make_user(env, "thukho")
    old = make_user(env, "thukho_cu")
    assign_keeper(env, _subs(env)["NML"], old.id)                   # dòng gán cũ còn ở kho con: vẫn hiện, gỡ được
    reader = make_user(env, "chi_xem")
    grant(env, reader, "role", "all", ("read",))
    url = f"/api/stock/sites/{env.site_id}/keepers"
    assert client_as(reader).post(url, json={"user_id": keeper.id}).status_code == 403
    admin = client_as(env.admin)
    res = admin.post(url, json={"user_id": keeper.id, "note": "ca sáng"})
    assert res.status_code == 201, res.text
    assert admin.post(url, json={"user_id": keeper.id}).status_code == 409
    assert admin.post(url, json={"user_id": 999999}).status_code == 400
    res = admin.post(url, json={"user_id": old.id})                  # còn dòng gán cũ ở kho con: không hiện hai dòng cho một người
    assert res.status_code == 409 and "kho con" in res.json()["error"]["message"] and "NML" in res.json()["error"]["message"]
    rows = client_as(reader).get(url).json()["data"]
    assert {(r["warehouse_name"], r["user_id"]) for r in rows} == {("Nhà máy thử", keeper.id), (_subs(env)["NML"].name, old.id)}
    new_row = env.db.query(WarehouseKeeper).filter(WarehouseKeeper.user_id == keeper.id).one()
    assert new_row.warehouse_id == env.site_id                      # gán vào chính kho vật lý
    old_row = next(r for r in rows if r["user_id"] == old.id)
    assert client_as(reader).delete(f"{url}/{old_row['id']}").status_code == 403
    assert admin.delete(f"/api/stock/sites/{env.port.id}/keepers/{old_row['id']}").status_code == 404   # không thuộc kho này
    res = admin.delete(f"{url}/{old_row['id']}")
    assert res.status_code == 200, res.text
    assert [r["user_id"] for r in res.json()["data"]] == [keeper.id]
    assert admin.post(url, json={"user_id": old.id}).status_code == 201    # gỡ dòng ở kho con rồi thì gán được
    #  Kho hệ thống không gán; Kho tổng, kho con không phải kho vật lý: 404
    assert admin.post(f"/api/stock/sites/{env.port.id}/keepers", json={"user_id": keeper.id}).status_code == 400
    assert admin.get(f"/api/stock/sites/{env.total.id}/keepers").status_code == 404
    assert admin.get(f"/api/stock/sites/{_subs(env)['NM1'].id}/keepers").status_code == 404


def test_duong_cu_gan_kho_con_da_xep_bao_ten_kho_vat_ly_kho_chua_xep_van_gan(env, client_as):
    keeper = make_user(env, "thukho")
    admin = client_as(env.admin)
    res = admin.post(f"/api/warehouses/{_subs(env)['NM1'].id}/keepers", json={"user_id": keeper.id})
    assert res.status_code == 400
    assert "Gán thủ kho ở kho vật lý Nhà máy thử (NM)" in res.text
    res = admin.post(f"/api/warehouses/{env.kho.id}/keepers", json={"user_id": keeper.id})   # HL chưa xếp vào kho vật lý
    assert res.status_code in (200, 201), res.text


def test_dong_gan_o_kho_con_tinh_len_ca_kho_vat_ly(env):
    from app.modules.catalog.warehouse_rules import get_keeper_warehouse_ids

    subs = _subs(env)
    keeper = make_user(env, "thukho")
    assign_keeper(env, subs["NML"], keeper.id)
    assert get_keeper_warehouse_ids(env.db, keeper.id) == {env.site_id, *(w.id for w in subs.values())}
    #  Kho cũ chưa xếp: chỉ kho đó và kho con của nó, không cộng kho lỗi cùng kho tổng
    legacy = make_user(env, "thukho_cu")
    assign_keeper(env, env.kho, legacy.id)
    assert get_keeper_warehouse_ids(env.db, legacy.id) == {env.kho.id}


def test_nhan_hang_thu_kho_gan_kho_con_loi_thay_va_nhap_kho_con_dung_duoc(env, client_as):
    """Ca màn nhận hàng (goods_receipt) theo luật mới: gán ở kho con Lỗi, thấy ĐMH về kho con Dùng được cùng kho vật lý và nhập được."""
    from decimal import Decimal

    from nhan_hang_factory import received

    po, item, (d1,) = make_po(env, warehouse="NM1")
    po_other, *_ = make_po(env, warehouse="BS")
    keeper = make_user(env, "thukho")
    grant(env, keeper, "goods_receipt", "own", ("read", "write"))
    assign_keeper(env, _subs(env)["NML"], keeper.id)
    client = client_as(keeper)
    rows = client.get("/api/goods-receipt/purchase-orders").json()["data"]["items"]
    assert [r["id"] for r in rows] == [po.id]
    assert client.get(f"/api/goods-receipt/purchase-orders/{po_other.id}").status_code == 404
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    #  Plan 261216 mục 7 điểm 4: ô Kho nhận là kho vật lý, kèm các kho con nhận được trong `subs`.
    sites = {w["code"]: w for w in detail["my_warehouses"]}
    assert set(sites) == {"NM"} and sites["NM"]["is_site"]
    mine = {s["code"] for s in sites["NM"]["subs"]}
    assert {"NM1", "NML"} <= mine and "HL" not in mine
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "warehouse_code": "NM1", "qty": "40", "delivery_id": d1.id})
    assert res.status_code == 200, res.text
    assert received(env, d1) == Decimal("40")


def test_script_doi_dong_gan_kho_con_len_kho_vat_ly(env):
    from app.modules.catalog.keeper_service import apply_keeper_moves, plan_keeper_moves
    from app.modules.catalog.model import Warehouse, WarehouseKeeper

    subs = _subs(env)
    a, b = make_user(env, "thukho_a"), make_user(env, "thukho_b")
    on_site = assign_keeper(env, env.db.get(Warehouse, env.site_id), a.id)
    on_site.note = "ca sáng"
    a_sub = assign_keeper(env, subs["NML"], a.id)
    a_sub.note = "kho lỗi"
    b_one = assign_keeper(env, subs["NM1"], b.id)
    b_two = assign_keeper(env, subs["NMQ"], b.id)
    b_company = assign_keeper(env, subs["NM2"], b.id, env.company.id)
    legacy = assign_keeper(env, env.kho, b.id)                       # kho cũ chưa xếp: không đụng
    env.db.commit()
    plan = plan_keeper_moves(env.db)
    by_id = {p["keeper_id"]: p for p in plan}
    assert set(by_id) == {a_sub.id, b_one.id, b_two.id, b_company.id}
    assert (by_id[a_sub.id]["action"], by_id[a_sub.id]["into_id"]) == ("merge", on_site.id)
    assert by_id[b_one.id]["action"] == "move"
    assert (by_id[b_two.id]["action"], by_id[b_two.id]["into_id"]) == ("merge", b_one.id)
    assert by_id[b_company.id]["action"] == "move"                    # khác công ty: dòng riêng
    assert env.db.query(WarehouseKeeper).count() == 6                 # chỉ in, chưa ghi
    apply_keeper_moves(env.db, plan, env.admin.id)
    env.db.commit()
    rows = {(r.user_id, r.warehouse_id, r.company_id): r for r in env.db.query(WarehouseKeeper).all()}
    assert set(rows) == {(a.id, env.site_id, None), (b.id, env.site_id, None), (b.id, env.site_id, env.company.id),
                         (b.id, env.kho.id, None)}
    assert rows[(a.id, env.site_id, None)].note == "ca sáng; kho lỗi"
    assert by_id[a_sub.id]["user_name"] and by_id[a_sub.id]["to_name"] == "Nhà máy thử" and not by_id[a_sub.id]["truncated"]
    assert rows[(b.id, env.kho.id, None)].id == legacy.id
    assert plan_keeper_moves(env.db) == []                            # chạy lại không còn việc


def test_script_bao_ghi_chu_bi_cat_va_ghi_nhat_ky(env):
    from app.modules.audit.model import AuditLog
    from app.modules.catalog.keeper_service import apply_keeper_moves, plan_keeper_moves
    from app.modules.catalog.model import Warehouse, WarehouseKeeper

    subs = _subs(env)
    a = make_user(env, "thukho_a")
    on_site = assign_keeper(env, env.db.get(Warehouse, env.site_id), a.id)
    on_site.note = "x" * 200
    a_sub = assign_keeper(env, subs["NML"], a.id)
    a_sub.note = "y" * 100
    b = make_user(env, "thukho_b")
    assign_keeper(env, subs["NM1"], b.id)
    env.db.commit()
    before = env.db.query(AuditLog).count()
    plan = plan_keeper_moves(env.db)
    step = next(p for p in plan if p["keeper_id"] == a_sub.id)
    assert step["truncated"] and len(step["note"]) == 255
    apply_keeper_moves(env.db, plan, env.admin.id)
    env.db.commit()
    assert env.db.get(WarehouseKeeper, on_site.id).note == step["note"]
    logs = env.db.query(AuditLog).order_by(AuditLog.id).all()[before:]
    assert len(logs) == 2 and {(x.entity, x.entity_id) for x in logs} == {("warehouse", env.site_id)}
    assert any("bị cắt" in x.message for x in logs)
    assert all("thukho_" in x.message for x in logs)                      # ghi tên tài khoản, không chỉ số (cụm b lượt 3)


def test_hai_duong_gan_chung_mot_luat_kho_tong_kho_he_thong(env, client_as):
    """N2: Kho tổng, kho hệ thống, kho con của kho hệ thống không gán ở cả hai đường; câu báo không chỉ sang kho bị chặn."""
    from app.modules.catalog.model import Warehouse

    keeper = make_user(env, "thukho")
    port_sub = Warehouse(code="KHOCANG1", name="Kho cảng hàng chờ", level=2, sub_kind=1, parent_id=env.port.id, is_active=True)
    env.db.add(port_sub)
    env.db.commit()
    admin = client_as(env.admin)
    res = admin.post(f"/api/warehouses/{env.total.id}/keepers", json={"user_id": keeper.id})
    assert res.status_code == 400 and "Kho tổng không gán thủ kho" in res.text
    for target in (env.port.id, port_sub.id):
        res = admin.post(f"/api/warehouses/{target}/keepers", json={"user_id": keeper.id})
        assert res.status_code == 400 and "Kho hệ thống" in res.text and "Gán thủ kho ở kho vật lý" not in res.text
    res = admin.post(f"/api/stock/sites/{env.port.id}/keepers", json={"user_id": keeper.id})
    assert res.status_code == 400 and "Kho hệ thống" in res.text


def test_duong_moi_xem_can_role_read_duong_cu_xem_go_dong_o_kho_con(env, client_as):
    """N5: đường mới GET không có `role.read`: 403; đường cũ vẫn xem, gỡ được dòng gán cũ ở kho con đã xếp."""
    sub = _subs(env)["NML"]
    old = make_user(env, "thukho_cu")
    row = assign_keeper(env, sub, old.id)
    env.db.commit()
    nobody = make_user(env, "khong_quyen")
    grant(env, nobody, "warehouse", "all", ("read",))
    assert client_as(nobody).get(f"/api/stock/sites/{env.site_id}/keepers").status_code == 403
    admin = client_as(env.admin)
    rows = admin.get(f"/api/warehouses/{sub.id}/keepers").json()["data"]
    assert [r["id"] for r in rows] == [row.id]
    res = admin.delete(f"/api/warehouses/{sub.id}/keepers/{row.id}")
    assert res.status_code == 200, res.text
    assert res.json()["data"] == []


def test_nhan_hang_khong_vao_kho_giu_ho_va_kho_huy(env, client_as):
    """N1: kho nhận hàng mua chỉ là kho con Dùng được, Chờ kiểm, Lỗi (và kho cũ chưa xếp)."""
    from app.modules.catalog.model import Warehouse

    held = Warehouse(code="NMG", name="Giữ hộ", level=2, sub_kind=4, parent_id=env.site_id, is_active=True, uses_stock_ledger=True)
    env.db.add(held)
    env.db.commit()
    po, item, (d1,) = make_po(env, warehouse="NM1")
    keeper = make_user(env, "thukho")
    grant(env, keeper, "goods_receipt", "own", ("read", "write"))
    assign_keeper(env, env.db.get(Warehouse, env.site_id), keeper.id)
    client = client_as(keeper)
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    sites = {w["code"]: w for w in detail["my_warehouses"]}
    assert set(sites) == {"NM"} and sites["NM"]["is_site"]
    mine = {s["code"] for s in sites["NM"]["subs"]}
    assert {"NM1", "NMQ", "NML"} <= mine and not mine & {"NMH", "NMG", "NM"}
    for code in ("NMH", "NMG"):
        res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                          json={"po_item_id": item.id, "warehouse_code": code, "qty": "1", "delivery_id": d1.id})
        assert res.status_code == 400 and "Giữ hộ hoặc Chờ hủy" in res.text
