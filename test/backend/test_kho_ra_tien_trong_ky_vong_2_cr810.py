"""bao-CR-810 — Rà lại M1 sau 0dc6acfdd (biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 18).

Khối *Tiền trong kỳ*: đầu kỳ + nhập - xuất + điều chỉnh phải bằng tổng tiền của sổ kho người xem thấy, ở mọi cách xem.
"""
from decimal import Decimal as D

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import cancel, days_ago, issue, make_doc, post, receipt
from nhan_hang_factory import assign_keeper, grant, make_user
from test_bao_cao_kho_cum_d_cr810 import env  # noqa: F401 — kho ba cấp

KEYS = ("opening_value", "in_value", "out_value", "adjust_value", "closing_value")


def _period(env, client, **params):  # noqa: F811
    res = client.get(f"/api/stock/items/{env.chai.code}", params={"date_from": days_ago(5).isoformat(), **params})
    assert res.status_code == 200, res.text
    period = res.json()["data"]["period"]
    return tuple(D(str(period[k])) for k in KEYS)


def _ledger_value(env, warehouses=None):  # noqa: F811
    from app.modules.stock.model import StockLedger

    rows = env.db.query(StockLedger).filter(StockLedger.product_id == env.chai.id).all()
    return sum((D(str(r.amount)) for r in rows if warehouses is None or r.warehouse_id in warehouses), D(0))


def _posted(env, doc_type, reason, line, **over):  # noqa: F811
    doc = make_doc(env, doc_type, reason, [line], **over)
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    return doc


def test_chuoi_nhieu_phieu_huy_xen_ky_khop_so_kho(env, client_as):  # noqa: F811
    """Nhập, xuất kỳ trước; trong kỳ nhập giá khác, xuất, điều chỉnh giá trị; hủy lần lượt từng phiếu, mỗi bước đều khớp sổ kho."""
    tm = env.tm_subs["TM1"].id
    receipt(env, 100, cost=10, warehouse_id=tm, doc_date=days_ago(12))
    old_out, result = issue(env, 30, warehouse_id=tm, doc_date=days_ago(10))
    assert result.posted
    client = client_as(env.viewer)
    new_in = receipt(env, 50, cost=16, warehouse_id=tm)
    new_out, result = issue(env, 20, warehouse_id=tm)
    assert result.posted
    adjust = _posted(env, 4, "DC_GIA_TRI", {"qty": "0", "amount": "90"}, warehouse_id=tm)
    subs = {w.id for w in env.tm_subs.values()}
    assert _period(env, client)[:2] == (D(700), D(800))
    for doc in (None, old_out, adjust, new_out, new_in):
        if doc is not None:
            assert cancel(env, doc).posted
        for params in ({}, {"site_id": env.tm.id}):
            opening, in_v, out_v, adj, closing = _period(env, client, **params)
            assert opening + in_v - out_v + adj == closing == _ledger_value(env, subs)
    #  Phiếu xuất kỳ trước hủy trong kỳ làm cột xuất âm. Cột nhập còn 200: thiết kế 01 mục 6.2, hủy phiếu nhập lấy hàng ra theo bình
    #  quân lúc hủy (50 x 12), không theo giá lúc nhập (50 x 16).
    assert _period(env, client) == (D(700), D(200), D(-300), D(0), D(1200))


def test_chuyen_giua_hai_ngan_cung_kho_va_huy_khong_vao_nhap_xuat(env, client_as):  # noqa: F811
    receipt(env, 40, cost=10, warehouse_id=env.tm_subs["TM1"].id)
    move = _posted(env, 3, "CHUYEN_KHO", {"qty": "15"}, warehouse_id=env.tm_subs["TM1"].id,
                   to_warehouse_id=env.tm_subs["TM2"].id)
    client = client_as(env.viewer)
    expected = (D(0), D(400), D(0), D(0), D(400))
    assert _period(env, client, site_id=env.tm.id) == _period(env, client) == expected
    assert cancel(env, move).posted
    assert _period(env, client, site_id=env.tm.id) == _period(env, client) == expected


def _one_site_keeper(env):  # noqa: F811
    user = make_user(env, "thu_kho_tm")
    grant(env, user, "stock", "own", ("read",))
    grant(env, user, "stock_value", "all", ("read",))
    assign_keeper(env, env.tm, user.id, None)
    return user


def test_thu_kho_mot_kho_xem_kho_tong_van_khop_ton_minh_thay(env, client_as):  # noqa: F811
    """Thủ kho chỉ được giao Kho thương mại, không chọn kho: hàng chuyển đi đã rời phần người này thấy, phải nằm ở cột xuất."""
    receipt(env, 200, cost=10, warehouse_id=env.tm_subs["TM1"].id)
    _posted(env, 3, "CHUYEN_KHO", {"qty": "80"}, warehouse_id=env.tm_subs["TM1"].id, to_warehouse_id=env.transit_sub.id,
            dest_warehouse_id=env.nm_subs["NM1"].id)
    client = client_as(_one_site_keeper(env))
    at_site = _period(env, client, site_id=env.tm.id)
    assert at_site == (D(0), D(2000), D(800), D(0), D(1200))
    assert _period(env, client) == at_site


def test_thu_kho_mot_kho_dong_chuyen_khong_ghi_noi_bo_va_huy_chuyen_tru_cot_xuat(env, client_as):  # noqa: F811
    """Cùng phiếu chuyển: thủ kho thấy một đầu thì là xuất, hủy thì cột xuất về 0; người thấy cả hai đầu vẫn là nội bộ. Biểu đồ
    *Hàng vào ra* cho cùng số lượng. Chuyển giữa hai ngăn của kho mình vẫn là nội bộ với cả hai."""
    tm1, tm2 = env.tm_subs["TM1"].id, env.tm_subs["TM2"].id
    receipt(env, 200, cost=10, warehouse_id=tm1)
    inside = _posted(env, 3, "CHUYEN_KHO", {"qty": "30"}, warehouse_id=tm1, to_warehouse_id=tm2)
    away = _posted(env, 3, "CHUYEN_KHO", {"qty": "80"}, warehouse_id=tm1, to_warehouse_id=env.transit_sub.id,
                   dest_warehouse_id=env.nm_subs["NM1"].id)
    keeper = _one_site_keeper(env)

    def read(user):
        client = client_as(user)
        moves = client.get(f"/api/stock/items/{env.chai.code}").json()["data"]["moves"]
        flow = client.get(f"/api/stock/items/{env.chai.code}/flow").json()["data"]
        flags = {doc.id: {m["internal"] for m in moves if m["doc_id"] == doc.id} for doc in (inside, away)}
        return _period(env, client), flags, (D(str(flow["total_in"])), D(str(flow["total_out"])))

    assert read(keeper) == ((D(0), D(2000), D(800), D(0), D(1200)), {inside.id: {True}, away.id: {False}}, (D(200), D(80)))
    assert read(env.viewer) == ((D(0), D(2000), D(0), D(0), D(2000)), {inside.id: {True}, away.id: {True}}, (D(200), D(0)))
    assert cancel(env, away).posted
    for user in (keeper, env.viewer):
        period, _, flow = read(user)
        assert period == (D(0), D(2000), D(0), D(0), D(2000)) and flow == (D(200), D(0))
