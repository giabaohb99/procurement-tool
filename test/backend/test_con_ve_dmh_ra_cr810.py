"""bao-CR-810 — Rà độc lập 9ed3fd067 (biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 22): ở màn Chi tiết một mã, cộng cột
*Còn về* ra đúng thẻ *ĐMH đang về* ở mọi phạm vi; bảng đơn không đưa ra đơn ngoài phạm vi.

Y5, Y6 đã sửa 22/12: số còn về chia theo kho của lần giao, so mã không kể hoa thường và dấu cách.
"""
import random
from decimal import Decimal as D

import pytest
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import assign_keeper, grant, make_po, make_user
from test_kho_ba_cap_cr810 import _site, _subs, env  # noqa: F401

NEEDED = ("stock", "stock_value", "purchase_order", "payment_request")


def _two_sites(env, client_as):  # noqa: F811
    return tuple(_site(env, client_as, code=c, name=f"Kho {c}", legacy_subs=False) for c in ("KVA", "KVB"))


def _viewer(env, name, *, po_scope="all", skip=None):  # noqa: F811
    user = make_user(env, name)
    for entity in NEEDED:
        if entity != skip:
            grant(env, user, entity, po_scope if entity in ("purchase_order", "payment_request") else "all", ("read",))
    return user


def _order(env, remaining, **over):  # noqa: F811
    progress = over.pop("progress", "ordered")
    po, item, deliveries = make_po(env, **{"deliveries": (), **over})
    item.qty_remaining, item.progress_status = remaining, progress
    env.db.commit()
    return po, deliveries


def _detail(client, code, **params):
    res = client.get(f"/api/stock/items/{code}", params={k: v for k, v in params.items() if v is not None})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    orders = data["purchase_orders"]
    return data["kpi"]["incoming_qty"], None if orders is None else sum(D(str(r["remaining_qty"])) for r in orders), orders


@pytest.mark.parametrize("seed", range(3))
def test_cong_cot_con_ve_bang_the_o_moi_pham_vi(env, client_as, seed):  # noqa: F811
    """45 đơn ngẫu nhiên: đủ trạng thái đơn, tiến độ dòng, nhận dư, chia nhiều lần giao, hai công ty, kho vật lý, ngăn, kho trống, mã kho lạ."""
    pick = random.Random(seed).choice
    a, b = _two_sites(env, client_as)
    codes = [a["code"], b["code"], *_subs(env, a["id"]), *_subs(env, b["id"]), "", "MA-CU"]
    mine = _viewer(env, "don_cua_minh", po_scope="own")
    for _ in range(45):
        plans = [(), (), ((10, 0, pick(codes)),), ((60, 0, None), (40, 0, pick(codes))), ((30, 30, pick(codes)), (50, 20, pick(codes)))]
        _order(env, pick([0, -5, 10, 33.5, 100]), warehouse=pick(codes), deliveries=pick(plans), created_by=pick([999, mine.id]),
               status=pick(["approved", "approved", "submitted", "completed", "cancelled", "rejected", "draft"]),
               company_id=pick([env.company.id, env.company_b.id]),
               progress=pick(["ordered", "received", "paused", "cancelled", "completed", "not_ordered"]))
    nonzero = 0
    for user in (_viewer(env, "tat_ca"), mine):
        client = client_as(user)
        for site_id in (None, a["id"], b["id"]):
            for company_id in (None, env.company.id, env.company_b.id):
                card, column, _ = _detail(client, env.chai.code, site_id=site_id, company_id=company_id)
                assert D(str(card)) == column, (user.email, site_id, company_id)
                nonzero += column > 0
    assert nonzero >= 3      # bài không rỗng: có phạm vi ra số thật


def test_dong_chia_giao_hai_kho_thi_moi_kho_thay_phan_cua_minh(env, client_as):  # noqa: F811
    """Dòng 100 về kho A, trong đó một lần giao 40 ghi kho B (cùng luật với màn Nhận hàng: kho của lần giao trước, rồi kho của dòng)."""
    a, b = _two_sites(env, client_as)
    po, _ = _order(env, 100, warehouse=a["code"], deliveries=((60, 0, None), (40, 0, b["code"])))
    client = client_as(_viewer(env, "tat_ca"))
    got = {}
    for name, site_id in (("tong", None), ("A", a["id"]), ("B", b["id"])):
        card, column, orders = _detail(client, env.chai.code, site_id=site_id)
        got[name] = (D(str(card)), column, [r["po_code"] for r in orders])
    assert got == {"tong": (100, 100, [po.code]), "A": (60, 60, [po.code]), "B": (40, 40, [po.code])}


def test_thu_kho_chi_thay_don_trong_pham_vi_dmh(env, client_as):  # noqa: F811
    from app.modules.catalog.model import Warehouse

    a, b = _two_sites(env, client_as)
    near, _ = _order(env, 100, warehouse=a["code"])
    _order(env, 70, warehouse=b["code"], price=777)
    keeper = make_user(env, "thu_kho_a")
    for entity in NEEDED:
        grant(env, keeper, entity, "own", ("read",))
    assign_keeper(env, env.db.get(Warehouse, a["id"]), keeper.id)
    client = client_as(keeper)
    for site_id in (None, a["id"], b["id"]):
        card, _, orders = _detail(client, env.chai.code, site_id=site_id)
        assert orders == [] and D(str(card)) == 0, site_id
    #  Được xem mọi ĐMH: xem tại kho A thì chỉ đơn giao về A.
    grant(env, keeper, "purchase_order", "all", ("read",))
    card, column, orders = _detail(client, env.chai.code, site_id=a["id"])
    assert (D(str(card)), column, [r["po_code"] for r in orders]) == (100, 100, [near.code])


@pytest.mark.parametrize("missing", ["stock_value", "purchase_order", "payment_request"])
def test_thieu_mot_quyen_thi_khong_co_bang_don(env, client_as, missing):  # noqa: F811
    a, _ = _two_sites(env, client_as)
    _order(env, 100, warehouse=a["code"])
    card, _, orders = _detail(client_as(_viewer(env, "thieu", skip=missing)), env.chai.code, site_id=a["id"])
    assert orders is None
    assert (card is None) is (missing == "purchase_order")


@pytest.mark.parametrize(("remaining", "deliveries", "expected"), [
    (100, [], {"a": 100}),
    (100, [("", 60, 0), ("B", 40, 0)], {"a": 60, "b": 40}),
    (100, [("B", 40, 0)], {"a": 60, "b": 40}),                  # 60 chưa lập lần giao: về kho của dòng
    (70, [("B", 40, 30), ("", 60, 0)], {"a": 60, "b": 10}),      # kho B nhận thiếu 10
    (40, [("", 100, 60), ("B", 40, 0)], {"b": 40}),              # nhận thiếu rồi lập lần mới sang kho B: cả 40 là của B
    (30, [("", 60, 70), ("B", 40, 0)], {"b": 30}),               # kho A nhận dư 10: không vượt số còn lại của dòng
    (5, [("B", 0, 10)], {"a": 5}),                               # lần nhận ngoài kế hoạch, không có số giao
])
def test_chia_so_con_ve_theo_kho(remaining, deliveries, expected):
    from app.modules.stock.incoming_split import split_remaining

    parts = split_remaining(D(remaining), "A", [(code, D(ship), D(received)) for code, ship, received in deliveries])
    assert parts == expected and sum(parts.values()) == remaining


def test_dong_giao_het_sang_kho_khac_va_can_dat_them_theo_kho(env, client_as):  # noqa: F811
    """Ca thật trên dev: dòng ghi kho A, lần giao duy nhất ghi kho B. Kho A không còn đơn này; *Cần đặt thêm* chỉ trừ ở kho B."""
    from app.modules.stock.model import StockLevel

    a, b = _two_sites(env, client_as)
    po, _ = _order(env, 100, warehouse=a["code"], deliveries=((100, 0, b["code"]),))
    for site in (a, b):
        env.db.add(StockLevel(warehouse_id=site["id"], product_id=env.chai.id, brand_id=None, min_qty=300))
    env.db.commit()
    viewer = _viewer(env, "tat_ca")
    client = client_as(viewer)
    assert _detail(client, env.chai.code, site_id=a["id"])[1:] == (0, [])
    card, column, orders = _detail(client, env.chai.code, site_id=b["id"])
    assert (D(str(card)), column, orders[0]["po_code"]) == (100, 100, po.code)
    rows = client.get("/api/stock/reports/KB06").json()["data"]["items"]
    assert {r["site_id"]: (D(str(r["incoming_qty"])), D(str(r["reorder_qty"]))) for r in rows} == {a["id"]: (0, 300), b["id"]: (100, 200)}


def test_phan_ve_kho_khac_ghi_rieng_va_ma_lech_hoa_thuong(env, client_as):  # noqa: F811
    """Y5: dòng chia hai kho ghi thêm phần về kho khác. Y6: mã gõ *kva* kèm dấu cách, mã hàng khác hoa thường vẫn ra cùng số."""
    a, b = _two_sites(env, client_as)
    po, _ = _order(env, 100, warehouse=f" {a['code'].lower()} ", deliveries=((40, 0, f"{b['code'].lower()} "),))
    from app.modules.purchase_order.model import POItem
    env.db.query(POItem).filter(POItem.po_id == po.id).update({"product_code": f" {env.chai.code.lower()}"})
    env.db.commit()
    client = client_as(_viewer(env, "tat_ca"))
    got = {}
    for name, site_id in (("tong", None), ("A", a["id"]), ("B", b["id"])):
        card, column, orders = _detail(client, env.chai.code, site_id=site_id)
        assert D(str(card)) == column, name
        got[name] = (column, D(str(orders[0]["remaining_elsewhere_qty"])))
    assert got == {"tong": (100, 0), "A": (60, 40), "B": (40, 60)}


@pytest.mark.parametrize(("remaining", "deliveries", "expected"), [
    #  Đặt 100, giao A nhận thiếu còn 40, lập lần mới 40 sang B, B mới nhận 20: 20 còn lại vẫn là của B, không nhảy về A.
    pytest.param(20, [("", 100, 60), ("B", 40, 20)], {"b": 20}, id="nhan_thieu_hai_lan",
                 marks=pytest.mark.xfail(strict=True, reason="Y9: lần giao bù nhận được một phần thì số còn về nhảy lại kho cũ")),
    #  Kế hoạch A 60, B 40; kho A ghi 30 bằng *Lần nhận ngoài kế hoạch* (số giao 0): A còn 30, B vẫn còn 40.
    pytest.param(70, [("", 60, 0), ("B", 40, 0), ("", 0, 30)], {"a": 30, "b": 40}, id="nhan_ngoai_ke_hoach_kho_A",
                 marks=pytest.mark.xfail(strict=True, reason="Y10: số nhận ngoài kế hoạch của kho A bị trừ vào phần của kho B")),
    (70, [("", 60, 0), ("B", 40, 0), ("B", 0, 30)], {"a": 60, "b": 10}),
    (20, [("", 60, 50), ("B", 40, 30)], {"a": 10, "b": 10}),
])
def test_chia_so_con_ve_khi_nhan_nhieu_lan(remaining, deliveries, expected):
    from app.modules.stock.incoming_split import split_remaining

    assert split_remaining(D(remaining), "A", [(code, D(ship), D(received)) for code, ship, received in deliveries]) == expected


@pytest.mark.parametrize("seed", range(5))
def test_tong_cac_kho_bang_kho_tong(env, client_as, seed):  # noqa: F811
    """Mọi kho của dòng và của lần giao đều là A hoặc B thì A + B = Kho tổng: nhận dư, nhận thiếu nhiều lần, dòng và đơn đã đóng."""
    pick = random.Random(100 + seed).choice
    a, b = _two_sites(env, client_as)
    codes = [a["code"], b["code"], a["code"].lower(), f"{b['code']} ", *_subs(env, a["id"]), *_subs(env, b["id"])]
    for _ in range(25):
        rows = [(pick([0, 20, 33.5, 60]), pick([0, 0, 10, 33.5, 80]), pick([None, *codes])) for _ in range(pick([0, 1, 2, 4]))]
        _order(env, pick([-5, 0, 7.5, 40, 100]), warehouse=pick(codes), deliveries=rows,
               status=pick(["approved", "partial", "received", "completed", "cancelled"]),
               progress=pick(["ordered", "ordered", "paused", "cancelled", "completed"]))
    client = client_as(_viewer(env, "tat_ca"))
    got = []
    for site_id in (None, a["id"], b["id"]):
        card, column, _ = _detail(client, env.chai.code, site_id=site_id)
        assert D(str(card)) == column, site_id
        got.append(column)
    assert got[0] == got[1] + got[2] > 0
