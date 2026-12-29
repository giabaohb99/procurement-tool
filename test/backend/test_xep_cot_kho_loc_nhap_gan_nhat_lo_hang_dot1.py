"""Màn Lô hàng đợt 1 (plan 261229 bản 0.3 mục 5.2, 5.3), phần máy chủ của Agent 3: Kho tổng xếp theo cột một kho vật lý
(`sort_by=site_<id>`), Tồn kho lọc *Nhập gần nhất* (`last_in_from`, `last_in_to`, tính cả hai đầu) ở cả hai cách xem. Dữ liệu giả.
"""
from datetime import date

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from test_bao_cao_kho_cum_d_cr810 import _bal, env  # noqa: F401 — fixture hai kho vật lý NM, TM


def _world(env):
    """Chai: NM 100 (vào 01/12), TM 10 (vào 20/12). Nhãn: chỉ TM 50 (vào 10/11). Hộp chưa có ngày vào: NM 5."""
    from app.modules.product.model import Product
    from app.modules.stock.model import StockBalance

    nm, tm = env.nm_subs["NM1"], env.tm_subs["TM1"]
    box = Product(code="HOP9001", name="Hộp thử", item_role=1, unit="Cái")
    env.db.add(box)
    env.db.commit()
    _bal(env, nm, 100, 1000)
    _bal(env, tm, 10, 100)
    _bal(env, tm, 50, 500, product=env.nhan)
    _bal(env, nm, 5, 50, product=box)
    dates = {(env.chai.id, nm.id): date(2026, 12, 1), (env.chai.id, tm.id): date(2026, 12, 20),
             (env.nhan.id, tm.id): date(2026, 11, 10)}
    for b in env.db.query(StockBalance).all():
        b.last_in_date = dates.get((b.product_id, b.warehouse_id))
    env.db.commit()
    return box


def _codes(client, path, **params):
    res = client.get(path, params={"page_size": 100, **params})
    assert res.status_code == 200, res.text
    return [r["product_code"] for r in res.json()["data"]["items"]]


def test_kho_tong_xep_theo_cot_mot_kho_trong_cuoi(env, client_as):
    box = _world(env)
    client = client_as(env.viewer)
    tm = f"site_{env.tm.id}"
    assert _codes(client, "/api/stock/total-matrix", sort_by=tm, sort_dir="desc") == [env.nhan.code, env.chai.code, box.code]
    assert _codes(client, "/api/stock/total-matrix", sort_by=tm, sort_dir="asc") == [env.chai.code, env.nhan.code, box.code], \
        "kho không có hàng là ô trống, nằm cuối cả hai chiều"
    nm = f"site_{env.nm.id}"
    assert _codes(client, "/api/stock/total-matrix", sort_by=nm, sort_dir="desc")[:2] == [env.chai.code, box.code]
    res = client.get("/api/stock/total-matrix", params={"sort_by": tm})
    assert tm not in res.json()["data"]["items"][0], "khóa xếp tạm không lọt ra dòng"
    assert _codes(client, "/api/stock/total-matrix", sort_by="site_999999") == sorted([env.chai.code, env.nhan.code, box.code]), \
        "kho lạ: về cách xếp mặc định"


def test_ton_kho_loc_nhap_gan_nhat_hai_cach_xem(env, client_as):
    box = _world(env)
    client = client_as(env.viewer)
    item = "/api/stock/lookup"
    assert set(_codes(client, item, last_in_from="2026-12-01")) == {env.chai.code}, "mỗi mã: ngày vào mới nhất của mã"
    assert set(_codes(client, item, last_in_to="2026-11-30")) == {env.nhan.code}
    assert set(_codes(client, item, last_in_from="2026-11-10", last_in_to="2026-11-10")) == {env.nhan.code}, "tính cả hai đầu"
    assert set(_codes(client, item)) == {env.chai.code, env.nhan.code, box.code}, "không gửi thì không lọc"
    rows = client.get(item, params={"last_in_from": "2026-12-01"}).json()["data"]["items"]
    assert rows[0]["last_in_date"] == "2026-12-20"
    sub = client.get(item, params={"mode": "sub", "last_in_from": "2026-12-01", "last_in_to": "2026-12-05",
                                   "page_size": 100}).json()["data"]["items"]
    assert [(r["product_code"], r["site_id"]) for r in sub] == [(env.chai.code, env.nm.id)], "kho con: ngày vào của từng dòng"
    assert client.get(item, params={"last_in_from": "2026-13-01"}).status_code == 400
    assert client.get(item, params={"last_in_from": "2026-12-05", "last_in_to": "2026-12-01"}).status_code == 400
