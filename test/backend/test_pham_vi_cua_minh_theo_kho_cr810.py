"""bao-CR-810 phần A cụm b lượt 2 — phạm vi *của mình* của `stock` / `stock_doc` theo kho được giao (D13 / G5, A1 chốt 14/12).

- Phiếu kho *của mình* = phiếu mình lập HỢP phiếu có kho đi hoặc kho đến là kho mình. Chưa được giao kho: chỉ phiếu mình lập.
- Tồn *của mình* = tồn ở kho mình, khớp công ty của dòng gán. Chưa được giao kho: rỗng kèm câu *Chưa được giao kho nào*; không
  lùi về phạm vi công ty.
- Nhật ký thay đổi của phiếu kho che sáu cột tiền với người thiếu `stock_value.read` (bản rà D18/D19 lỗi nhỏ 8).
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc
from nhan_hang_factory import assign_keeper, build_stock_env, grant, make_user

D = Decimal


def _system(db):
    from app.modules.catalog.model import Warehouse

    total = Warehouse(code="KHOTONG", name="Kho tổng", level=0, sub_kind=0, warehouse_type=0, is_group=True, is_active=True)
    db.add(total)
    db.commit()
    return total


@pytest.fixture
def env(db, client_as):
    from app.modules.catalog.model import Warehouse

    env = build_stock_env(db)
    env.total = _system(db)
    env.admin = make_user(env, "quan_tri")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write"))
    for code in ("NM", "TM"):
        res = client_as(env.admin).post("/api/stock/sites", json={"code": code, "name": f"Kho {code}", "warehouse_type": 1,
                                                                   "company_id": env.company.id})
        assert res.status_code == 200, res.text
        setattr(env, code.lower(), res.json()["data"]["id"])
    env.db.expire_all()
    env.subs = {w.code: w for w in env.db.query(Warehouse).filter(Warehouse.parent_id.in_((env.nm, env.tm)))}
    return env


def _bal(env, code, qty, company=None):
    from app.modules.stock.model import StockBalance

    env.db.add(StockBalance(company_id=(company or env.company).id, warehouse_id=env.subs[code].id, product_id=env.chai.id,
                            product_code=env.chai.code, brand_id=env.ida.id, condition=1, owner_type=1, owner_id=0,
                            qty=D(qty), value=D(qty) * 1000, avg_cost=D(1000)))
    env.db.commit()


def _user(env, name, entity, scope="own"):
    user = make_user(env, name)
    grant(env, user, entity, scope, ("read",))
    return user


def _sub_ids(client):
    res = client.get("/api/stock/lookup", params={"mode": "sub"})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    return {row["sub_id"] for row in data["items"]}, data.get("scope_message")


# ── Tồn ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_ton_cua_minh_chi_kho_duoc_giao_khop_cong_ty(env, client_as):
    _bal(env, "NM1", 10)
    _bal(env, "NML", 2)
    _bal(env, "TM1", 7)
    _bal(env, "NM2", 5, company=env.company_b)
    keeper = _user(env, "thukho", "stock")
    assign_keeper(env, env.subs["NM1"], keeper.id, env.company.id)       # dòng gán ở kho con: tính lên cả kho vật lý NM
    seen, message = _sub_ids(client_as(keeper))
    assert seen == {env.subs["NM1"].id, env.subs["NML"].id} and message is None   # NM2 là của công ty khác
    boss = _user(env, "quan_ly", "stock", "all")
    assert _sub_ids(client_as(boss))[0] == {env.subs[c].id for c in ("NM1", "NML", "TM1", "NM2")}


def test_ton_cua_minh_chua_giao_kho_thi_rong_kem_cau_bao(env, client_as):
    _bal(env, "NM1", 10)
    nobody = _user(env, "chua_gan", "stock")
    seen, message = _sub_ids(client_as(nobody))
    assert seen == set() and message == "Chưa được giao kho nào"         # không lùi về phạm vi công ty
    res = client_as(nobody).get("/api/stock/total-matrix")
    assert res.status_code == 200 and res.json()["data"]["items"] == []
    assert res.json()["data"]["scope_message"] == "Chưa được giao kho nào"


def test_kho_cu_chua_xep_van_tinh_theo_kho_duoc_gan(env):
    from app.core.auth import get_perm_profile
    from app.core.scoping import scope_condition
    from app.modules.stock.model import StockBalance

    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=env.kho.id, product_id=env.chai.id,
                            product_code=env.chai.code, brand_id=env.ida.id, condition=1, owner_type=1, owner_id=0,
                            qty=D(3), value=D(3000), avg_cost=D(1000)))
    env.db.commit()
    _bal(env, "NM1", 10)
    keeper = _user(env, "thukho_cu", "stock")
    assign_keeper(env, env.kho, keeper.id)
    cond = scope_condition(StockBalance, "stock", keeper, get_perm_profile(env.db, keeper), "read")
    rows = env.db.query(StockBalance.warehouse_id).filter(cond).all()
    assert [w for (w,) in rows] == [env.kho.id]


# ── Phiếu kho ───────────────────────────────────────────────────────────────────────────────────────────────────────

def _doc(env, code, *, actor, to=None):
    over = {"warehouse_id": env.subs[code].id}
    if to:
        over["to_warehouse_id"] = env.subs[to].id
    return make_doc(env, 3 if to else 2, "CHUYEN_KHO" if to else "XUAT_KHAC", [{"qty": "1"}], actor=actor, **over)


def _doc_ids(client):
    res = client.get("/api/stock/docs")
    assert res.status_code == 200, res.text
    return {row["id"] for row in res.json()["data"]["items"]}


def test_phieu_cua_minh_gom_phieu_minh_lap_va_phieu_o_kho_minh(env, client_as):
    keeper = _user(env, "thukho", "stock_doc")
    assign_keeper(env, env.db.get(type(env.kho), env.nm), keeper.id)
    mine_made = _doc(env, "TM1", actor=keeper.id)                    # mình lập, kho khác
    at_mine = _doc(env, "NM1", actor=999)                            # người khác lập, kho mình
    into_mine = _doc(env, "TM1", actor=999, to="NML")                # kho đến là kho mình
    other = _doc(env, "TM1", actor=999)
    seen = _doc_ids(client_as(keeper))
    assert seen == {mine_made.id, at_mine.id, into_mine.id}
    assert client_as(keeper).get(f"/api/stock/docs/{other.id}").status_code == 404
    assert client_as(keeper).get(f"/api/stock/docs/{into_mine.id}").status_code == 200


def test_phieu_cua_minh_chua_giao_kho_chi_phieu_minh_lap(env, client_as):
    nobody = _user(env, "chua_gan", "stock_doc")
    made = _doc(env, "TM1", actor=nobody.id)
    _doc(env, "NM1", actor=999)
    assert _doc_ids(client_as(nobody)) == {made.id}


# ── Nhật ký thay đổi (lỗi nhỏ 8) ────────────────────────────────────────────────────────────────────────────────────

def test_nhat_ky_phieu_kho_che_cot_tien_khi_thieu_quyen(env):
    from app.core.change_log_read_policy import mask_changes_for_viewer, viewer_gates

    rows = [{"table_name": "tab_stock_doc_line", "op": 2, "field": "unit_cost", "before_value": "1000", "after_value": "1200"},
            {"table_name": "tab_stock_doc_line", "op": 2, "field": "qty", "before_value": "1", "after_value": "2"},
            {"table_name": "tab_stock_doc_line", "op": 1, "snapshot_json": {"qty": "5", "amount": "5000", "sale_price": "9",
                                                                         "sale_amount": "45", "expense_amount": "0"}},
            {"table_name": "tab_stock_doc", "op": 2, "field": "extra_cost", "before_value": "0", "after_value": "300"}]
    keeper = make_user(env, "thukho")
    grant(env, keeper, "stock_doc", "all", ("read",))
    hidden = mask_changes_for_viewer(rows, viewer_gates(env.db, keeper))
    assert (hidden[0]["before_value"], hidden[0]["after_value"], hidden[0]["is_masked"]) == (None, None, True)
    assert hidden[1]["after_value"] == "2"                            # số lượng không phải tiền
    assert hidden[2]["snapshot_json"] == {"qty": "5", "amount": "***", "sale_price": "***", "sale_amount": "***",
                                          "expense_amount": "***"}
    assert hidden[3]["after_value"] is None
    accountant = make_user(env, "ke_toan")
    grant(env, accountant, "stock_value", "all", ("read",))
    shown = mask_changes_for_viewer(rows, viewer_gates(env.db, accountant))
    assert shown[0]["after_value"] == "1200" and shown[2]["snapshot_json"]["amount"] == "5000" and shown[3]["after_value"] == "300"
