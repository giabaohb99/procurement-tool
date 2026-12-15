"""bao-CR-810 phần A cụm b lượt 4 — sửa theo bản rà lượt 3 của A1 (`reports/ra-ma-cum-b-luot-3.md`).

- C1: người có cả grant *của mình* lẫn grant rộng: được khi grant rộng thấy phiếu HOẶC luật kho mình cho phép; vế *phiếu mình lập*
  không mở đường sang công ty, kho bất kỳ. Grant công ty mà người đó không gắn công ty nào thì không phủ gì.
- C2: một hàm che tồn cho xem trước, xác nhận, câu chặn, hủy (tồn trước, tồn sau, số đổi; câu thiếu tồn bỏ số). Dòng đếm ở kho
  ngoài phạm vi `stock.read`: 403 khi tạo, sửa, sao chép; đọc phiếu thì `book_qty` / `qty` của dòng đếm là null.
- Lỗi nhỏ: phiếu chuyển do thủ kho kho giao xác nhận; tệp đính kèm chỉ phiếu mình lập; *Lần nhận mới* chỉ kho mình; lọc kho tính
  cả kho đến thật; gán thủ kho 409 chỉ khi cùng công ty, chặn cả chiều kho con.
"""
from decimal import Decimal

import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc, post
from nhan_hang_factory import assign_keeper, grant, make_po, make_user
from test_pham_vi_cua_minh_theo_kho_cr810 import ALL_DOC, _bal, _body, _error, _keeper, _transit, env  # noqa: F401

D = Decimal
NO_STOCK_VIEW = "Kho của phiếu không thuộc phạm vi xem tồn của bạn: không lấy tồn sổ được"


def _with_company(env, user, company):
    """Gắn tài khoản vào một nhân sự của `company` (grant phạm vi công ty tính theo công ty của nhân sự)."""
    from app.core.auth import perm_cache_clear
    from app.modules.employee.model import Employee

    emp = Employee(code=f"NV{user.id}", full_name=f"Nhân sự {user.id}", company_id=company.id, department_id=0, is_active=True)
    env.db.add(emp)
    env.db.flush()
    user.employee_id = emp.id
    env.db.commit()
    perm_cache_clear(user.id)
    return user


def _count_body(env, code, counted="3"):
    return {**_body(env, code, 4, "DC_KIEM_KE"),
            "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "counted_qty": counted, "is_count_line": True}]}


# ── C1 ──────────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_c1_hai_grant_ve_minh_lap_khong_mo_cong_ty_kho_khac(env, client_as):
    user = _keeper(env, "thukho_ct", "stock_doc", ALL_DOC)               # của mình, kho NM (dòng gán trống công ty)
    grant(env, user, "stock_doc", "company", ALL_DOC)
    client = client_as(_with_company(env, user, env.company))
    res = client.post("/api/stock/docs", json={**_body(env, "TM1"), "company_id": env.company_b.id})
    assert res.status_code == 403, res.text                                 # công ty B, kho ngoài kho mình
    assert client.post("/api/stock/docs", json=_body(env, "TM1")).status_code == 201          # công ty A: grant công ty
    res = client.post("/api/stock/docs", json={**_body(env, "NM1"), "company_id": env.company_b.id})
    assert res.status_code == 201, res.text                                 # công ty B ở kho mình: luật kho mình


def test_c1_grant_cong_ty_khong_gan_cong_ty_thi_khong_phu_gi(env, client_as):
    user = _keeper(env, "thukho_khong_ct", "stock_doc", ALL_DOC)
    grant(env, user, "stock_doc", "company", ALL_DOC)                       # tài khoản không gắn nhân sự, không công ty
    client = client_as(user)
    assert client.post("/api/stock/docs", json=_body(env, "TM1")).status_code == 403
    assert client.post("/api/stock/docs", json=_body(env, "NM1")).status_code == 201


# ── C2: che tồn ─────────────────────────────────────────────────────────────────────────────────────────────────────

def _stock_viewer(env, name):
    """Toàn quyền phiếu kho, xem tồn chỉ kho NM."""
    user = _keeper(env, name, "stock")
    grant(env, user, "stock_doc", "all", ALL_DOC)
    return user


def test_c2_cau_thieu_ton_bo_so_o_kho_ngoai_pham_vi_ton(env, client_as):
    _bal(env, "NM1", 2)
    _bal(env, "TM1", 2)
    client = client_as(_stock_viewer(env, "xem_nm"))
    outside = make_doc(env, 2, "XUAT_KHAC", [{"qty": "5"}], actor=999, warehouse_id=env.subs["TM1"].id)
    inside = make_doc(env, 2, "XUAT_KHAC", [{"qty": "5"}], actor=999, warehouse_id=env.subs["NM1"].id)
    data = client.post(f"/api/stock/docs/{outside.id}/preview").json()["data"]
    message = data["errors"][0]["message"]
    assert message.startswith("Không đủ tồn") and "tồn 2" not in message and "cần" not in message
    assert all(ln["qty_before"] is None and ln["qty_after"] is None and ln["qty_change"] is None for ln in data["lines"])
    res = client.post(f"/api/stock/docs/{outside.id}/confirm", json={"acknowledged": True})
    assert res.status_code == 400 and _error(res) == message
    assert all(i["message"] == i["message"].split(": tồn")[0] for i in res.json()["error"]["details"]["errors"])
    res = client.post(f"/api/stock/docs/{inside.id}/confirm", json={"acknowledged": True})
    assert res.status_code == 400 and "tồn 2, cần 5" in _error(res)        # kho xem được tồn: giữ số


def test_c2_xac_nhan_va_huy_che_dong_o_kho_ngoai_pham_vi_ton(env, client_as):
    client = client_as(_stock_viewer(env, "xem_nm"))
    receipt = make_doc(env, 1, "NHAP_KHAC", [{"qty": "4", "unit_cost": "100"}], actor=999, warehouse_id=env.subs["TM1"].id)
    res = client.post(f"/api/stock/docs/{receipt.id}/confirm", json={"acknowledged": True})
    assert res.status_code == 200 and res.json()["data"]["posted"], res.text
    assert all(ln["qty_before"] is None and ln["qty_change"] is None for ln in res.json()["data"]["lines"])
    res = client.post(f"/api/stock/docs/{receipt.id}/cancel", json={"reason": "thử"})
    assert res.status_code == 200, res.text
    assert all(ln["qty_after"] is None for ln in res.json()["data"]["lines"])
    mine = make_doc(env, 1, "NHAP_KHAC", [{"qty": "4", "unit_cost": "100"}], actor=999, warehouse_id=env.subs["NM1"].id)
    lines = client.post(f"/api/stock/docs/{mine.id}/confirm", json={"acknowledged": True}).json()["data"]["lines"]
    assert [D(str(ln["qty_after"])) for ln in lines] == [D(4)]


def test_c2_dong_dem_o_kho_ngoai_pham_vi_ton_bi_chan_khi_tao_sua_sao_chep(env, client_as):
    _bal(env, "TM1", 9)
    client = client_as(_stock_viewer(env, "kiem_ke"))
    res = client.post("/api/stock/docs", json=_count_body(env, "TM1"))
    assert res.status_code == 403 and _error(res) == NO_STOCK_VIEW
    res = client.post("/api/stock/docs", json={**_body(env, "TM1", 4, "DC_KIEM_KE"), "lines": []})
    assert res.status_code == 201, res.text
    doc_id = res.json()["data"]["id"]
    res = client.patch(f"/api/stock/docs/{doc_id}", json={"lines": _count_body(env, "TM1")["lines"]})
    assert res.status_code == 403 and _error(res) == NO_STOCK_VIEW
    other = make_doc(env, 4, "DC_KIEM_KE", [{"counted_qty": "3", "is_count_line": True, "qty": "0"}], actor=999,
                     warehouse_id=env.subs["TM1"].id)
    res = client.post(f"/api/stock/docs/{other.id}/copy")
    assert res.status_code == 403 and _error(res) == NO_STOCK_VIEW
    res = client.post("/api/stock/docs", json=_count_body(env, "NM1"))
    assert res.status_code == 201, res.text                                 # kho xem được tồn
    assert res.json()["data"]["lines"][0]["book_qty"] is not None


def test_c2_doc_phieu_che_ton_so_dong_dem_giu_co(env, client_as):
    _bal(env, "TM1", 9)
    doc = make_doc(env, 4, "DC_KIEM_KE", [{"counted_qty": "3", "is_count_line": True, "qty": "0"}], actor=999,
                   warehouse_id=env.subs["TM1"].id)
    user = _keeper(env, "doc_phieu", "stock")
    grant(env, user, "stock_doc", "all", ("read",))
    line = client_as(user).get(f"/api/stock/docs/{doc.id}").json()["data"]["lines"][0]
    assert line["is_count_line"] is True and line["book_qty"] is None and line["qty"] is None
    assert D(str(line["counted_qty"])) == 3
    boss = make_user(env, "quan_ly")
    grant(env, boss, "stock", "all", ("read",))
    grant(env, boss, "stock_doc", "all", ("read",))
    line = client_as(boss).get(f"/api/stock/docs/{doc.id}").json()["data"]["lines"][0]
    assert D(str(line["book_qty"])) == 9 and D(str(line["qty"])) == -6


# ── Lỗi nhỏ ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_phieu_chuyen_do_thu_kho_kho_giao_xac_nhan(env, client_as):
    _transit(env)        # phase-02 phần A: phiếu chuyển giữa hai kho vật lý đi qua kho con Đang vận chuyển (máy tạo sẵn)
    _bal(env, "TM1", 5)
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "2"}], actor=999, warehouse_id=env.subs["TM1"].id,
                   to_warehouse_id=env.subs["NM1"].id)
    receiver = _keeper(env, "thukho_nhan", "stock_doc", ALL_DOC, at="nm")
    res = client_as(receiver).post(f"/api/stock/docs/{doc.id}/confirm", json={"acknowledged": True})
    assert res.status_code == 403 and _error(res).startswith("Phiếu chuyển do thủ kho kho giao hàng xác nhận")
    sender = _keeper(env, "thukho_giao", "stock_doc", ALL_DOC, at="tm")
    res = client_as(sender).post(f"/api/stock/docs/{doc.id}/confirm", json={"acknowledged": True})
    assert res.status_code == 200 and res.json()["data"]["posted"], res.text


def test_tep_dinh_kem_chi_phieu_minh_lap_voi_pham_vi_cua_minh(env):
    from app.core.attachment_scope import ensure_in_scope

    keeper = _keeper(env, "thukho", "stock_doc", ALL_DOC)
    theirs = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], actor=999, warehouse_id=env.subs["NM1"].id)
    mine = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], actor=keeper.id, warehouse_id=env.subs["NM1"].id)
    with pytest.raises(HTTPException) as err:
        ensure_in_scope(env.db, keeper, "stock_doc", theirs.id, "manage")
    assert err.value.status_code == 403 and "chính bạn lập" in err.value.detail
    ensure_in_scope(env.db, keeper, "stock_doc", mine.id, "manage")
    ensure_in_scope(env.db, keeper, "stock_doc", theirs.id, "read")          # xem tệp vẫn được
    boss = _keeper(env, "quan_ly", "stock_doc", ALL_DOC)
    grant(env, boss, "stock_doc", "all", ALL_DOC)
    ensure_in_scope(env.db, boss, "stock_doc", theirs.id, "manage")


def test_lan_nhan_moi_chi_kho_minh(env, client_as):
    _, item, _ = make_po(env)
    keeper = _keeper(env, "thukho", "stock_doc", ALL_DOC)
    client = client_as(keeper)
    url = f"/api/stock/po-lines/{item.id}/deliveries"
    res = client.post(url, json={"warehouse_id": env.subs["TM1"].id})
    assert res.status_code == 403 and _error(res) == "Kho nhận không thuộc kho bạn được giao"
    assert client.post(url, json={"warehouse_id": env.subs["NM1"].id}).status_code == 200


def test_loc_kho_tinh_ca_kho_den_that(env, client_as):
    transit_sub = _transit(env)
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "2"}], actor=999, warehouse_id=env.subs["TM1"].id,
                    to_warehouse_id=transit_sub.id, dest_warehouse_id=env.subs["NM1"].id)
    boss = make_user(env, "quan_ly")
    grant(env, boss, "stock_doc", "all", ("read",))
    items = client_as(boss).get("/api/stock/docs", params={"warehouse_id": env.subs["NM1"].id}).json()["data"]["items"]
    assert [d["id"] for d in items] == [send.id]


def test_gan_thu_kho_409_chi_cung_cong_ty_va_chieu_kho_con(env):
    from app.modules.catalog.keeper_service import add_keeper
    from app.modules.catalog.model import Warehouse

    site = env.db.get(Warehouse, env.nm)
    user = make_user(env, "thukho")
    assign_keeper(env, env.subs["NML"], user.id, env.company_b.id)          # dòng cũ ở kho con, công ty B
    add_keeper(env.db, site, user.id, env.company.id, "", env.admin.id)       # công ty A: dòng gán khác, cho gán
    with pytest.raises(HTTPException) as err:
        add_keeper(env.db, site, user.id, env.company_b.id, "", env.admin.id)
    assert err.value.status_code == 409 and "kho con" in err.value.detail
    other = make_user(env, "thukho_2")
    add_keeper(env.db, site, other.id, None, "", env.admin.id)
    with pytest.raises(HTTPException) as err:                                 # chiều ngược: kho vật lý đã phủ kho con
        add_keeper(env.db, env.subs["NM1"], other.id, None, "", env.admin.id)
    assert err.value.status_code == 409 and "kho vật lý" in err.value.detail
    with pytest.raises(HTTPException) as err:                                 # lượt 4 N3: dòng trống công ty phủ cả công ty A
        add_keeper(env.db, env.subs["NM1"], other.id, env.company.id, "", env.admin.id)
    assert err.value.status_code == 409
    third = make_user(env, "thukho_3")
    assign_keeper(env, env.subs["NML"], third.id, env.company.id)            # dòng công ty A ở kho con
    with pytest.raises(HTTPException) as err:                                 # gán trống ở kho vật lý chồng lên dòng A
        add_keeper(env.db, site, third.id, None, "", env.admin.id)
    assert err.value.status_code == 409 and "kho con" in err.value.detail
    add_keeper(env.db, site, third.id, env.company_b.id, "", env.admin.id)    # công ty B không chồng: cho gán


def test_dieu_kien_kho_minh_doc_id_kho_mot_lan_va_du_ba_cot(env):
    """N2 hiệu năng: có phiên thì điều kiện là `cột IN (id kho mình)` cho đủ ba cột kho, khớp công ty của dòng gán; kết quả như
    câu đệ quy."""
    from app.modules.catalog.warehouse_rules import KEEPER_WAREHOUSE_COLUMNS, keeper_scope_cond
    from app.modules.stock.model import StockDoc

    keeper = _keeper(env, "thukho", "stock_doc")
    assign_keeper(env, env.subs["TM1"], keeper.id, env.company_b.id)
    sql = str(keeper_scope_cond(StockDoc, keeper.id, db=env.db))
    assert all(f"tab_stock_doc.{c} IN" in sql for c in KEEPER_WAREHOUSE_COLUMNS) and "tab_stock_doc.company_id" in sql
    docs = [make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], actor=999, warehouse_id=env.subs[c].id) for c in ("NM1", "TM1", "NM2")]
    docs.append(make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], actor=999, warehouse_id=env.subs["TM1"].id,
                         company_id=env.company_b.id))
    ids = [d.id for d in docs]

    def seen(cond):
        return {i for (i,) in env.db.query(StockDoc.id).filter(StockDoc.id.in_(ids), cond)}

    fast, slow = seen(keeper_scope_cond(StockDoc, keeper.id, db=env.db)), seen(keeper_scope_cond(StockDoc, keeper.id))
    assert fast == slow == {docs[0].id, docs[2].id, docs[3].id}


def test_nhan_thuong_hieu_trong_bo_chu_dung_chung(env, client_as):
    """A1 chốt 14/12: dòng tồn không thương hiệu ghi *Chưa có thương hiệu*; dòng nhận hàng (chưa nhập) của mã chưa có thương hiệu
    ghi *Chưa có thương hiệu (nhập kho là DEGO)*."""
    from app.modules.stock.model import StockBalance
    from app.modules.stock.report_service import _brand_label

    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=env.subs["NM1"].id, product_id=env.chai.id,
                            product_code=env.chai.code, brand_id=None, condition=1, owner_type=1, owner_id=0,
                            qty=D(3), value=D(3000), avg_cost=D(1000)))
    env.db.commit()
    boss = make_user(env, "quan_ly")
    grant(env, boss, "stock", "all", ("read",))
    rows = client_as(boss).get("/api/stock/balances").json()["data"]["items"]
    assert [r["brand_name"] for r in rows if r["brand_id"] is None] == ["Chưa có thương hiệu"]
    assert _brand_label({}, None) == "Chưa có thương hiệu"
    env.chai.brand_id = None
    env.db.commit()
    po, _, _ = make_po(env, warehouse="HL")
    receiver = make_user(env, "nhan_hang")
    grant(env, receiver, "goods_receipt", "all", ("read",))
    res = client_as(receiver).get(f"/api/goods-receipt/purchase-orders/{po.id}")
    assert res.status_code == 200, res.text
    assert [it["brand_name"] for it in res.json()["data"]["items"]] == ["Chưa có thương hiệu (nhập kho là DEGO)"]


# ── Rà lượt 4 (`reports/ra-ma-cum-b-luot-4.md`) N1, N2, N5 ─────────────────────────────────────────────────────────────

def test_n1_tai_khoan_khong_anh_xa_khong_nem_loi(env):
    """N1: tài khoản giả (SimpleNamespace, như tài khoản của trợ lý) đi qua điều kiện *kho mình* không ném lỗi, lùi về câu đệ quy."""
    from types import SimpleNamespace

    from app.core.auth import get_perm_profile
    from app.core.scoping import scope_condition
    from app.modules.stock.model import StockDoc

    keeper = _keeper(env, "thukho_gia", "stock_doc")
    fake = SimpleNamespace(id=keeper.id, employee_id=keeper.employee_id, email=keeper.email, is_active=True)
    cond = scope_condition(StockDoc, "stock_doc", fake, get_perm_profile(env.db, keeper), "read")
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], actor=999, warehouse_id=env.subs["NM1"].id)
    assert env.db.query(StockDoc.id).filter(StockDoc.id == doc.id, cond).scalar() == doc.id


def test_n2_cau_ghi_vao_dmh_va_dong_cho_khong_co_so_ton(env, monkeypatch):
    """N2: nhật ký ĐMH (đồng bộ giá) và dòng chờ (đồng bộ số nhận) ghi bản không số; nhận hàng che theo phạm vi tồn người bấm."""
    from app.core import audit
    from app.modules.stock import po_price_sync, po_receipt_sync, scope_guard
    from app.modules.stock.rules import Issue

    issue = Issue(1, "error", "Không đủ tồn: mã X tồn 2, cần 5", warehouse_id=env.subs["TM1"].id,
                  masked_message="Không đủ tồn: mã X")
    assert issue.public_message == "Không đủ tồn: mã X"
    assert Issue(1, "error", "Câu khác").public_message == "Câu khác"
    assert str(po_receipt_sync._sync_error([issue], "x", 1, 2)) == "Không đủ tồn: mã X"
    written = []
    monkeypatch.setattr(audit, "record", lambda *a, **k: written.append(a[5]))
    po_price_sync._report_failure(env.db, 1, "DMH1", env.admin.id, "PN1", "kho TM1", issue.message, issue.public_message)
    assert written and written[0].endswith(": Không đủ tồn: mã X")
    viewer = _stock_viewer(env, "xem_nm_n2")                                 # xem tồn chỉ kho NM
    assert scope_guard.stock_issue_texts(env.db, viewer, env.company.id, [issue]) == ["Không đủ tồn: mã X"]
    inside = Issue(1, "error", "Không đủ tồn: mã X tồn 2, cần 5", warehouse_id=env.subs["NM1"].id,
                   masked_message="Không đủ tồn: mã X")
    assert scope_guard.stock_issue_texts(env.db, viewer, env.company.id, [inside]) == [inside.message]


def test_n5_id_kho_minh_nho_trong_giao_dich_quen_khi_ghi_dong_gan(env):
    """N5: đọc id kho mình một lần mỗi giao dịch; ghi dòng gán thủ kho (flush) hoặc kết thúc giao dịch thì đọc lại."""
    from app.modules.catalog.model import WarehouseKeeper
    from app.modules.catalog.warehouse_rules import get_keeper_scopes

    user = make_user(env, "thukho_n5")
    assert get_keeper_scopes(env.db, user.id) == []
    assert user.id in env.db.info["keeper_scopes"]
    env.db.add(WarehouseKeeper(warehouse_id=env.subs["TM1"].id, user_id=user.id, company_id=None))
    env.db.flush()
    assert "keeper_scopes" not in env.db.info
    scopes = get_keeper_scopes(env.db, user.id)
    assert len(scopes) == 1 and env.subs["TM1"].id in scopes[0][0]
    env.db.commit()
    assert "keeper_scopes" not in env.db.info
