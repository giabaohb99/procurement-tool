"""bao-CR-810 LOC-KHO (22/12/2026): ô lọc kho chọn kho vật lý thì gồm mọi ngăn bên dưới, gửi một ngăn thì chỉ ngăn đó.

- `GET /api/stock/docs?warehouse_id=`: kho đi, kho nhận hoặc kho đến thật.
"""
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc
from nhan_hang_factory import grant, make_user
from test_chuyen_hai_buoc_cr810 import _posted_send, _stock, env  # noqa: F401


def _doc_reader(env, client_as):  # noqa: F811
    reader = make_user(env, "xem_phieu")
    grant(env, reader, "stock_doc", "all", ("read",))
    client = client_as(reader)

    def ids(warehouse_id):
        res = client.get("/api/stock/docs", params={"warehouse_id": warehouse_id, "limit": 100})
        assert res.status_code == 200, res.text
        data = res.json()["data"]
        assert data["total"] == len(data["items"])
        return {row["id"] for row in data["items"]}

    return ids


def test_loc_phieu_kho_theo_kho_vat_ly_gom_moi_ngan(env, client_as):  # noqa: F811
    first = _stock(env, 100, 1000)
    second = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "1000"}], warehouse_id=env.nms["NM2"].id)
    legacy = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "1000"}])          # kho HL cũ, chưa có kho cha
    ids = _doc_reader(env, client_as)

    assert ids(env.nm["id"]) == {first.id, second.id}
    assert ids(env.nms["NM1"].id) == {first.id}
    assert ids(env.nms["NM2"].id) == {second.id}
    assert ids(env.kho.id) == {legacy.id}
    assert ids(env.tm["id"]) == set()
    assert ids(999999) == set()


def test_loc_phieu_chuyen_theo_kho_den_la_ngan_cua_kho_vat_ly(env, client_as):  # noqa: F811
    stocked = _stock(env, 100, 1000)
    send = _posted_send(env, 10)                                                       # NM1 gửi, kho đến thật TM1
    inner = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id}],
                     warehouse_id=env.nms["NM1"].id, to_warehouse_id=env.nms["NM2"].id)
    ids = _doc_reader(env, client_as)

    assert ids(env.tm["id"]) == {send.id}
    assert ids(env.tms["TM1"].id) == {send.id}
    assert ids(env.nm["id"]) == {stocked.id, send.id, inner.id}      # cả hai đầu cùng một kho vật lý: một dòng, không lặp
    assert ids(env.nms["NM2"].id) == {inner.id}


def test_loc_kho_vat_ly_khong_mo_rong_pham_vi_nguoi_xem(env, client_as):  # noqa: F811
    _stock(env, 100, 1000)
    outsider = make_user(env, "nguoi_ngoai")
    grant(env, outsider, "stock_doc", "own", ("read",))
    data = client_as(outsider).get("/api/stock/docs", params={"warehouse_id": env.nm["id"]}).json()["data"]
    assert data["total"] == 0
