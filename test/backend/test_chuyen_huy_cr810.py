"""bao-CR-810 phase-02 phần A2 — chuyển hủy nhanh (`POST /docs/scrap-draft`), kho con Hủy chỉ ra bằng xuất hủy (luật 35), quyền
riêng `stock_scrap.cancel` để hủy phiếu đã đưa hàng vào Hủy, khóa dòng tồn ở tra tồn `by_stock_line=1`.

Tiêu chí: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-02-chuyen-hai-buoc-va-mau-in.md` mục 14.4 (phần A2), mục 11.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import CHECKER, MAKER, make_doc, post, receipt
from nhan_hang_factory import build_stock_env, grant, make_user
from test_kho_ba_cap_cr810 import _site, _subs, _system

D = Decimal
ALL_DOC = ("read", "create", "write", "delete", "approve", "cancel")


@pytest.fixture
def env(db, client_as):  # noqa: F811
    env = build_stock_env(db)
    (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc) = _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    grant(env, env.admin, "stock", "all", ("read",))
    env.nm = _site(env, client_as)
    env.nms = _subs(env, env.nm["id"])
    env.boss = make_user(env, "quan_ly_kho")
    grant(env, env.boss, "stock_doc", "all", ALL_DOC)
    grant(env, env.boss, "stock", "all", ("read",))
    return env


def _qty(env, sub, *, product=None):
    from sqlalchemy import func

    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    q = env.db.query(func.coalesce(func.sum(StockBalance.qty), 0)).filter(StockBalance.warehouse_id == env.nms[sub].id)
    if product is not None:
        q = q.filter(StockBalance.product_id == product.id)
    return D(str(q.scalar()))


def _line(env, product, qty, **over):
    return {"product_id": product.id, "brand_id": env.ida.id, "condition": 1, "lot_id": None, "owner_type": 1, "owner_id": 0,
            "qty": str(qty), **over}


def _draft(client, env, lines, sub="NM2", **over):
    body = {"company_id": env.company.id, "from_sub_id": env.nms[sub].id, "note": "Móp khi bốc xếp", "lines": lines, **over}
    return client.post("/api/stock/docs/scrap-draft", json=body)


def _into_scrap(env, qty="2", sub="NM2"):
    """Phiếu chuyển dạng hủy đã xác nhận (người lập MAKER, người xác nhận CHECKER)."""
    doc = make_doc(env, 3, "CHUYEN_HUY", [{"qty": qty, "to_brand_id": env.ida.id}], warehouse_id=env.nms[sub].id,
                   to_warehouse_id=env.nms["NMH"].id, note="Hỏng")
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    return doc


def test_chon_hai_dong_ra_mot_phieu_nhap_dung_so_dung_kho_huy(env, client_as):  # noqa: F811
    receipt(env, "40", "10", warehouse_id=env.nms["NM2"].id)
    receipt(env, "12", "5", warehouse_id=env.nms["NM2"].id, line={"product_id": env.nhan.id})
    client = client_as(env.boss)
    #  Màn 8, cách xem mỗi mã mỗi kho con: dòng mang đủ khóa dòng tồn khi gọi by_stock_line=1.
    rows = client.get("/api/stock/lookup", params={"mode": "sub", "sub_kind": 1, "by_stock_line": 1}).json()["data"]["items"]
    keys = {(r["product_id"], r["company_id"], r["condition"], r["lot_id"], r["owner_type"], r["owner_id"]) for r in rows}
    assert keys == {(env.chai.id, env.company.id, 1, None, 1, 0), (env.nhan.id, env.company.id, 1, None, 1, 0)}
    assert {r["owner_name"] for r in rows} == {env.company.name}       # tên chủ hàng như SubStockRow (A1 15/12)
    plain = client.get("/api/stock/lookup", params={"mode": "sub", "sub_kind": 1}).json()["data"]["items"]
    assert {r["company_id"] for r in plain} == {None} and {r["owner_name"] for r in plain} == {""}
    res = _draft(client, env, [_line(env, env.chai, "3.5"), _line(env, env.nhan, "10")])
    assert res.status_code == 201, res.text
    doc = res.json()["data"]
    assert (doc["status"], doc["transfer_kind"], doc["to_warehouse_id"], doc["note"]) == (1, 2, env.nms["NMH"].id, "Móp khi bốc xếp")
    assert sorted(D(str(ln["qty"])) for ln in doc["lines"]) == [D("3.5"), D("10")]
    assert _qty(env, "NM2") == 52 and _qty(env, "NMH") == 0       # nháp: hàng chưa đổi chỗ


def test_vuot_ton_hang_giu_ho_kho_khong_co_huy_bi_chan(env, client_as):  # noqa: F811
    from app.modules.catalog.model import Warehouse

    receipt(env, "5", "10", warehouse_id=env.nms["NM2"].id)
    client = client_as(env.boss)
    res = _draft(client, env, [_line(env, env.chai, "6")])
    assert res.status_code == 400 and "vượt tồn" in res.text
    res = _draft(client, env, [_line(env, env.chai, "1", owner_type=2, owner_id=env.supplier.id)])
    assert res.status_code == 400 and "giữ hộ" in res.text
    res = _draft(client, env, [_line(env, env.chai, "1")], sub="NMH")
    assert res.status_code == 400
    assert _draft(client, env, [_line(env, env.chai, "1")], note="  ").status_code == 422
    scrap = env.db.get(Warehouse, env.nms["NMH"].id)
    scrap.is_active = False
    env.db.commit()
    res = _draft(client, env, [_line(env, env.chai, "1")])
    assert res.status_code == 400 and "chưa có kho con Chờ hủy" in res.text


def test_moi_loi_ra_khoi_huy_bi_chan_tru_xuat_huy_va_dieu_chinh(env, client_as):  # noqa: F811
    receipt(env, "10", "10", warehouse_id=env.nms["NM2"].id)
    _into_scrap(env, "5")
    scrap = env.nms["NMH"].id
    back = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id}], warehouse_id=scrap,
                    to_warehouse_id=env.nms["NM1"].id, note="Lấy lại")
    result = post(env, back)
    assert not result.posted and any(i.rule == 35 for i in result.errors)
    other_issue = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], warehouse_id=scrap)
    assert any(i.rule == 35 for i in post(env, other_issue).errors)
    res = client_as(env.boss).post("/api/stock/docs/internal-move", json={
        "company_id": env.company.id, "from_sub_id": scrap, "to_sub_id": env.nms["NM1"].id,
        "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "1"}]})
    assert res.status_code == 400 and "chỉ ra bằng phiếu xuất hủy" in res.text
    adjust = make_doc(env, 4, "DC_KIEM_KE", [{"qty": "-1"}], warehouse_id=scrap)
    assert post(env, adjust).posted
    out = make_doc(env, 2, "XUAT_HUY", [{"qty": "2"}], warehouse_id=scrap)
    result = post(env, out)
    assert result.posted, [i.message for i in result.errors]
    assert _qty(env, "NMH") == 2


def test_huy_phieu_vao_huy_can_quyen_rieng_ca_ma_2_va_ma_0_cu(env, client_as):  # noqa: F811
    receipt(env, "10", "10", warehouse_id=env.nms["NM2"].id)
    #  Có `stock_doc.cancel` phủ phiếu (phạm vi toàn bộ) nhưng không có `stock_scrap.cancel`.
    keeper = make_user(env, "nguoi_huy_thuong")
    grant(env, keeper, "stock_doc", "all", ALL_DOC)
    new = _into_scrap(env, "2")
    old = _into_scrap(env, "3")
    from app.modules.stock.model import StockDoc

    env.db.get(StockDoc, old.id).transfer_kind = 0                # phiếu cũ trước phase-02 (mã 0) vào Hủy
    env.db.commit()
    for doc in (new, old):
        res = client_as(keeper).post(f"/api/stock/docs/{doc.id}/cancel", json={"reason": "lỡ tay"})
        assert res.status_code == 403 and "kho Chờ hủy" in res.text, res.text
        detail = client_as(keeper).get(f"/api/stock/docs/{doc.id}").json()["data"]
        assert detail["cancel_needs_scrap"] is True and detail["can_cancel"] is False
    grant(env, env.boss, "stock_scrap", "all", ("cancel",))
    for doc in (new, old):
        res = client_as(env.boss).post(f"/api/stock/docs/{doc.id}/cancel", json={"reason": "lỡ tay"})
        assert res.status_code == 200, res.text
    assert _qty(env, "NMH") == 0 and _qty(env, "NM2") == 10


def test_lap_tay_vao_huy_loai_phat_hien_loi_nguoi_lap_khong_tu_xac_nhan(env):
    """N-c: luật 21 xét theo kho nhận là Hủy, không theo loại nhập xuất."""
    receipt(env, "5", "10", warehouse_id=env.nms["NM2"].id)
    doc = make_doc(env, 3, "PHAT_HIEN_LOI", [{"qty": "1", "to_brand_id": env.ida.id}], warehouse_id=env.nms["NM2"].id,
                   to_warehouse_id=env.nms["NMH"].id, note="Rách")
    result = post(env, doc, actor=MAKER)
    assert not result.posted and any(i.rule == 21 for i in result.errors)
    assert post(env, doc, actor=CHECKER).posted


def test_quan_ly_thu_mua_khong_co_stock_scrap():
    """N-d: `stock_scrap` nằm trong `_SYS_ENTITIES`, vai Quản lý thu mua không tự có; vai quản lý kho có, phạm vi công ty."""
    from app import seed

    assert "stock_scrap" not in seed._PUR_MANAGER_PERMS
    assert seed.STD_ROLES["stock_manager"]["perms"]["stock_scrap"] == (["cancel"], "company")


def test_xoa_nhap_chuyen_huy_binh_thuong(env, client_as):  # noqa: F811
    receipt(env, "5", "10", warehouse_id=env.nms["NM2"].id)
    client = client_as(env.boss)
    doc = _draft(client, env, [_line(env, env.chai, "5")]).json()["data"]
    assert client.delete(f"/api/stock/docs/{doc['id']}").status_code == 200
