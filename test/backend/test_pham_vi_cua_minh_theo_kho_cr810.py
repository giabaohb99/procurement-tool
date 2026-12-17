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
    from test_kho_ba_cap_cr810 import _add_legacy_subs

    env = build_stock_env(db)
    env.total = _system(db)
    env.admin = make_user(env, "quan_tri")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write"))
    for code in ("NM", "TM"):
        res = client_as(env.admin).post("/api/stock/sites", json={"code": code, "name": f"Kho {code}", "warehouse_type": 1,
                                                                   "company_id": env.company.id})
        assert res.status_code == 200, res.text
        setattr(env, code.lower(), res.json()["data"]["id"])
        _add_legacy_subs(env, res.json()["data"]["id"])     # dữ liệu chưa gộp ngăn: còn các ngăn của mẫu cũ (NM2..NMQ)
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
    _transit(env)        # phase-02 phần A: phiếu chuyển giữa hai kho vật lý đi qua kho con Đang vận chuyển (máy tạo sẵn)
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


# ── Cụm b lượt 3 (bản rà lượt 2 của A1: C1, C2, các lỗi nhỏ) ───────────────────────────────────────────────────────

ALL_DOC = ("read", "create", "write", "delete", "approve", "cancel")


def _transit(env):
    from app.modules.catalog.model import Warehouse

    site = Warehouse(code="VANCHUYEN", name="Đang vận chuyển", address="", level=1, sub_kind=0, warehouse_type=4,
                     parent_id=env.total.id, is_group=True, is_active=True)
    env.db.add(site)
    env.db.flush()
    sub = Warehouse(code="VANCHUYEN1", name="Hàng đang đi đường", address="", level=2, sub_kind=0, warehouse_type=4,
                    parent_id=site.id, is_group=False, uses_stock_ledger=True, is_active=True)
    env.db.add(sub)
    env.db.commit()
    return sub


def _keeper(env, name, entity, actions=("read",), at="nm", scope="own"):
    user = make_user(env, name)
    grant(env, user, entity, scope, actions)
    if at:
        assign_keeper(env, env.db.get(type(env.kho), getattr(env, at)), user.id)
    return user


def _body(env, code, doc_type=2, reason="XUAT_KHAC"):
    return {"doc_type": doc_type, "company_id": env.company.id, "warehouse_id": env.subs[code].id,
            "reason_id": env.reasons[reason],
            "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "1"}]}


def _error(res):
    return res.json()["error"]["message"]


def test_c1_phieu_di_duong_co_kho_den_that_la_kho_minh(env, client_as):
    """C1: phiếu chuyển qua Đang vận chuyển mà kho đến thật (`dest_warehouse_id`) là kho mình: thủ kho nơi nhận thấy phiếu ở
    danh sách phiếu kho và ở màn Phiếu đang vận chuyển."""
    from kho_factory import post, receipt

    transit_sub = _transit(env)
    receipt(env, "5", "100", warehouse_id=env.subs["TM1"].id)
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "2"}], actor=999, warehouse_id=env.subs["TM1"].id,
                    to_warehouse_id=transit_sub.id, dest_warehouse_id=env.subs["NM1"].id)
    assert post(env, send).posted
    doc_keeper = _keeper(env, "thukho_phieu", "stock_doc")
    assert send.id in _doc_ids(client_as(doc_keeper))
    assert client_as(doc_keeper).get(f"/api/stock/docs/{send.id}").status_code == 200
    stock_keeper = _keeper(env, "thukho_ton", "stock")
    items = client_as(stock_keeper).get("/api/stock/transit-docs").json()["data"]["items"]
    assert [d["id"] for d in items] == [send.id]
    other_site = _keeper(env, "thukho_kho_khac", "stock", at=None)
    assign_keeper(env, env.subs["NM2"], other_site.id, env.company_b.id)                 # kho mình nhưng công ty khác
    assert client_as(other_site).get("/api/stock/transit-docs").json()["data"]["items"] == []


def test_c2a_chi_lap_sua_phieu_o_kho_minh(env, client_as):
    keeper = _keeper(env, "thukho", "stock_doc", ALL_DOC)
    client = client_as(keeper)
    res = client.post("/api/stock/docs", json=_body(env, "TM1"))
    assert res.status_code == 403 and _error(res) == "Phiếu có kho không thuộc kho bạn được giao: chỉ lập, sửa, xác nhận phiếu ở kho mình"
    res = client.post("/api/stock/docs", json=_body(env, "NM1"))
    assert res.status_code == 201, res.text
    doc_id = res.json()["data"]["id"]
    res = client.patch(f"/api/stock/docs/{doc_id}", json={"warehouse_id": env.subs["TM1"].id})
    assert res.status_code == 403 and "kho mình" in _error(res)
    assert client.get(f"/api/stock/docs/{doc_id}").json()["data"]["warehouse_id"] == env.subs["NM1"].id   # đã cuộn lại
    assert client.patch(f"/api/stock/docs/{doc_id}", json={"warehouse_id": env.subs["NML"].id}).status_code == 200


def test_phieu_cua_minh_theo_hanh_dong(env, client_as):
    """Phiếu người khác lập ở kho mình: xem, xác nhận được; sửa, xóa, hủy thì không (chỉ phiếu mình lập)."""
    keeper = _keeper(env, "thukho", "stock_doc", ALL_DOC)
    client = client_as(keeper)
    draft = _doc(env, "NM1", actor=999)
    assert client.get(f"/api/stock/docs/{draft.id}").status_code == 200
    for res in (client.patch(f"/api/stock/docs/{draft.id}", json={"invoice_no": "X"}),
                client.delete(f"/api/stock/docs/{draft.id}")):
        assert res.status_code == 403 and _error(res) == "Chỉ sửa, xóa, hủy được phiếu do chính bạn lập"
    incoming = make_doc(env, 1, "NHAP_KHAC", [{"qty": "2", "unit_cost": "100"}], actor=999, warehouse_id=env.subs["NM1"].id)
    res = client.post(f"/api/stock/docs/{incoming.id}/confirm", json={"acknowledged": True})
    assert res.status_code == 200 and res.json()["data"]["posted"], res.text
    res = client.post(f"/api/stock/docs/{incoming.id}/cancel", json={"reason": "thử"})
    assert res.status_code == 403 and "chính bạn lập" in _error(res)
    mine = _doc(env, "NM1", actor=keeper.id)
    assert client.delete(f"/api/stock/docs/{mine.id}").status_code == 200


def test_hai_vai_phieu_cua_minh_cong_tat_ca_khong_bi_luat_kho_minh(env, client_as):
    boss = _keeper(env, "quan_ly", "stock_doc", ALL_DOC)
    grant(env, boss, "stock_doc", "all", ALL_DOC)
    res = client_as(boss).post("/api/stock/docs", json=_body(env, "TM1"))
    assert res.status_code == 201, res.text
    other = _doc(env, "TM1", actor=999)
    assert client_as(boss).patch(f"/api/stock/docs/{other.id}", json={"invoice_no": "X"}).status_code == 200


def test_c2b_lay_ton_so_chi_kho_trong_pham_vi_ton(env, client_as):
    """Có `stock_doc` toàn bộ nhưng `stock` chỉ kho mình: lấy tồn sổ ở kho khác bị chặn."""
    _bal(env, "NM1", 4)
    _bal(env, "TM1", 9)
    user = _keeper(env, "kiem_ke", "stock")
    grant(env, user, "stock_doc", "all", ALL_DOC)
    client = client_as(user)
    ids = {}
    for code in ("NM1", "TM1"):
        res = client.post("/api/stock/docs", json={**_body(env, code, 4, "DC_KIEM_KE"), "lines": []})
        assert res.status_code == 201, res.text
        ids[code] = res.json()["data"]["id"]
    res = client.post(f"/api/stock/docs/{ids['TM1']}/count-lines")
    assert res.status_code == 403 and "phạm vi xem tồn" in _error(res)
    assert client.post(f"/api/stock/docs/{ids['NM1']}/count-lines").status_code == 200


def test_c2b_xem_truoc_an_ton_kho_ngoai_pham_vi(env, client_as):
    _bal(env, "NM1", 4)
    _bal(env, "TM1", 9)
    user = _keeper(env, "xem_truoc", "stock")
    grant(env, user, "stock_doc", "all", ("read",))
    client = client_as(user)
    outside = _doc(env, "TM1", actor=999)
    inside = _doc(env, "NM1", actor=999)
    lines = client.post(f"/api/stock/docs/{outside.id}/preview").json()["data"]["lines"]
    assert lines and all(ln["qty_before"] is None and ln["qty_after"] is None for ln in lines)
    lines = client.post(f"/api/stock/docs/{inside.id}/preview").json()["data"]["lines"]
    assert [D(str(ln["qty_before"])) for ln in lines] == [D(4)]


def test_cong_ty_trong_pham_vi_theo_dong_gan_thu_kho(env):
    from app.modules.stock.scope_guard import is_company_in_scope

    keeper = make_user(env, "thukho")
    grant(env, keeper, "stock_doc", "own", ALL_DOC)
    assert not is_company_in_scope(env.db, env.company.id, keeper, "approve")          # chưa được giao kho
    assign_keeper(env, env.db.get(type(env.kho), env.nm), keeper.id, env.company.id)
    assert is_company_in_scope(env.db, env.company.id, keeper, "approve")
    assert not is_company_in_scope(env.db, env.company_b.id, keeper, "approve")
    grant(env, keeper, "stock_doc", "all", ("approve",))
    assert is_company_in_scope(env.db, env.company_b.id, keeper, "approve")             # hai vai: hợp


def test_cau_chua_giao_kho_chi_khi_khong_co_quyen_rong_hon(env, client_as):
    _bal(env, "NM1", 10)
    _bal(env, "TM1", 7)
    user = _user(env, "hai_vai", "stock")
    grant(env, user, "stock", "all", ("read",))
    seen, message = _sub_ids(client_as(user))
    assert message is None and seen == {env.subs["NM1"].id, env.subs["TM1"].id}
    keeper = _keeper(env, "thukho_hai_vai", "stock")
    grant(env, keeper, "stock", "assigned", ("read",))                                  # cũng tính như của mình
    seen, message = _sub_ids(client_as(keeper))
    assert message is None and seen == {env.subs["NM1"].id}


def test_kb06_va_xuat_excel_chi_kho_minh(env, client_as):
    import io

    from openpyxl import load_workbook

    from app.modules.stock.model import StockLevel

    #  Plan 261216 mục 3.1 (16/12/2026): mức tối thiểu đặt ở kho vật lý (KB06 đọc cùng bảng tồn với màn Kho vật lý), không ở
    #  kho con như bài cũ; luật kho mình giữ nguyên.
    for site_id in (env.nm, env.tm):
        env.db.add(StockLevel(warehouse_id=site_id, product_id=env.chai.id, product_code=env.chai.code,
                              min_qty=D(10), moq=D(0)))
    env.db.commit()
    keeper = _keeper(env, "thukho", "stock", ("read", "export"))
    client = client_as(keeper)
    res = client.get("/api/stock/reports/KB06", params={"page_size": 500})
    assert res.status_code == 200, res.text
    assert len(res.json()["data"]["items"]) == 1                     # chỉ mức ở NM1; mức ở TM1 không lộ
    res = client.get("/api/stock/reports/KB06/export")
    assert res.status_code == 200
    rows = [[c.value for c in row] for row in load_workbook(io.BytesIO(res.content)).active.iter_rows()]
    assert sum(1 for row in rows if env.chai.code in row) == 1
    boss = _keeper(env, "quan_ly", "stock", at=None, scope="all")
    assert len(client_as(boss).get("/api/stock/reports/KB06").json()["data"]["items"]) == 2


def test_mot_dinh_nghia_kho_minh_cay_cu_nhieu_tang(env):
    """Cây kho cũ (chưa xếp cấp) sâu hơn ba tầng: hàm Python và điều kiện SQL ra cùng một tập kho."""
    from app.modules.catalog.model import Warehouse
    from app.modules.catalog.warehouse_rules import get_keeper_warehouse_ids, keeper_scope_cond
    from app.modules.stock.model import StockBalance

    chain, parent = [], None
    for i in range(5):
        row = Warehouse(code=f"CU{i}", name=f"Kho cũ {i}", parent_id=parent.id if parent else None, is_active=True)
        env.db.add(row)
        env.db.flush()
        chain.append(row)
        parent = row
    env.db.commit()
    for row in chain:
        env.db.add(StockBalance(company_id=env.company.id, warehouse_id=row.id, product_id=env.chai.id,
                                product_code=env.chai.code, brand_id=env.ida.id, condition=1, owner_type=1, owner_id=0,
                                qty=D(1), value=D(1000), avg_cost=D(1000)))
    env.db.commit()
    keeper = make_user(env, "thukho_cu")
    assign_keeper(env, chain[1], keeper.id)
    expected = {w.id for w in chain[1:]}
    assert get_keeper_warehouse_ids(env.db, keeper.id) == expected
    rows = env.db.query(StockBalance.warehouse_id).filter(keeper_scope_cond(StockBalance, keeper.id)).all()
    assert {w for (w,) in rows} == expected


def test_cau_chua_giao_kho_o_danh_sach_phieu_va_dong_ton(env, client_as):
    """Thêm `scope_message` ở `GET /api/stock/docs` và `GET /api/stock/balances` (A1 giao trong cụm b lượt 3)."""
    _bal(env, "NM1", 10)
    nobody = _user(env, "chua_gan", "stock_doc")
    grant(env, nobody, "stock", "own", ("read",))
    client = client_as(nobody)
    data = client.get("/api/stock/docs").json()["data"]
    assert data["items"] == [] and data["scope_message"] == "Chưa được giao kho nào"
    data = client.get("/api/stock/balances").json()["data"]
    assert data["items"] == [] and data["scope_message"] == "Chưa được giao kho nào"
    _doc(env, "TM1", actor=nobody.id)                                      # đã lập phiếu: danh sách không rỗng, thôi báo
    assert client.get("/api/stock/docs", params={"status": 2}).json()["data"]["scope_message"] is None   # không theo ô lọc
    keeper = _keeper(env, "thukho", "stock_doc")
    grant(env, keeper, "stock", "own", ("read",))
    assert client_as(keeper).get("/api/stock/docs").json()["data"]["scope_message"] is None
    data = client_as(keeper).get("/api/stock/balances").json()["data"]
    assert data["scope_message"] is None and len(data["items"]) == 1
