"""bao-CR-810 — ai thấy đơn nào trên màn thủ kho (tài liệu Kho 03 mục 4.1, 4.2, 4.4).

Thấy theo kho được gán (kho tổng gồm kho con; kho lỗi cùng kho tổng không còn tính, cụm b), dòng gán có công ty / trống công ty, đơn `company_id = 0`,
lần giao về hai kho, không gán thì trống, phạm vi rộng thấy cả đơn, ngoài kho mình 404, bộ lọc.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import assign_keeper, build_stock_env, grant, keeper_env, make_po, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _ids(client, **params):
    res = client.get("/api/goods-receipt/purchase-orders", params=params)
    assert res.status_code == 200, res.text
    return [row["id"] for row in res.json()["data"]["items"]]


def test_thay_don_theo_kho_duoc_gan_ngoai_kho_minh_404(env, client_as):
    po_hl, *_ = make_po(env)
    po_bs, *_ = make_po(env, warehouse="BS")
    draft, *_ = make_po(env, status="draft")
    client = client_as(keeper_env(env))
    assert _ids(client) == [po_hl.id]
    assert client.get(f"/api/goods-receipt/purchase-orders/{po_hl.id}").status_code == 200
    assert client.get(f"/api/goods-receipt/purchase-orders/{po_bs.id}").status_code == 404
    assert client.get(f"/api/goods-receipt/purchase-orders/{draft.id}").status_code == 404


def test_khong_gan_kho_thi_trong_kem_cau_bao(env, client_as):
    make_po(env)
    user = make_user(env, "chua_gan")
    grant(env, user, "goods_receipt", "own", ("read", "write"))
    data = client_as(user).get("/api/goods-receipt/purchase-orders").json()["data"]
    assert data["items"] == [] and "chưa được giao kho" in data["message"]
    assert data["scope_message"] == "Chưa được giao kho nào"              # cùng trường với các đường tồn (cụm b lượt 3)
    keeper = client_as(keeper_env(env)).get("/api/goods-receipt/purchase-orders").json()["data"]
    assert keeper["scope_message"] is None


def test_kho_tong_gom_kho_con_kho_loi_cung_kho_tong_khong_con_tinh(env, client_as):
    """Cụm b (A1 chốt 14/12): bỏ luật cộng kho lỗi cùng kho tổng theo cờ `is_defect`; kho Lỗi nay là kho con của kho vật lý."""
    from app.modules.catalog.model import Warehouse

    env.kho.parent_id = env.kho_tong.id
    loi = Warehouse(code="HL-L", name="Hà Long lỗi", parent_id=env.kho_tong.id, is_defect=True, uses_stock_ledger=True)
    env.db.add(loi)
    env.db.commit()
    po, *_ = make_po(env)
    via_group = keeper_env(env, warehouse=env.kho_tong)
    assert _ids(client_as(via_group)) == [po.id]
    via_child = make_user(env, "thukho_con")
    grant(env, via_child, "goods_receipt", "own", ("read", "write"))
    assign_keeper(env, env.kho, via_child.id)
    detail = client_as(via_child).get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    assert {w["code"] for w in detail["my_warehouses"]} == {"HL"}


def test_dong_gan_co_cong_ty_trong_cong_ty_va_don_cong_ty_0(env, client_as):
    po_ida, *_ = make_po(env)
    po_zero, *_ = make_po(env, company_id=0)
    only_b = keeper_env(env, company_id=env.company_b.id)
    assert _ids(client_as(only_b)) == []
    only_ida = make_user(env, "thukho_ida")
    grant(env, only_ida, "goods_receipt", "own", ("read",))
    assign_keeper(env, env.kho, only_ida.id, env.company.id)
    assert _ids(client_as(only_ida)) == [po_ida.id]                   # đơn công ty 0 chỉ khớp dòng trống công ty
    every = make_user(env, "thukho_moi_cty")
    grant(env, every, "goods_receipt", "own", ("read",))
    assign_keeper(env, env.kho, every.id)
    assert set(_ids(client_as(every))) == {po_ida.id, po_zero.id}


def test_lan_giao_hai_kho_thu_kho_chi_thay_lan_giao_kho_minh(env, client_as):
    po, item, (d1, d2) = make_po(env, deliveries=((60, 0, None), (40, 0, "BS")))
    client = client_as(keeper_env(env))
    deliveries = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0]["deliveries"]
    assert [d["id"] for d in deliveries] == [d1.id]
    #  Người có phạm vi rộng thấy cả đơn, cả hai lần giao.
    boss = make_user(env, "quan_ly")
    grant(env, boss, "goods_receipt", "all", ("read",))
    deliveries = client_as(boss).get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0]["deliveries"]
    assert [d["id"] for d in deliveries] == [d1.id, d2.id]
    assert all(not d["can_write"] for d in deliveries)                 # chỉ có quyền xem


def test_bo_loc_tinh_trang_nhan_tim_kiem_va_kho(env, client_as):
    waiting, *_ = make_po(env)
    partial, *_ = make_po(env, deliveries=((100, 30, None),))
    full, item, _ = make_po(env, deliveries=((100, 100, None),))
    from app.modules.purchase_order.model import POItem

    for po in (partial, full):
        it = env.db.query(POItem).filter(POItem.po_id == po.id).one()
        it.qty_received = 30 if po is partial else 100
    env.db.commit()
    client = client_as(keeper_env(env))
    assert _ids(client, receipt_state=1) == [waiting.id]
    assert _ids(client, receipt_state=2) == [partial.id]
    assert _ids(client, receipt_state=3) == [full.id]
    assert _ids(client, q=partial.code) == [partial.id]
    assert set(_ids(client, warehouse_code="HL")) == {waiting.id, partial.id, full.id}
    assert _ids(client, warehouse_code="BS") == []
    rows = client.get("/api/goods-receipt/purchase-orders", params={"sort_by": "code", "sort_dir": "asc"}).json()["data"]
    assert [r["id"] for r in rows["items"]] == sorted(r["id"] for r in rows["items"])
