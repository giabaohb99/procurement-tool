"""Màn Lô hàng đợt 1, rà Agent 4 lượt 2 (plan doc/erp/kho/plans/261229-man-lo-hang-dot-1 mục 5.2, 9 chốt 2, 4, 10).

Kiểm: Chờ hủy và Giữ hộ (kể cả giữ hộ ở Đang vận chuyển) không vào Tồn của danh sách, bốn ô tổng, `qty_total` của chi tiết, nhưng
thẻ *Đang ở đâu* vẫn liệt kê kèm `counted: false`; lô chỉ còn ở hai ngăn đó là lô hết hàng; `GET /lots/{id}` cũ đi qua phạm vi;
sắp xếp sai trả 400, trống luôn cuối, lọc khoảng hạn / ngày sản xuất tính cả hai đầu; phiếu kho của lô sắp theo cột và lọc ngày
mà *Tồn sau* vẫn theo thứ tự thời gian. Dữ liệu giả.
"""
from datetime import timedelta
from decimal import Decimal

import pytest
from fastapi import HTTPException
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import assign_keeper, grant, make_user
from test_bao_cao_kho_cum_d_cr810 import env  # noqa: F401 — fixture hai kho vật lý NM, TM, Đang vận chuyển

D = Decimal


def _lot(env, no, exp_days=None, mfg_days=None):
    from app.core.vn_time import vn_today
    from app.modules.stock.model import StockLot

    today = vn_today()
    lot = StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no=no, supplier_id=env.supplier.id,
                   exp_date=today + timedelta(days=exp_days) if exp_days is not None else None,
                   mfg_date=today - timedelta(days=mfg_days) if mfg_days is not None else None)
    env.db.add(lot)
    env.db.commit()
    return lot


def _bal(env, warehouse, qty, lot, owner_type=1):
    from app.modules.stock.model import StockBalance

    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=warehouse.id, product_id=env.chai.id,
                            product_code=env.chai.code, brand_id=env.ida.id, condition=1, owner_type=owner_type,
                            owner_id=0 if owner_type == 1 else env.supplier.id, lot_id=lot.id, qty=D(qty),
                            value=D(qty) * 10, avg_cost=D(10)))
    env.db.commit()


def _scrap(env):
    return next(w for w in env.nm_subs.values() if int(w.sub_kind or 0) == 5)


def _list(env, user=None, **kw):
    from app.modules.stock import lot_list_service

    env.db.expire_all()
    return lot_list_service.lot_list(env.db, user or env.viewer, **kw)


def test_cho_huy_giu_ho_khong_vao_ton_nhung_van_hien_o_dang_o_dau(env):
    from app.modules.stock import lot_list_service

    nm = env.nm_subs["NM1"]
    mixed = _lot(env, "L-TRON", 40)
    _bal(env, nm, 5, mixed)
    _bal(env, _scrap(env), 9, mixed)                         # cùng lô, phần nằm ở Chờ hủy
    only_scrap = _lot(env, "L-CHO-HUY", 10)
    _bal(env, _scrap(env), 3, only_scrap)
    held = _lot(env, "L-GIU-HO", 20)
    _bal(env, nm, 7, held, owner_type=2)
    held_transit = _lot(env, "L-GIU-HO-DI-DUONG", 25)
    _bal(env, env.transit_sub, 4, held_transit, owner_type=2)

    out = _list(env)
    assert [(i["lot_no"], i["qty"]) for i in out["items"]] == [("L-TRON", 5)], "chỉ lô còn hàng được tính"
    assert [s["qty"] for s in out["items"][0]["sites"]] == [5], "nơi đang ở chỉ từ ngăn được tính"
    assert out["summary"]["in_stock"] == 1 and out["summary"]["expiring"] == 0
    empty = {i["lot_no"]: i["qty"] for i in _list(env, include_empty=True)["items"]}
    assert empty == {"L-TRON": 5, "L-CHO-HUY": 0, "L-GIU-HO": 0, "L-GIU-HO-DI-DUONG": 0}, "lô chỉ còn ở hai ngăn đó là hết hàng"
    assert _list(env, state="in_stock")["total"] == 1

    env.db.expire_all()
    detail = lot_list_service.lot_detail(env.db, env.viewer, mixed)
    assert detail["qty_total"] == 5
    assert sorted((b["qty"], b["counted"]) for b in detail["balances"]) == [(5, True), (9, False)]
    detail = lot_list_service.lot_detail(env.db, env.viewer, held_transit)
    assert detail["qty_total"] == 0 and [b["counted"] for b in detail["balances"]] == [False]


def test_tong_ton_lo_khop_the_cac_lo_cua_ma(env, client_as):
    nm, tm = env.nm_subs["NM1"], env.tm_subs["TM1"]
    a, b = _lot(env, "K-A", 5), _lot(env, "K-B", 9)
    _bal(env, nm, 10, a)
    _bal(env, tm, 4, a)
    _bal(env, _scrap(env), 6, b)
    _bal(env, nm, 2, b, owner_type=2)
    res = client_as(env.viewer).get(f"/api/stock/items/{env.chai.code}/lots", params={"page_size": 100})
    assert res.status_code == 200, res.text
    item_lots = res.json()["data"]["items"]                  # mỗi lô mỗi kho một dòng
    mine = {i["lot_no"]: i["qty"] for i in _list(env)["items"]}
    assert sum(i["qty"] for i in item_lots) == sum(mine.values()) == 14 and set(mine) == {"K-A"}


def test_get_lot_cu_di_qua_pham_vi(env, client_as):
    lot = _lot(env, "P-NM")
    _bal(env, env.nm_subs["NM1"], 3, lot)
    only_tm = make_user(env, "thu_kho_tm_lo")
    grant(env, only_tm, "stock", "own", ("read",))
    assign_keeper(env, env.tm, only_tm.id, None)
    assert client_as(only_tm).get(f"/api/stock/lots/{lot.id}").status_code == 404, "lô ngoài phạm vi: 404"
    res = client_as(env.viewer).get(f"/api/stock/lots/{lot.id}")
    assert res.status_code == 200 and res.json()["data"]["lot_no"] == "P-NM"


def test_sap_xep_loc_ngay_va_trong_nam_cuoi(env, client_as):
    nm = env.nm_subs["NM1"]
    for no, exp, mfg in (("S-1", 30, 100), ("S-2", 10, None), ("S-3", None, 50), ("S-4", 60, 200)):
        _bal(env, nm, 1, _lot(env, no, exp, mfg))
    assert [i["lot_no"] for i in _list(env, sort="mfg_date")["items"]] == ["S-4", "S-1", "S-3", "S-2"]
    assert [i["lot_no"] for i in _list(env, sort="-mfg_date")["items"]] == ["S-3", "S-1", "S-4", "S-2"], "trống luôn cuối"
    assert [i["lot_no"] for i in _list(env, sort="-exp_date")["items"]] == ["S-4", "S-1", "S-2", "S-3"]
    from app.core.vn_time import vn_today

    t = vn_today()
    picked = _list(env, exp_from=t + timedelta(days=10), exp_to=t + timedelta(days=30))
    assert sorted(i["lot_no"] for i in picked["items"]) == ["S-1", "S-2"], "khoảng hạn tính cả hai đầu"
    picked = _list(env, mfg_from=t - timedelta(days=100), mfg_to=t - timedelta(days=50))
    assert sorted(i["lot_no"] for i in picked["items"]) == ["S-1", "S-3"]
    client = client_as(env.viewer)
    for bad in ("gia", "--qty", "balance_after"):
        assert client.get("/api/stock/lot-list", params={"sort": bad}).status_code == 400, bad
    assert client.get("/api/stock/lot-list", params={"sort": ""}).status_code == 200, "rỗng là mặc định"
    assert client.get("/api/stock/lot-list", params={"exp_from": "31/12/2026"}).status_code == 400
    res = client.get("/api/stock/lot-list", params={"sort": "-mfg_date", "mfg_to": str(t)})
    assert res.status_code == 200 and res.json()["data"]["total"] == 3


def test_phieu_kho_cua_lo_sap_theo_cot_ton_sau_van_theo_thoi_gian(db):
    from app.modules.stock import lot_list_service
    from app.modules.stock.model import StockLot
    from kho_factory import make_doc, post, today
    from nhan_hang_factory import build_stock_env
    from test_kho_ba_cap_cr810 import _system

    e = build_stock_env(db)
    _system(db)
    e.user = make_user(e, "xem_phieu_lo")
    grant(e, e.user, "stock", "all", ("read",))
    lot = StockLot(product_id=e.chai.id, product_code=e.chai.code, lot_no="M-2", created_by=1)
    db.add(lot)
    db.commit()
    t = today()
    plan = ((1, "NHAP_KHAC", 10, t - timedelta(days=3)), (1, "NHAP_KHAC", 5, t - timedelta(days=2)),
            (2, "XUAT_KHAC", 3, t - timedelta(days=1)))
    for kind, reason, qty, day in plan:
        line = {"qty": str(qty), "lot_id": lot.id} | ({"unit_cost": "1000"} if kind == 1 else {})
        assert post(e, make_doc(e, kind, reason, [line], doc_date=day)).posted
    db.expire_all()
    by_in = lot_list_service.lot_moves(db, e.user, lot, sort="-qty_in")
    assert [(i["qty_in"], i["balance_after"]) for i in by_in["items"]] == [(10, 10), (5, 15), (0, 12)]
    by_out = lot_list_service.lot_moves(db, e.user, lot, sort="-qty_out")
    assert by_out["items"][0]["qty_out"] == 3 and by_out["items"][0]["balance_after"] == 12
    asc = lot_list_service.lot_moves(db, e.user, lot, sort="doc_date")
    assert [i["balance_after"] for i in asc["items"]] == [10, 15, 12]
    window = lot_list_service.lot_moves(db, e.user, lot, date_from=t - timedelta(days=2), date_to=t - timedelta(days=1))
    assert window["total"] == 2 and [i["balance_after"] for i in window["items"]] == [12, 15], "lọc ngày giữ Tồn sau"
    with pytest.raises(HTTPException) as exc:
        lot_list_service.lot_moves(db, e.user, lot, sort="gia")
    assert exc.value.status_code == 400


def test_ton_sau_cua_lo_khong_gom_cho_huy_giu_ho(env):
    """A1 giao L-4: Tồn sau của phiếu lô chỉ cộng dòng được tính; dòng chạm Chờ hủy, Giữ hộ vẫn hiện, `counted=false`, Tồn sau
    không đổi; dòng mới nhất bằng `qty_total` của chi tiết."""
    from kho_factory import make_doc, post

    from app.modules.stock import lot_list_service
    from app.modules.stock.warehouse_admin import _new_sub

    lot = _lot(env, "L4-HUY", 90)
    nm = env.nm_subs["NM1"]
    held = _new_sub(env.db, env.nm, code="NMG", name="Giữ hộ", kind=4, sort_order=9, actor_id=0)
    env.db.commit()
    steps = (
        make_doc(env, 1, "NHAP_KHAC", [{"qty": "10", "unit_cost": "1000", "lot_id": lot.id}], warehouse_id=nm.id,
                 company_id=env.company.id),
        make_doc(env, 3, "CHUYEN_HUY", [{"qty": "3", "lot_id": lot.id}], warehouse_id=nm.id,
                 to_warehouse_id=_scrap(env).id, company_id=env.company.id, note="hàng hỏng chờ hủy"),
        make_doc(env, 1, "NHAP_KHAC", [{"qty": "2", "unit_cost": "1000", "lot_id": lot.id, "owner_type": 2,
                                        "owner_id": env.supplier.id}], warehouse_id=held.id, company_id=env.company.id),
    )
    for doc in steps:
        result = post(env, doc)
        assert result.posted, [e.message for e in result.errors]
    env.db.expire_all()
    detail = lot_list_service.lot_detail(env.db, env.viewer, lot)
    moves = lot_list_service.lot_moves(env.db, env.viewer, lot, sort="doc_date")["items"]
    seen = [(i["qty_in"] - i["qty_out"], i["counted"], i["balance_after"]) for i in moves]
    assert seen == [(10, True, 10), (-3, True, 7), (3, False, 7), (2, False, 7)], seen
    newest = lot_list_service.lot_moves(env.db, env.viewer, lot)["items"][0]
    assert newest["balance_after"] == detail["qty_total"] == 7
