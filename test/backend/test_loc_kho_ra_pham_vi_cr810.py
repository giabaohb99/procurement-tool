"""bao-CR-810 — Rà độc lập LOC-KHO (biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 21): lọc theo kho vật lý chỉ
THU HẸP cái người xem vốn thấy, không lộ phiếu, tồn, giá trị của kho ngoài phạm vi.

Luật sẵn có (`get_keeper_warehouse_ids`): gán thủ kho ở một ngăn tính là thủ kho cả kho vật lý đó.
"""
import pytest
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc, post
from nhan_hang_factory import assign_keeper, grant, make_po, make_user
from test_chuyen_hai_buoc_cr810 import _posted_send, _receive, _stock, env  # noqa: F401

REPORTS = ("KB02", "KB03", "KB05", "KB06", "KB07", "KB12", "KB13", "KB14", "KB15", "KB16")


def _seed(env):  # noqa: F811
    """Hai kho vật lý NM, TM, kho cũ HL: nhập từng ngăn, chuyến NM -> TM còn trên đường, chuyến đã nhận, phiếu nháp, phiếu nội bộ kho."""
    _stock(env, 100, 1000)
    _stock(env, 7, 1000, sub="NM2")
    sent = _posted_send(env, 10)
    done = _posted_send(env, 4)
    assert _receive(env, done, [(4, 0, None)]).posted
    make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id}], warehouse_id=env.nms["NM1"].id,
             to_warehouse_id=env.nms["NM2"].id)
    make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "1000"}])
    only_tm = make_doc(env, 1, "NHAP_KHAC", [{"qty": "55", "unit_cost": "3000"}], warehouse_id=env.tms["TM1"].id)
    assert post(env, only_tm).posted
    return sent, only_tm


def _keeper(env, warehouse, company_id=None):  # noqa: F811
    from app.modules.catalog.model import Warehouse

    user = make_user(env, f"tk_{warehouse if isinstance(warehouse, int) else warehouse.id}_{company_id}")
    for entity in ("stock_doc", "stock", "stock_value"):
        grant(env, user, entity, "own", ("read", "export"))
    assign_keeper(env, env.db.get(Warehouse, warehouse) if isinstance(warehouse, int) else warehouse, user.id, company_id)
    return user


def _docs(client, **params):
    res = client.get("/api/stock/docs", params={"limit": 200, **params})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    ids = [r["id"] for r in data["items"]]
    assert data["total"] == len(ids) == len(set(ids))
    return set(ids)


def _all_warehouse_ids(env):  # noqa: F811
    from app.modules.catalog.model import Warehouse

    return [i for (i,) in env.db.query(Warehouse.id).all()]


@pytest.mark.parametrize("who", ["ngan_nm1", "kho_nm", "ngan_tm1", "khac_cong_ty", "khong_kho", "tat_ca"])
def test_loc_phieu_dung_bang_phan_giao_voi_danh_sach_dang_thay(env, client_as, who):  # noqa: F811
    """Mọi kho trong danh mục, mọi người xem: có lọc = không lọc giao với phiếu chạm kho đó, tính lại độc lập từ dữ liệu."""
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.model import StockDoc

    _seed(env)
    user = {"ngan_nm1": lambda: _keeper(env, env.nms["NM1"]), "kho_nm": lambda: _keeper(env, env.nm["id"]),
            "ngan_tm1": lambda: _keeper(env, env.tms["TM1"]), "khac_cong_ty": lambda: _keeper(env, env.nm["id"], env.company_b.id),
            "khong_kho": lambda: make_user(env, "khong_kho"), "tat_ca": lambda: make_user(env, "tat_ca")}[who]()
    if who in ("khong_kho", "tat_ca"):
        grant(env, user, "stock_doc", "own" if who == "khong_kho" else "all", ("read",))
    client = client_as(user)
    visible = _docs(client)
    if who in ("khac_cong_ty", "khong_kho"):
        assert visible == set()
    else:
        assert visible
    parent = dict(env.db.query(Warehouse.id, Warehouse.parent_id).all())

    def under(wid, top):
        while wid:
            if wid == top:
                return True
            wid = parent.get(wid)
        return False

    touches = {d.id: (d.warehouse_id, d.to_warehouse_id, d.dest_warehouse_id) for d in env.db.query(StockDoc).all()}
    for wid in _all_warehouse_ids(env):
        expected = {i for i in visible if any(under(w, wid) for w in touches[i])}
        assert _docs(client, warehouse_id=wid) == expected, wid
        for extra in ({"status": 2}, {"transit_state": 1}, {"q": env.chai.code}):
            assert _docs(client, warehouse_id=wid, **extra) == expected & _docs(client, **extra), (wid, extra)


def test_thu_kho_nm_loc_kho_tm_chi_thay_chuyen_lien_quan_minh(env, client_as):  # noqa: F811
    sent, only_tm = _seed(env)
    client = client_as(_keeper(env, env.nms["NM1"]))
    seen = _docs(client, warehouse_id=env.tm["id"])
    assert sent.id in seen and only_tm.id not in seen


@pytest.mark.parametrize("code", REPORTS)
def test_bao_cao_loc_kho_ngoai_pham_vi_khong_ra_so(env, client_as, code):  # noqa: F811
    """Thủ kho giữ một ngăn của NM: lọc TM thì không dòng nào; lọc Kho tổng không nhiều hơn lọc NM. Xuất Excel đi cùng đường tính."""
    _seed(env)
    client = client_as(_keeper(env, env.nms["NM1"]))

    def run(wid):
        res = client.get(f"/api/stock/reports/{code}", params={"warehouse_id": wid, "limit": 200, "date_from": "2020-01-01",
                                                               "only_need": "false", "include_no_lot": "true"})
        assert res.status_code == 200, (code, res.text)
        return res.json()["data"]

    tm, nm, total = run(env.tm["id"]), run(env.nm["id"]), run(env.total.id)
    if code == "KB14":          # bảng kê theo PHIẾU: chuyến NM -> TM chạm cả hai kho, thủ kho NM vốn thấy phiếu đó
        assert "3000" not in str([r.get("unit_cost") for r in tm["items"]])
    else:
        assert tm["items"] == [] or all(not r.get(k) for r in tm["items"] for k in ("qty", "value", "total", "amount", "closing_qty"))
        assert not any(t.get("value") not in (None, 0, "0", "0.0000", "0.000", "") for t in tm.get("tiles") or [] if t.get("kind") == "money"), tm["tiles"]
    assert "165000" not in str(tm) and "165000" not in str(total)      # 55 x 3000, chỉ có ở TM
    if code not in ("KB06", "KB12", "KB15"):        # ba báo cáo này không có dòng nào với dữ liệu mẫu
        assert nm["items"] and total["items"]
    if code in ("KB02", "KB03", "KB05", "KB07"):
        assert len(total["items"]) == len(nm["items"])


def test_ton_kho_loc_kho_ngoai_pham_vi_rong(env, client_as):  # noqa: F811
    _seed(env)
    client = client_as(_keeper(env, env.nms["NM1"]))
    for wid, some in ((env.tm["id"], False), (env.tms["TM1"].id, False), (env.nm["id"], True), (env.nms["NM2"].id, True)):
        data = client.get("/api/stock/balances", params={"warehouse_id": wid, "limit": 100}).json()["data"]
        assert bool(data["items"]) is some, wid


def test_nhan_hang_loc_ma_kho_khac_khong_lo_don_co_dong_o_kho_do(env, client_as):  # noqa: F811
    """ĐMH thủ kho NM thấy được, có dòng khác giao về TM. Ô lọc không bày TM; gõ thẳng mã TM thì không được lộ rằng đơn có hàng về TM."""
    from app.modules.purchase_order.model import PODelivery, POItem

    po, *_ = make_po(env, warehouse="NM1")
    other = POItem(po_id=po.id, product_code=env.chai.code, product_name=env.chai.name, unit="Cái", qty_order=9, price=1,
                   warehouse_code="TM1", progress_status="ordered", created_by=1)
    env.db.add(other)
    env.db.flush()
    env.db.add(PODelivery(po_id=po.id, po_item_id=other.id, delivery_no=1, ship_qty=9, received_qty=0, created_by=1))
    env.db.commit()
    keeper = make_user(env, "tk_nm")
    grant(env, keeper, "goods_receipt", "own", ("read", "write"))
    assign_keeper(env, env.nms["NM1"], keeper.id)
    client = client_as(keeper)
    options = client.get("/api/goods-receipt/filter-options").json()["data"]["warehouses"]
    assert [w["code"] for w in options] == ["NM"]

    def found(code):
        return [r["id"] for r in client.get("/api/goods-receipt/purchase-orders", params={"warehouse_code": code}).json()["data"]["items"]]

    assert found("NM") == found("NM1") == [po.id]
    assert found("TM") == found("TM1") == []


def test_nhan_hang_loc_kho_minh_o_cong_ty_khac_cong_ty_don(env, client_as):  # noqa: F811
    """Thủ kho NM cho mọi công ty, thủ kho TM chỉ cho công ty B: đơn công ty A có dòng về TM thì lọc TM không được ra đơn đó."""
    from app.modules.catalog.model import Warehouse

    po, *_ = make_po(env, warehouse="NM1", deliveries=((60, 0, "TM1"), (40, 0, None)))
    own, *_ = make_po(env, warehouse="TM1", company_id=env.company_b.id)
    keeper = make_user(env, "tk_hai_kho")
    grant(env, keeper, "goods_receipt", "own", ("read",))
    assign_keeper(env, env.nms["NM1"], keeper.id)
    assign_keeper(env, env.db.get(Warehouse, env.tm["id"]), keeper.id, env.company_b.id)
    client = client_as(keeper)

    def found(code):
        return [r["id"] for r in client.get("/api/goods-receipt/purchase-orders", params={"warehouse_code": code}).json()["data"]["items"]]

    assert (found("NM"), found("TM"), found("TM1")) == ([po.id], [own.id], [own.id])
