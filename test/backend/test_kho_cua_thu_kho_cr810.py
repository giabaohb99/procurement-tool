"""bao-CR-810 (A1 giao 15/12/2026): tên kho vật lý ở màn nhận hàng và danh sách kho của thủ kho cho ô chọn phiếu kho.

- Màn nhận hàng: mỗi kho ở `my_warehouses` (chi tiết ĐMH, bộ lọc) và `warehouses` (bộ lọc) có `parent_name` là tên kho vật lý
  cha, kho không có cha là chuỗi rỗng; giao diện ghi *Kho vật lý › Kho con*.
- `GET /api/warehouses/mine` trả `{"my_warehouse_ids": [...] | null}`: grant phiếu kho rộng thì null (không lọc), chỉ grant
  *của mình* thì kho vật lý được gán cùng mọi kho con, chưa giao kho thì rỗng; thiếu `stock_doc.read` thì 403. Đường này đứng
  trước đường chung `/api/warehouses/{oid}` nên hai đường cũ vẫn chạy.
"""
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import assign_keeper, grant, make_po, make_user
from test_thu_kho_kho_vat_ly_cr810 import _subs, env  # noqa: F401


def _by_code(rows):
    """Theo mã kho, gồm cả kho con nằm trong `subs` của dòng kho vật lý (plan 261216 mục 7 điểm 4)."""
    out = {}
    for w in rows:
        out[w["code"]] = w
        out.update({s["code"]: s for s in w.get("subs") or []})
    return out


def _site(env):
    return env.db.get(type(env.kho), env.site_id)


def test_nhan_hang_kho_con_co_ten_kho_vat_ly(env, client_as):
    po, *_ = make_po(env, warehouse="NM1")
    keeper = make_user(env, "thukho")
    grant(env, keeper, "goods_receipt", "own", ("read", "write"))
    assign_keeper(env, _site(env), keeper.id)
    client = client_as(keeper)

    detail = _by_code(client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["my_warehouses"])
    assert detail["NM1"]["parent_name"] == "Nhà máy thử"
    assert detail["NM1"]["parent_id"] == env.site_id

    res = client.get("/api/goods-receipt/filter-options")
    assert res.status_code == 200, res.text
    options = res.json()["data"]
    assert _by_code(options["my_warehouses"])["NM1"]["parent_name"] == "Nhà máy thử"
    assert _by_code(options["warehouses"])["NM1"]["parent_name"] == "Nhà máy thử"


def test_nhan_hang_kho_khong_co_cha_ten_kho_vat_ly_rong(env, client_as):
    po, *_ = make_po(env, warehouse="NM1")
    buyer = make_user(env, "thu_mua")
    grant(env, buyer, "goods_receipt", "all", ("read", "write"))
    rows = _by_code(client_as(buyer).get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["my_warehouses"])
    assert rows["BS"]["parent_id"] is None and rows["BS"]["parent_name"] == ""
    assert rows["NM1"]["parent_name"] == "Nhà máy thử"


def _mine(client):
    res = client.get("/api/warehouses/mine")
    assert res.status_code == 200, res.text
    return res.json()["data"]["my_warehouse_ids"]


def test_kho_cua_thu_kho_gom_kho_vat_ly_va_kho_con(env, client_as):
    keeper = make_user(env, "thukho")
    grant(env, keeper, "stock_doc", "own", ("read", "create"))
    assign_keeper(env, _site(env), keeper.id)
    expected = sorted([env.site_id, *(w.id for w in _subs(env).values())])
    assert len(expected) > 1
    assert _mine(client_as(keeper)) == expected


def test_kho_cua_thu_kho_chua_giao_kho_thi_rong(env, client_as):
    keeper = make_user(env, "thukho")
    grant(env, keeper, "stock_doc", "own", ("read",))
    assert _mine(client_as(keeper)) == []


def test_kho_cua_thu_kho_grant_rong_thi_null(env, client_as):
    manager = make_user(env, "quan_ly")
    grant(env, manager, "stock_doc", "company", ("read",))
    assert _mine(client_as(manager)) is None
    #  Có cả grant của mình lẫn grant tất cả (hai vai): vẫn không lọc.
    both = make_user(env, "hai_vai")
    grant(env, both, "stock_doc", "own", ("read",))
    grant(env, both, "stock_doc", "all", ("read",))
    assign_keeper(env, _site(env), both.id)
    assert _mine(client_as(both)) is None


def test_kho_cua_thu_kho_thieu_quyen_doc_phieu_403(env, client_as):
    viewer = make_user(env, "xem_kho")
    grant(env, viewer, "warehouse", "all", ("read",))
    assert client_as(viewer).get("/api/warehouses/mine").status_code == 403


def test_duong_mine_khong_lam_hong_hai_duong_cu(env, client_as):
    admin = client_as(env.admin)
    res = admin.get(f"/api/warehouses/{env.kho.id}")
    assert res.status_code == 200, res.text
    assert res.json()["data"]["code"] == "HL"
    assert admin.get(f"/api/warehouses/{env.kho.id}/keepers").status_code == 200
