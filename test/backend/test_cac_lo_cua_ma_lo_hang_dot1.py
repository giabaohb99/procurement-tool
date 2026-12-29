"""Màn Lô hàng đợt 1, phần Agent 3 (2): `GET /api/stock/items/{mã}/lots` (plan 261229-man-lo-hang-dot-1 mục 3.3, 6, 8.1).

Tổng tồn các lô cộng *Chưa ghi lô* bằng tồn của mã ở mọi kho và mọi bộ lọc; mỗi lô mỗi kho một dòng; hạn gần nhất trước, chưa
ghi hạn nằm cuối; phân trang; không trả tiền; người chỉ có một kho không thấy lô kho khác. Dữ liệu giả.
"""
from datetime import timedelta
from decimal import Decimal

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import assign_keeper, grant, make_user
from test_bao_cao_kho_cum_d_cr810 import env  # noqa: F401 — fixture hai kho vật lý NM, TM

D = Decimal


def _lot(env, no, exp_days=None, supplier=None):
    from app.core.vn_time import vn_today
    from app.modules.stock.model import StockLot

    lot = StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no=no,
                   supplier_id=(supplier or env.supplier).id if supplier is not False else None,
                   exp_date=vn_today() + timedelta(days=exp_days) if exp_days is not None else None)
    env.db.add(lot)
    env.db.commit()
    return lot


def _bal(env, warehouse, qty, lot=None, brand=None, owner_type=1):
    from app.modules.stock.model import StockBalance

    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=warehouse.id, product_id=env.chai.id,
                            product_code=env.chai.code, brand_id=(brand or env.ida).id, condition=1, owner_type=owner_type,
                            owner_id=0 if owner_type == 1 else env.supplier.id, lot_id=lot.id if lot is not None else None, qty=D(qty), value=D(qty) * 10,
                            avg_cost=D(10)))
    env.db.commit()


def _usable(subs, site_code):
    return subs[f"{site_code}1"]


def _world(env):
    nm, tm = _usable(env.nm_subs, "NM"), _usable(env.tm_subs, "TM")
    near, far, none = _lot(env, "L-GAN", 5), _lot(env, "L-XA", 300), _lot(env, "L-KHONG-HAN")
    _bal(env, nm, 100, near)
    _bal(env, tm, 40, near)            # một lô ở hai kho: hai dòng
    _bal(env, nm, 70, far)
    _bal(env, nm, 30, none)
    _bal(env, nm, 25)                  # chưa ghi lô
    _bal(env, tm, 15, brand=env.aba)   # chưa ghi lô, thương hiệu khác
    return near, far, none


def _lots(client, code, **params):
    res = client.get(f"/api/stock/items/{code}/lots", params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _kpi_qty(client, code, **params):
    """Ô tồn của chi tiết mã (*Tồn tại kho* / *Kho tổng*): thẻ lô phải khớp số này (Agent 4 rà 29/12)."""
    res = client.get(f"/api/stock/items/{code}", params=params)
    assert res.status_code == 200, res.text
    return D(str(res.json()["data"]["kpi"]["qty"]))


def _scrap_sub(env):
    return next(w for w in env.nm_subs.values() if int(w.sub_kind or 0) == 5)


def _not_counted(env):
    """Hàng không tính vào tồn: lô ở ngăn Chờ hủy, lô giữ hộ ở ngăn Dùng được, giữ hộ ở Đang vận chuyển (plan 0.2 mục 9)."""
    _bal(env, _scrap_sub(env), 9, _lot(env, "L-CHO-HUY", 10))
    _bal(env, _usable(env.nm_subs, "NM"), 7, _lot(env, "L-GIU-HO", 20), owner_type=2)
    _bal(env, env.transit_sub, 4, owner_type=2)


def test_tong_lo_cong_chua_ghi_lo_bang_ton_cua_ma_moi_bo_loc(env, client_as):
    _world(env)
    client = client_as(env.viewer)
    for params in ({}, {"warehouse_id": env.nm.id}, {"site_id": env.tm.id}, {"brand_id": env.ida.id},
                   {"company_id": env.company.id}, {"warehouse_id": _usable(env.nm_subs, "NM").id}):
        data = _lots(client, env.chai.code, page_size=100, **params)
        lots_sum = sum(D(str(i["qty"])) for i in data["items"])
        assert lots_sum + D(str(data["no_lot_qty"])) == D(str(data["total_qty"])), params
    for site in (None, env.nm, env.tm):     # bằng ô tồn của trang chi tiết mã
        params = {"site_id": site.id} if site is not None else {}
        assert D(str(_lots(client, env.chai.code, **params)["total_qty"])) == _kpi_qty(client, env.chai.code, **params)
    everything = _lots(client, env.chai.code)
    assert D(str(everything["total_qty"])) == D("280") and D(str(everything["no_lot_qty"])) == D("40")


def test_moi_lo_moi_kho_mot_dong_han_gan_truoc_khong_han_cuoi(env, client_as):
    near, far, none = _world(env)
    data = _lots(client_as(env.viewer), env.chai.code)
    rows = [(i["lot_no"], i["warehouse"]["name"], D(str(i["qty"]))) for i in data["items"]]
    assert rows == [("L-GAN", "Kho thương mại", D("40")), ("L-GAN", "Nhà máy thử", D("100")),
                    ("L-XA", "Nhà máy thử", D("70")), ("L-KHONG-HAN", "Nhà máy thử", D("30"))]
    assert data["total"] == 4 and data["lot_count"] == 3
    first = data["items"][0]
    assert first["days_left"] == 5 and first["supplier"]["id"] == env.supplier.id
    assert data["items"][-1]["exp_date"] is None and data["items"][-1]["days_left"] is None
    assert not any(k in str(data) for k in ("value", "avg_cost", "amount")), "không trả tiền"


def test_phan_trang_va_ma_chua_ghi_lo(env, client_as):
    _world(env)
    client = client_as(env.viewer)
    page1 = _lots(client, env.chai.code, page_size=3)
    page2 = _lots(client, env.chai.code, page_size=3, page=2)
    assert [len(page1["items"]), len(page2["items"])] == [3, 1] and page1["total"] == page2["total"] == 4
    assert page2["no_lot_qty"] == page1["no_lot_qty"], "dòng Chưa ghi lô và tổng là của tất cả, không theo trang"
    empty = _lots(client, env.nhan.code)
    assert empty["items"] == [] and empty["lot_count"] == 0 and D(str(empty["total_qty"])) == 0
    assert client.get("/api/stock/items/KHONG-CO/lots").status_code == 404


def test_nguoi_chi_mot_kho_khong_thay_lo_kho_khac(env, client_as):
    _world(env)
    only_tm = make_user(env, "thu_kho_tm")
    grant(env, only_tm, "stock", "own", ("read",))
    assign_keeper(env, env.tm, only_tm.id, None)
    data = _lots(client_as(only_tm), env.chai.code, page_size=100)
    assert [(i["lot_no"], i["warehouse"]["name"]) for i in data["items"]] == [("L-GAN", "Kho thương mại")]
    assert D(str(data["total_qty"])) == D("55") and D(str(data["no_lot_qty"])) == D("15")
    blocked = _lots(client_as(only_tm), env.chai.code, warehouse_id=env.nm.id)
    assert blocked["items"] == [] and D(str(blocked["total_qty"])) == 0, "gõ thẳng kho khác: không thấy gì"


def test_cho_huy_va_giu_ho_khong_tinh_vao_lo_va_tong(env, client_as):
    """Agent 4 rà 29/12: Chờ hủy, Giữ hộ (kể cả ở Đang vận chuyển) không phải tồn; lô chỉ còn ở đó coi là hết hàng."""
    _world(env)
    _not_counted(env)
    client = client_as(env.viewer)
    data = _lots(client, env.chai.code, page_size=100)
    assert {i["lot_no"] for i in data["items"]} == {"L-GAN", "L-XA", "L-KHONG-HAN"}
    assert D(str(data["total_qty"])) == D("280") == _kpi_qty(client, env.chai.code)
    nm = _lots(client, env.chai.code, site_id=env.nm.id, page_size=100)
    assert D(str(nm["total_qty"])) == _kpi_qty(client, env.chai.code, site_id=env.nm.id)


def test_sap_xep_theo_cot_trong_cuoi_va_loi_ten_cot(env, client_as):
    _world(env)
    client = client_as(env.viewer)

    def order(sort):
        return [(i["lot_no"], i["warehouse"]["name"]) for i in _lots(client, env.chai.code, sort=sort)["items"]]

    assert order("-exp_date")[:1] == [("L-XA", "Nhà máy thử")] and order("-exp_date")[-1][0] == "L-KHONG-HAN", \
        "giảm dần mà chưa ghi hạn vẫn nằm cuối"
    assert [x[0] for x in order("lot_no")] == ["L-GAN", "L-GAN", "L-KHONG-HAN", "L-XA"]
    assert [x for x in order("-qty")][0] == ("L-GAN", "Nhà máy thử")
    assert order("warehouse")[0][1] == "Kho thương mại"
    page1 = _lots(client, env.chai.code, sort="qty", page_size=2)["items"]
    page2 = _lots(client, env.chai.code, sort="qty", page_size=2, page=2)["items"]
    assert [D(str(i["qty"])) for i in page1 + page2] == [D("30"), D("40"), D("70"), D("100")], "sắp trên toàn bộ"
    assert client.get(f"/api/stock/items/{env.chai.code}/lots", params={"sort": "value"}).status_code == 400
