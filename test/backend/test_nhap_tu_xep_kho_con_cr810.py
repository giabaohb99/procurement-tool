"""bao-CR-810 — phiếu nhập ở kho vật lý tự xếp vào kho con (plan `doc/erp/kho/plans/261216-nhap-tu-xep-kho-con-va-bao-cao/`
mục 2 và mục 7 điểm 1 đến 10).

Tiêu chí: tách đúng kho con (Dùng được, Lỗi); một dòng bị chặn thì không phiếu nào vào sổ, phiếu gốc nguyên trạng;
hủy một phiếu của nhóm thì cả nhóm hủy, tồn về như cũ; luật 39 chặn nhập tay vào Hủy và miễn đúng ca; nhận ĐMH ở kho vật lý
vào đúng kho con và ĐMH cộng số; chủ hàng khác vào Giữ hộ; `POST /api/stock/receipt-route`; duyệt chung một phiên.

Plan 261216 rút gọn kho con (bao-CR-810): mỗi kho vật lý một ngăn Dùng được; mã nguyên liệu và mã bao bì vào chung ngăn đó, phiếu
chỉ tách khi có dòng Lỗi hoặc hàng giữ hộ. Bài cũ chờ ba phiếu Nguyên liệu, Bao bì, Lỗi đổi thành hai phiếu Dùng được, Lỗi; kho vật lý
dựng theo mẫu mới (không thêm ngăn của mẫu cũ), không gắn phân loại hàng cho kho con.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import build_stock_env, cancel, make_doc, post
from nhan_hang_factory import grant, keeper_env, make_po, make_user, received
from test_chuyen_hai_buoc_cr810 import _people
from test_duyet_phieu_kho_cr810 import _employee, _flow, _latest, _switch
from test_kho_ba_cap_cr810 import _site, _subs, _system

D = Decimal


@pytest.fixture
def env(db, client_as):  # noqa: F811
    """Kho vật lý NM (nhà máy) và TM (thương mại) theo mẫu MỚI: một ngăn Dùng được, Lỗi, Hủy."""
    from nhan_hang_factory import make_user as _make_user

    env = build_stock_env(db)
    (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc) = _system(db)
    env.admin = _make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    grant(env, env.admin, "stock", "all", ("read",))
    env.nm = _site(env, client_as, legacy_subs=False)
    env.tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    env.nms, env.tms = _subs(env, env.nm["id"]), _subs(env, env.tm["id"])
    return env


@pytest.fixture
def kho(env):  # noqa: F811
    """Mã chai thuộc Bao bì (Loại mã bao bì), thêm mã đường thuộc Nguyên liệu, mã sẽ bị đổi đơn vị sau khi lập phiếu để gây lỗi
    chặn lúc xác nhận. Không gắn phân loại hàng cho kho con (plan 261216 rút gọn kho con: bảng không còn đọc)."""
    from app.modules.catalog.model import ItemGroup
    from app.modules.product.model import Product

    db = env.db
    nl, bb = ItemGroup(code="NL", name="Nguyên liệu"), ItemGroup(code="BB", name="Bao bì")
    db.add_all([nl, bb])
    db.flush()
    env.chai.item_group_id, env.chai.item_group, env.chai.item_role = bb.id, "Bao bì", 1
    env.duong = Product(code="DUONG01", name="Đường thử", unit="Cái", item_group_id=nl.id, item_group="NL", item_role=2)
    env.khong_dvt = Product(code="KDVT01", name="Mã đổi đơn vị", unit="Cái", item_group_id=nl.id)
    db.add_all([env.duong, env.khong_dvt])
    db.commit()
    env.people = _people(env)
    return env


def _site_receipt(env, lines, *, actor=None, reason="NHAP_KHAC"):
    full = [{"unit_cost": "10", **ln} for ln in lines]
    return make_doc(env, 1, reason, full, actor=actor or env.people["maker"].id, warehouse_id=env.nm["id"])


def _three_lines(env):
    return [{"product_id": env.duong.id, "qty": "5"},
            {"product_id": env.chai.id, "qty": "3"},
            {"product_id": env.chai.id, "qty": "2", "condition": 2}]


def _confirm(client, doc_id):
    """Xác nhận qua API; bị chặn thì máy trả 400 kèm kết quả ở `error.details`."""
    res = client.post(f"/api/stock/docs/{doc_id}/confirm", json={"acknowledged": True})
    if res.status_code == 400:
        return res.json()["error"]["details"]
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _group(env, root_id):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).filter((StockDoc.id == root_id) | (StockDoc.group_doc_id == root_id)).order_by(StockDoc.id).all()


def _qty(env, warehouse, product, condition=1, owner_type=1):
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    rows = env.db.query(StockBalance).filter(StockBalance.warehouse_id == warehouse.id, StockBalance.product_id == product.id,
                                             StockBalance.condition == condition, StockBalance.owner_type == owner_type).all()
    return sum((D(str(r.qty)) for r in rows), D(0))


# ---------------------------------------------------------------- tách và xác nhận


def test_tach_hai_phieu_dung_duoc_va_loi(kho, client_as):  # noqa: F811
    #  Plan 261216 rút gọn kho con mục 3.2: mã nguyên liệu và mã bao bì cùng vào ngăn Dùng được; chỉ dòng Lỗi tách phiếu riêng.
    from app.core.stock_codes import StockDocStatus

    env = kho
    root = _site_receipt(env, _three_lines(env))
    data = _confirm(client_as(env.people["boss"]), root.id)
    assert data["posted"], data
    docs = _group(env, root.id)
    assert len(docs) == 2 and all(int(d.status) == int(StockDocStatus.POSTED) for d in docs)
    by_sub = {d.warehouse_id: d for d in docs}
    assert set(by_sub) == {env.nms["NM1"].id, env.nms["NML"].id}
    assert docs[0].id == root.id and docs[0].group_doc_id is None
    assert all(d.group_doc_id == root.id for d in docs[1:])
    assert _qty(env, env.nms["NM1"], env.duong) == D(5)
    assert _qty(env, env.nms["NM1"], env.chai) == D(3)
    assert _qty(env, env.nms["NML"], env.chai, condition=2) == D(2)

    detail = client_as(env.people["boss"]).get(f"/api/stock/docs/{docs[1].id}").json()["data"]
    group = detail["group"]
    assert group["root_id"] == root.id and len(group["docs"]) == 2
    assert [g["is_root"] for g in group["docs"]].count(True) == 1


def test_mot_kho_con_thi_chi_doi_kho_phieu_goc(kho, client_as):  # noqa: F811
    env = kho
    root = _site_receipt(env, [{"product_id": env.chai.id, "qty": "4"}, {"product_id": env.chai.id, "qty": "1",
                                                                          "brand_id": env.aba.id}])
    assert _confirm(client_as(env.people["boss"]), root.id)["posted"]
    docs = _group(env, root.id)
    assert len(docs) == 1 and docs[0].warehouse_id == env.nms["NM1"].id


def test_mot_dong_bi_chan_thi_khong_phieu_nao_vao_so(kho, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.stock.model import StockDocLine

    env = kho
    lines = _three_lines(env) + [{"product_id": env.khong_dvt.id, "qty": "1"}]
    root = _site_receipt(env, lines)
    env.khong_dvt.unit = "Cuộn"                      # đổi đơn vị sau khi lập: luật 4 chặn dòng 4 lúc xác nhận
    env.db.commit()
    data = _confirm(client_as(env.people["boss"]), root.id)
    assert not data["posted"] and data["errors"], data
    docs = _group(env, root.id)
    assert len(docs) == 1
    assert int(docs[0].status) == int(StockDocStatus.DRAFT) and docs[0].warehouse_id == env.nm["id"]
    assert env.db.query(StockDocLine).filter(StockDocLine.doc_id == root.id).count() == 4
    for code in ("NM1", "NML"):
        assert _qty(env, env.nms[code], env.chai, condition=2 if code == "NML" else 1) == 0
    assert _qty(env, env.nms["NM1"], env.duong) == 0


def test_dong_hang_giu_ho_khong_co_kho_con_giu_ho_thi_bao_loi(kho, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    env = kho
    root = _site_receipt(env, [{"product_id": env.chai.id, "qty": "1"},
                               {"product_id": env.chai.id, "qty": "1", "owner_type": 2, "owner_id": env.supplier.id}])
    data = _confirm(client_as(env.people["boss"]), root.id)
    assert not data["posted"]
    assert any("Giữ hộ" in e["message"] for e in data["errors"]), data
    assert int(_group(env, root.id)[0].status) == int(StockDocStatus.DRAFT)


def test_xem_truoc_phieu_nhap_o_kho_vat_ly_khong_ghi_gi(kho, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    env = kho
    root = _site_receipt(env, _three_lines(env))
    res = client_as(env.people["boss"]).post(f"/api/stock/docs/{root.id}/preview", json={})
    assert res.status_code == 200, res.text
    docs = _group(env, root.id)
    assert len(docs) == 1 and int(docs[0].status) == int(StockDocStatus.DRAFT) and docs[0].warehouse_id == env.nm["id"]


# ---------------------------------------------------------------- hủy cả nhóm


def test_huy_mot_phieu_con_thi_ca_nhom_huy_ton_ve_nhu_cu(kho, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    env = kho
    root = _site_receipt(env, _three_lines(env))
    assert _confirm(client_as(env.people["boss"]), root.id)["posted"]
    docs = _group(env, root.id)
    result = cancel(env, docs[1])
    assert result.posted, [i.message for i in result.errors]
    docs = _group(env, root.id)
    assert all(int(d.status) == int(StockDocStatus.CANCELLED) for d in docs if not d.reverses_doc_id)
    assert _qty(env, env.nms["NM1"], env.duong) == 0
    assert _qty(env, env.nms["NM1"], env.chai) == 0
    assert _qty(env, env.nms["NML"], env.chai, condition=2) == 0


def test_huy_qua_api_ca_nhom(kho, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.stock.model import StockDoc

    env = kho
    boss = client_as(env.people["boss"])
    root = _site_receipt(env, _three_lines(env))
    assert _confirm(boss, root.id)["posted"]
    res = boss.post(f"/api/stock/docs/{root.id}/cancel", json={"reason": "lập nhầm"})
    assert res.status_code == 200, res.text
    env.db.expire_all()
    members = env.db.query(StockDoc).filter((StockDoc.id == root.id) | (StockDoc.group_doc_id == root.id)).all()
    assert {int(d.status) for d in members if d.id == root.id or d.group_doc_id == root.id} == {int(StockDocStatus.CANCELLED)}
    assert _qty(env, env.nms["NM1"], env.duong) == 0


# ---------------------------------------------------------------- luật 39


def test_luat_39_chan_nhap_tay_vao_huy(kho):  # noqa: F811
    env = kho
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "5"}], warehouse_id=env.nms["NMH"].id)
    result = post(env, doc)
    assert not result.posted
    assert any(i.rule == 39 and "phiếu hủy" in i.message for i in result.errors), [i.message for i in result.errors]


def test_luat_39_mien_nhap_ton_dau_va_chuyen_huy(kho):  # noqa: F811
    env = kho
    opening = make_doc(env, 1, "NHAP_DAU", [{"qty": "2", "unit_cost": "5"}], warehouse_id=env.nms["NMH"].id)
    result = post(env, opening)
    assert not any(i.rule == 39 for i in result.errors), [i.message for i in result.errors]

    stock = make_doc(env, 1, "NHAP_KHAC", [{"qty": "3", "unit_cost": "5"}], warehouse_id=env.nms["NM1"].id)
    assert post(env, stock).posted
    scrap = make_doc(env, 3, "CHUYEN_HUY", [{"qty": "1", "to_brand_id": env.ida.id}], warehouse_id=env.nms["NM1"].id,
                     dest_warehouse_id=env.nms["NMH"].id, note="hỏng")
    result = post(env, scrap)
    assert not any(i.rule == 39 for i in result.errors), [i.message for i in result.errors]


# ---------------------------------------------------------------- nhận theo ĐMH ở kho vật lý


def _site_keeper(env):
    from app.modules.catalog.model import Warehouse

    return keeper_env(env, warehouse=env.db.get(Warehouse, env.nm["id"]))


def test_nhan_dmh_o_kho_vat_ly_vao_dung_kho_con_va_dmh_cong(kho, client_as):  # noqa: F811
    from app.modules.stock.model import StockDoc

    env = kho
    po, item, (d1,) = make_po(env, warehouse="NM")
    keeper = _site_keeper(env)
    client = client_as(keeper)
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}")
    assert detail.status_code == 200, detail.text
    sites = [w for w in detail.json()["data"]["my_warehouses"] if w.get("is_site")]
    assert sites and sites[0]["code"] == "NM" and any(s["id"] == env.nms["NM1"].id for s in sites[0]["subs"])

    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "warehouse_code": "NM", "qty": "60", "delivery_id": d1.id})
    assert res.status_code == 200, res.text
    env.db.expire_all()
    doc = env.db.query(StockDoc).filter(StockDoc.source_id == po.id).order_by(StockDoc.id.desc()).first()
    assert doc.warehouse_id == env.nms["NM1"].id
    assert received(env, d1) == D(60)
    assert _qty(env, env.nms["NM1"], env.chai) == D(60)


def test_nhan_dmh_tinh_trang_loi_vao_kho_con_loi(kho, client_as):  # noqa: F811
    from app.modules.stock.model import StockDoc

    env = kho
    po, item, (d1,) = make_po(env, warehouse="NM")
    client = client_as(_site_keeper(env))
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "warehouse_code": "NM", "qty": "5", "delivery_id": d1.id, "condition": 2})
    assert res.status_code == 200, res.text
    env.db.expire_all()
    doc = env.db.query(StockDoc).filter(StockDoc.source_id == po.id).order_by(StockDoc.id.desc()).first()
    assert doc.warehouse_id == env.nms["NML"].id
    assert _qty(env, env.nms["NML"], env.chai, condition=2) == D(5)


# ---------------------------------------------------------------- receipt-route


def _route(client, env, lines):
    res = client.post("/api/stock/receipt-route", json={"site_id": env.nm["id"], "lines": lines})
    assert res.status_code == 200, res.text
    return res.json()["data"]


def test_receipt_route_tra_kho_con_tung_dong(kho, client_as):  # noqa: F811
    env = kho
    boss = client_as(env.people["boss"])
    rows = _route(boss, env, [{"product_id": env.duong.id}, {"product_id": env.chai.id},
                              {"product_id": env.chai.id, "condition": 2}, {"product_id": env.chai.id, "condition": 4},
                              {"product_id": env.chai.id, "owner_type": 2}, {"product_id": 999999}])
    #  Plan 261216 rút gọn kho con: nguyên liệu, bao bì cùng ngăn Dùng được; Chờ kiểm khi kho không có ngăn Chờ kiểm vào ngăn
    #  Dùng được. Mỗi dòng trả Loại mã, Phân loại của mã.
    assert [r["warehouse_id"] for r in rows[:4]] == [env.nms[c].id for c in ("NM1", "NM1", "NML", "NM1")]
    assert rows[1]["sub_kind"] == 1 and rows[1]["uses_stock_ledger"] is True and rows[1]["warehouse_name"]
    assert (rows[0]["item_role"], rows[0]["item_role_label"], rows[0]["item_group"]) == (2, "Nguyên liệu", "Nguyên liệu")
    assert (rows[1]["item_role"], rows[1]["item_group"]) == (1, "Bao bì")
    assert rows[4]["warehouse_id"] is None and "Giữ hộ" in rows[4]["error"]
    assert rows[5]["error"] == "Mã hàng không tồn tại"

    res = client_as(env.admin).post(f"/api/stock/sites/{env.nm['id']}/subs", json={"name": "Giữ hộ khách", "sub_kind": 4})
    assert res.status_code == 200, res.text
    held = _route(boss, env, [{"product_id": env.chai.id, "owner_type": 2}])[0]
    assert held["sub_kind"] == 4 and not held["error"]

    res = boss.post("/api/stock/receipt-route", json={"site_id": env.nms["NM1"].id, "lines": [{"product_id": env.chai.id}]})
    assert res.status_code == 400


def test_receipt_route_can_quyen_lap_phieu(kho, client_as):  # noqa: F811
    env = kho
    reader = make_user(env, "chi_doc_kho")
    grant(env, reader, "stock_doc", "all", ("read",))
    res = client_as(reader).post("/api/stock/receipt-route", json={"site_id": env.nm["id"], "lines": []})
    assert res.status_code == 403


def test_chu_hang_khac_vao_giu_ho(kho, client_as):  # noqa: F811
    env = kho
    boss = client_as(env.people["boss"])
    res = client_as(env.admin).post(f"/api/stock/sites/{env.nm['id']}/subs", json={"name": "Giữ hộ khách", "sub_kind": 4})
    assert res.status_code == 200, res.text
    held_id = res.json()["data"]["id"]
    root = _site_receipt(env, [{"product_id": env.chai.id, "qty": "2"},
                               {"product_id": env.chai.id, "qty": "1", "owner_type": 2, "owner_id": env.supplier.id}])
    data = _confirm(boss, root.id)
    assert data["posted"], data
    subs = {d.warehouse_id for d in _group(env, root.id)}
    assert subs == {env.nms["NM1"].id, held_id}


# ---------------------------------------------------------------- duyệt chung một phiên


def test_nhom_phieu_nhap_duyet_chung_mot_phien(kho, client_as):  # noqa: F811
    env = kho
    who = env.people
    for key in ("boss", "maker"):
        _employee(env, who[key], key)
    kt = make_user(env, "ke_toan_nhom")
    grant(env, kt, "stock_doc", "all", ("read",))
    _employee(env, kt, "kt")
    _switch(env)
    _flow(env, [kt.employee_id])
    boss = client_as(who["boss"])
    root = _site_receipt(env, _three_lines(env))
    assert _confirm(boss, root.id)["posted"]
    docs = _group(env, root.id)
    instance = _latest(env, root.id)
    assert instance is not None
    assert all(_latest(env, d.id) is None for d in docs[1:])
    review = boss.get(f"/api/stock/docs/{docs[1].id}").json()["data"]["review"]
    assert review["group_root_id"] == root.id and review["instance_id"] == instance.id
    res = boss.post(f"/api/stock/docs/{docs[1].id}/start-review")
    assert res.status_code == 400, res.text


# ---------------------------------------------------------------- in


def test_in_phieu_goc_ra_moi_dong_cua_nhom_phieu_con_in_rieng(kho, client_as):  # noqa: F811
    env = kho
    grant(env, env.people["boss"], "stock_doc", "all", ("print",))
    boss = client_as(env.people["boss"])
    root = _site_receipt(env, _three_lines(env))
    assert _confirm(boss, root.id)["posted"]
    docs = _group(env, root.id)
    res = boss.get(f"/api/stock/docs/{root.id}/print")
    assert res.status_code == 200, res.text
    sheet = res.json()["data"]["sheets"][0]
    assert "target_sub_name" in sheet["columns"] and len(sheet["lines"]) == 3
    assert len({ln["target_sub_name"] for ln in sheet["lines"]}) == 2
    child = boss.get(f"/api/stock/docs/{docs[1].id}/print").json()["data"]["sheets"][0]
    assert "target_sub_name" not in child["columns"] and len(child["lines"]) == 1


# ---------------------------------------------------------------- chi phí kèm chia theo nhóm (bản rà gói A mục 1)


def _value_all(env):
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    return sum((D(str(r.value)) for r in env.db.query(StockBalance).all()), D(0))


def _value(env, warehouse):
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    return sum((D(str(r.value)) for r in env.db.query(StockBalance).filter(StockBalance.warehouse_id == warehouse.id)), D(0))


def _preview_total(client, doc_id):
    res = client.post(f"/api/stock/docs/{doc_id}/preview", json={})
    assert res.status_code == 200, res.text
    return sum((D(str(ln["amount"])) for ln in res.json()["data"]["lines"] if ln.get("amount") is not None), D(0))


def test_chi_phi_kem_chia_cho_moi_nhom_theo_gia_tri(kho, client_as):  # noqa: F811
    env = kho
    boss = client_as(env.people["boss"])
    lines = [{"product_id": env.duong.id, "qty": "10", "unit_cost": "100000"}]          # 1.000.000 dùng được
    lines += [{"product_id": env.chai.id, "qty": "10", "unit_cost": "80000", "condition": 2}
              for _ in range(5)]                                                          # 4.000.000 hàng lỗi
    root = _site_receipt(env, lines)
    root.extra_cost, root.extra_cost_in_stock = D("5000000"), True
    env.db.commit()
    assert _preview_total(boss, root.id) == D("10000000")          # xem trước khớp lúc xác nhận
    assert _confirm(boss, root.id)["posted"]
    docs = _group(env, root.id)
    assert sum((D(str(d.extra_cost)) for d in docs), D(0)) == D("5000000")
    assert _value(env, env.nms["NM1"]) == D("2000000")             # 1.000.000 + 1/5 chi phí
    assert _value(env, env.nms["NML"]) == D("8000000")             # 4.000.000 + 4/5 chi phí
    assert _value_all(env) == D("10000000")

    assert cancel(env, docs[1]).posted
    assert _value_all(env) == 0


def test_chi_phi_kem_khong_mat_khi_nhom_goc_la_giu_ho(kho, client_as):  # noqa: F811
    env = kho
    boss = client_as(env.people["boss"])
    res = client_as(env.admin).post(f"/api/stock/sites/{env.nm['id']}/subs", json={"name": "Giữ hộ khách", "sub_kind": 4})
    assert res.status_code == 200, res.text
    held = env.db.get(type(env.nms["NM1"]), res.json()["data"]["id"])
    root = _site_receipt(env, [{"product_id": env.chai.id, "qty": "5", "unit_cost": "0", "owner_type": 2,
                                "owner_id": env.supplier.id},
                               {"product_id": env.chai.id, "qty": "10", "unit_cost": "1000"},
                               {"product_id": env.duong.id, "qty": "10", "unit_cost": "3000"}])
    root.extra_cost, root.extra_cost_in_stock = D("1000.01"), True
    env.db.commit()
    assert _preview_total(boss, root.id) == D("41000.01")
    assert _confirm(boss, root.id)["posted"]
    docs = _group(env, root.id)
    assert docs[0].warehouse_id == held.id and D(str(docs[0].extra_cost)) == 0
    assert sum((D(str(d.extra_cost)) for d in docs), D(0)) == D("1000.01")
    assert _value(env, held) == 0
    assert _value_all(env) == D("41000.01")                        # 40.000 tiền hàng + 1.000,01 chi phí
    assert cancel(env, docs[0]).posted
    assert _value_all(env) == 0


def test_chi_phi_kem_khong_tinh_vao_ton_giu_o_phieu_goc(kho, client_as):  # noqa: F811
    env = kho
    root = _site_receipt(env, _three_lines(env))
    root.extra_cost, root.extra_cost_in_stock = D("900"), False
    env.db.commit()
    assert _confirm(client_as(env.people["boss"]), root.id)["posted"]
    docs = _group(env, root.id)
    assert [D(str(d.extra_cost)) for d in docs] == [D("900"), D(0)]


# ---------------------------------------------------------------- receipt-route theo kho mình (bản rà gói A mục 2)


def test_receipt_route_thu_kho_chi_hoi_kho_minh(kho, client_as):  # noqa: F811
    env = kho
    keeper = client_as(env.people["dst"])                          # thủ kho TM, phạm vi của mình
    body = {"lines": [{"product_id": env.chai.id}]}
    assert keeper.post("/api/stock/receipt-route", json={"site_id": env.nm["id"], **body}).status_code == 403
    res = keeper.post("/api/stock/receipt-route", json={"site_id": env.tm["id"], **body})
    assert res.status_code == 200 and res.json()["data"][0]["warehouse_id"] == env.tms["TM1"].id, res.text


# ---------------------------------------------------------------- lập lại phiếu gốc đã hủy (bản rà gói A mục 3)


def test_lap_lai_phieu_goc_da_huy_chep_du_dong_ca_nhom_o_kho_vat_ly(kho, client_as):  # noqa: F811
    from app.modules.stock.model import StockDoc, StockDocLine

    env = kho
    boss = client_as(env.people["boss"])
    root = _site_receipt(env, _three_lines(env))
    root.extra_cost, root.extra_cost_in_stock = D("300"), True
    env.db.commit()
    assert _confirm(boss, root.id)["posted"]
    assert cancel(env, root).posted
    res = boss.post(f"/api/stock/docs/{root.id}/copy")
    assert res.status_code == 201, res.text
    env.db.expire_all()
    copy = env.db.get(StockDoc, res.json()["data"]["id"])
    assert copy.warehouse_id == env.nm["id"] and copy.replaces_doc_id == root.id and D(str(copy.extra_cost)) == D("300")
    rows = env.db.query(StockDocLine).filter(StockDocLine.doc_id == copy.id).order_by(StockDocLine.line_no).all()
    assert [(r.product_id, D(str(r.qty)), int(r.condition)) for r in rows] == [
        (env.duong.id, D(5), 1), (env.chai.id, D(3), 1), (env.chai.id, D(2), 2)]
