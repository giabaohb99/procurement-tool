"""Màn Lô hàng đợt 1, phần Agent 3: `GET items/{mã}/moves` và `GET items/{mã}/purchase-orders` có trang, lọc, xếp ở máy chủ;
`with_moves=0`, `with_orders=0` ở đường chi tiết (plan 261229-man-lo-hang-dot-1 bản 0.3 mục 5).

Bảng phiếu phải khớp từng dòng, từng số *Tồn sau* với bảng `moves` cũ của đường chi tiết; chỉ khác thứ tự trong trang (mới
nhất trước). Dữ liệu giả.
"""
from decimal import Decimal

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import cancel, days_ago, issue, receipt
from nhan_hang_factory import grant, make_po, make_user
from test_bao_cao_kho_cum_d_cr810 import env  # noqa: F401 — fixture hai kho vật lý NM, TM

D = Decimal
MOVE_KEYS = ("id", "date", "doc_id", "doc_code", "reason", "is_reversal", "reverses_doc_id", "sub_label", "in_qty", "out_qty",
             "balance_qty", "unit_cost", "in_value", "out_value", "balance_value", "internal", "source_label", "source_url",
             "doc_line_id", "counted", "serial_ranges")


def _world(env):
    """Nhập, xuất trước kỳ và trong kỳ ở hai kho, một phiếu hủy: 9 dòng sổ trong kỳ 20 ngày."""
    tm, nm = env.tm_subs["TM1"].id, env.nm_subs["NM1"].id
    receipt(env, 100, cost=10, warehouse_id=tm, doc_date=days_ago(40))
    issue(env, 30, warehouse_id=tm, doc_date=days_ago(35))
    for n, (qty, wh) in enumerate([(20, tm), (15, nm), (5, tm), (40, nm)]):
        receipt(env, qty, cost=12 + n, warehouse_id=wh, doc_date=days_ago(15 - n * 3))
    out, result = issue(env, 25, warehouse_id=tm, doc_date=days_ago(4))
    assert result.posted
    issue(env, 10, warehouse_id=nm, doc_date=days_ago(2))
    assert cancel(env, out).posted
    receipt(env, 7, cost=11, warehouse_id=tm)


def _moves(client, code, **params):
    res = client.get(f"/api/stock/items/{code}/moves", params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _old(client, code, **params):
    res = client.get(f"/api/stock/items/{code}", params={"page_size": 500, **params})
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _norm(row):
    return {k: (str(D(str(v)).normalize()) if isinstance(v, (int, float, str)) and k.endswith(("_qty", "_value", "_cost"))
                and v is not None else v) for k, v in row.items()}


PERIOD = {"date_from": days_ago(20).isoformat()}


def test_trang_moi_nhat_truoc_khop_tung_dong_bang_cu(env, client_as):
    _world(env)
    client = client_as(env.viewer)
    for scope in ({}, {"site_id": env.tm.id}):
        old = _old(client, env.chai.code, **PERIOD, **scope)
        old_rows = [_norm(m) for m in old["moves"]]
        assert len(old_rows) >= (8 if not scope else 5)
        page1 = _moves(client, env.chai.code, page_size=3, **PERIOD, **scope)
        assert set(page1) == {"items", "total", "page", "page_size", "opening_qty", "opening_value"}
        assert tuple(page1["items"][0]) == MOVE_KEYS
        pages, page = [], 1
        while True:
            data = _moves(client, env.chai.code, page_size=3, page=page, **PERIOD, **scope)
            if not data["items"]:
                break
            #  Tồn đầu của trang = tồn trước dòng cũ nhất của trang, như trang cùng số ở đường cũ.
            old_page = _old(client, env.chai.code, page_size=3, page=page, **PERIOD, **scope)
            assert D(str(data["opening_qty"])) == D(str(old_page["moves_opening_qty"])), (scope, page)
            assert D(str(data["opening_value"])) == D(str(old_page["moves_opening_value"])), (scope, page)
            pages += data["items"]
            page += 1
        assert data["total"] == len(old_rows) and data["opening_qty"] is not None, "trang quá cuối: tồn đầu kỳ"
        assert [_norm(m) for m in pages] == old_rows[::-1], scope
        ascending = _moves(client, env.chai.code, sort="date", page_size=100, **PERIOD, **scope)
        assert [_norm(m) for m in ascending["items"]] == old_rows
        assert D(str(ascending["opening_qty"])) == D(str(old["moves_opening_qty"]))


def test_xep_cot_khac_ton_sau_van_theo_thoi_gian(env, client_as):
    _world(env)
    client = client_as(env.viewer)
    by_id = {m["id"]: _norm(m) for m in _old(client, env.chai.code, **PERIOD)["moves"]}
    for sort in ("in_qty", "-in_qty", "out_qty", "-out_qty", "doc_code", "-doc_code"):
        data = _moves(client, env.chai.code, sort=sort, page_size=100, **PERIOD)
        assert data["opening_qty"] is None and data["opening_value"] is None, sort
        assert [_norm(m) for m in data["items"]] == [by_id[m["id"]] for m in data["items"]], sort
        key = sort.lstrip("-")
        values = [m[key] if key == "doc_code" else D(str(m[key])) for m in data["items"]]
        assert values == sorted(values, reverse=sort.startswith("-")), sort
    first, second = (_moves(client, env.chai.code, sort="-in_qty", page_size=4, page=p, **PERIOD)["items"] for p in (1, 2))
    assert D(str(first[-1]["in_qty"])) >= D(str(second[0]["in_qty"])), "xếp trên toàn bộ, không trong trang"
    assert client.get(f"/api/stock/items/{env.chai.code}/moves", params={"sort": "amount"}).status_code == 400
    assert client.get(f"/api/stock/items/{env.chai.code}/moves",
                      params={"date_from": "2026-12-10", "date_to": "2026-12-01"}).status_code == 400
    assert client.get("/api/stock/items/KHONG-CO/moves").status_code == 404


def test_ky_rong_tra_ton_dau_ky_va_loc_seri_khong_co_ton_dau(env, client_as):
    _world(env)
    client = client_as(env.viewer)
    empty = _moves(client, env.chai.code, date_from=days_ago(33).isoformat(), date_to=days_ago(20).isoformat())
    assert empty["items"] == [] and empty["total"] == 0
    assert (D(str(empty["opening_qty"])), D(str(empty["opening_value"]))) == (D(70), D(700))
    serial = _moves(client, env.chai.code, serial="KHONG-CO-SERI")
    assert serial["items"] == [] and serial["opening_qty"] is None and serial["opening_value"] is None


def test_nguoi_khong_xem_tien_khong_co_cot_tien(env, client_as):
    _world(env)
    only_qty = make_user(env, "chi_xem_so")
    grant(env, only_qty, "stock", "all", ("read",))
    data = _moves(client_as(only_qty), env.chai.code, **PERIOD)
    assert data["opening_value"] is None and data["opening_qty"] is not None
    assert all(m[k] is None for m in data["items"] for k in ("unit_cost", "in_value", "out_value", "balance_value"))


def test_with_moves_with_orders_khong_tinh_hai_khoi(env, client_as):
    _world(env)
    grant(env, env.viewer, "payment_request", "all", ("read",))
    make_po(env)
    client = client_as(env.viewer)
    full = _old(client, env.chai.code, **PERIOD)
    assert full["moves"] and full["purchase_orders"]
    light = _old(client, env.chai.code, with_moves=0, with_orders=0, **PERIOD)
    assert light["moves"] is None and light["moves_total"] is None and light["purchase_orders"] is None
    assert light["period"] == full["period"] and light["kpi"] == full["kpi"], "period, ô số giữ nguyên"
    assert _old(client, env.chai.code, with_moves=1, **PERIOD)["moves"] == full["moves"]


def _orders(client, code, **params):
    res = client.get(f"/api/stock/items/{code}/purchase-orders", params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _po(env, order_date, remaining):
    po, item, _ = make_po(env)
    po.order_date, item.qty_remaining = order_date, remaining
    env.db.commit()
    return po


def test_bang_dmh_co_trang_loc_ngay_dat_va_xep(env, client_as):
    receipt(env, 5, cost=10, warehouse_id=env.tm_subs["TM1"].id)
    client = client_as(env.viewer)
    old_po = _po(env, "2026-10-05", 0)
    mid = _po(env, "2026-11-20", 60)
    new = _po(env, "2026-12-10", 30)
    hidden = _orders(client, env.chai.code)
    assert hidden == {"items": [], "total": 0, "page": 1, "page_size": 10, "visible": False}, "thiếu quyền yêu cầu thanh toán"
    grant(env, env.viewer, "payment_request", "all", ("read",))
    data = _orders(client, env.chai.code)
    assert data["visible"] is True and data["total"] == 3
    assert [r["po_code"] for r in data["items"]] == [new.code, mid.code, old_po.code]
    old_rows = {r["po_item_id"]: r for r in _old(client, env.chai.code)["purchase_orders"]}
    assert all(r == old_rows[r["po_item_id"]] for r in data["items"]), "cùng các ô với bảng ĐMH cũ"
    ranged = _orders(client, env.chai.code, date_from="2026-11-01", date_to="2026-11-30")
    assert [r["po_code"] for r in ranged["items"]] == [mid.code] and ranged["total"] == 1
    assert [r["po_code"] for r in _orders(client, env.chai.code, sort="remaining_qty")["items"]] == \
        [old_po.code, new.code, mid.code]
    assert [r["po_code"] for r in _orders(client, env.chai.code, sort="po_code")["items"]] == \
        sorted([old_po.code, mid.code, new.code])
    page2 = _orders(client, env.chai.code, sort="-order_date", page_size=2, page=2)
    assert [r["po_code"] for r in page2["items"]] == [old_po.code] and page2["total"] == 3
    empty = _orders(client, env.chai.code, date_from="2025-01-01", date_to="2025-01-31")
    assert empty["items"] == [] and empty["visible"] is True, "lọc ra rỗng vẫn giữ thẻ"
    assert client.get(f"/api/stock/items/{env.chai.code}/purchase-orders", params={"sort": "amount"}).status_code == 400


def _counted_world(env):
    """Có hàng chuyển sang Chờ hủy và hàng giữ hộ: hai ngăn không tính vào tồn (L-4, A1 chốt 29/12)."""
    from kho_factory import make_doc, post

    tm1 = env.tm_subs["TM1"].id
    scrap = next(w.id for w in env.tm_subs.values() if int(w.sub_kind or 0) == 5)
    receipt(env, 50, cost=10, warehouse_id=tm1, doc_date=days_ago(3))
    receipt(env, 20, cost=10, warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(3))
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "8"}], warehouse_id=tm1, to_warehouse_id=scrap, doc_date=days_ago(2),
                   note="hàng hỏng")
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    from app.core.stock_codes import SubWarehouseKind

    from app.modules.catalog.model import Warehouse

    base = env.tm_subs["TM1"]
    cols = {c.key: getattr(base, c.key) for c in Warehouse.__table__.columns
            if c.key not in ("id", "code", "name", "sub_kind", "created_at", "updated_at")}
    sub = Warehouse(**cols, code="TMG", name="Giữ hộ thử", sub_kind=int(SubWarehouseKind.HELD))
    env.db.add(sub)
    env.db.commit()
    held_sub = sub.id
    receipt(env, 6, cost=10, warehouse_id=held_sub, line={"owner_type": 2, "owner_id": env.supplier.id})
    return doc


def test_ton_sau_dong_moi_nhat_bang_o_ton_khong_gom_cho_huy_giu_ho(env, client_as):
    _counted_world(env)
    client = client_as(env.viewer)
    for params in ({}, {"site_id": env.tm.id}, {"site_id": env.nm.id}, {"company_id": env.company.id},
                   {"brand_id": env.ida.id}):
        kpi = D(str(_old(client, env.chai.code, with_moves=0, with_orders=0, **params)["kpi"]["qty"]))
        newest = _moves(client, env.chai.code, page_size=1, **params)["items"][0]
        assert D(str(newest["balance_qty"])) == kpi, params
        old = _old(client, env.chai.code, **params)["moves"]
        assert D(str(old[-1]["balance_qty"])) == kpi, ("đường chi tiết cũ cùng luật", params)
        flow = client.get(f"/api/stock/items/{env.chai.code}/flow", params=params).json()["data"]
        assert D(str(flow["closing_qty"])) == kpi, ("biểu đồ cùng luật", params)
    rows = _moves(client, env.chai.code, site_id=env.tm.id, sort="date", page_size=50)["items"]
    by_doc = {}
    for r in rows:
        by_doc.setdefault(r["doc_id"], []).append(r)
    moved = next(v for v in by_doc.values() if len(v) == 2)      # phiếu chuyển sang Chờ hủy: hai chân
    out_leg = next(r for r in moved if D(str(r["out_qty"])) > 0)
    in_leg = next(r for r in moved if D(str(r["in_qty"])) > 0)
    assert out_leg["counted"] is True and in_leg["counted"] is False and out_leg["internal"] is False, \
        "Dùng được sang Chờ hủy là một lần xuất khỏi tồn"
    assert D(str(in_leg["balance_qty"])) == D(str(out_leg["balance_qty"])), "dòng chỉ chạm Chờ hủy: Tồn sau không đổi"
    assert rows[-1]["counted"] is False and D(str(rows[-1]["balance_qty"])) == D(42), "nhập giữ hộ: liệt kê, Tồn sau không đổi"


def _money_matches(client, code, **params):
    """Khối Tiền trong kỳ (đến hôm nay) khớp ô giá trị tồn và giá trị Tồn sau của dòng mới nhất (L-4, A1 chốt 29/12)."""
    detail = _old(client, code, with_orders=0, date_from=days_ago(10).isoformat(), **params)
    period, kpi = detail["period"], detail["kpi"]
    newest = _moves(client, code, page_size=1, **params)["items"][0]
    closing = D(str(period["closing_value"]))
    assert closing == D(str(kpi["value"])) == D(str(newest["balance_value"])), params
    assert closing == D(str(period["opening_value"])) + D(str(period["in_value"])) - D(str(period["out_value"])) + \
        D(str(period["adjust_value"]))
    return period


def test_tien_trong_ky_khop_gia_tri_ton_khi_co_cho_huy_giu_ho(env, client_as):
    move = _counted_world(env)
    client = client_as(env.viewer)
    for params in ({}, {"site_id": env.tm.id}, {"site_id": env.nm.id}):
        _money_matches(client, env.chai.code, **params)
    tm = _money_matches(client, env.chai.code, site_id=env.tm.id)
    assert (D(str(tm["in_value"])), D(str(tm["out_value"])), D(str(tm["scrap_value"]))) == (D(500), D(80), D(80)), \
        "chuyển 8 sang Chờ hủy là Xuất ra; nhập giữ hộ không vào Nhập vào; Hàng Hủy đọc riêng"
    total = _money_matches(client, env.chai.code)
    assert D(str(total["out_value"])) == D(80), "Kho tổng: đưa sang Chờ hủy cũng làm đổi giá trị"
    assert cancel(env, move).posted
    for params in ({}, {"site_id": env.tm.id}):
        after = _money_matches(client, env.chai.code, **params)
        assert D(str(after["out_value"])) == 0 and D(str(after["scrap_value"])) == 0, ("hủy phiếu chuyển: trừ ngược", params)
