"""bao-CR-810 U1 + U2 (biên bản `doc/erp/kho/kiem-thu/261221-danh-gia-bo-loc-kho.md`, chủ dự án gật 21/12) — danh sách *Nhận
hàng theo ĐMH*: lọc theo ngày hẹn giao, xếp cột *Hẹn giao gần nhất* tại máy chủ, lựa chọn *Chưa nhận đủ* và *Lệch sổ kho*.
"""
from datetime import timedelta

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, keeper_env, make_po

URL = "/api/goods-receipt/purchase-orders"


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _codes(client, **params):
    res = client.get(URL, params={"page_size": 100, **params})
    assert res.status_code == 200, res.text
    return [row["code"] for row in res.json()["data"]["items"]]


def _promise(env, delivery, day):
    delivery.promised_date = day.isoformat()
    env.db.commit()


def test_loc_hen_giao_va_xep_hen_giao_gan_nhat(env, client_as):  # noqa: F811
    from app.core.vn_time import vn_today

    today = vn_today()
    late, _, (d_late,) = make_po(env)
    soon, _, (d_soon,) = make_po(env)
    later, _, (d_later,) = make_po(env)
    blank, _, _ = make_po(env)                                           # không hẹn ngày nào
    done, _, (d_done,) = make_po(env, deliveries=((100, 100, None),))   # hẹn hôm nay nhưng đã nhận đủ
    _promise(env, d_late, today - timedelta(days=3))
    _promise(env, d_soon, today)
    _promise(env, d_later, today + timedelta(days=10))
    _promise(env, d_done, today)
    client = client_as(keeper_env(env))

    #  Hôm nay: chỉ lần giao CHƯA nhận đủ hẹn hôm nay; Quá hẹn: hẹn tới hôm qua.
    assert _codes(client, promised_from=today.isoformat(), promised_to=today.isoformat()) == [soon.code]
    assert _codes(client, promised_to=(today - timedelta(days=1)).isoformat()) == [late.code]
    assert set(_codes(client, promised_from=today.isoformat())) == {soon.code, later.code}
    #  Ngày sai dạng thì bỏ qua, không lỗi.
    assert len(_codes(client, promised_from="21/12/2026")) == 5

    #  Xếp: sắp tới trước theo ngày, đơn chỉ còn hẹn đã qua lấy ngày đó; ô trống xuống cuối cả hai chiều.
    asc = _codes(client, sort_by="next_promised_date", sort_dir="asc")
    assert asc[:3] == [late.code, soon.code, later.code] and set(asc[3:]) == {blank.code, done.code}
    desc = _codes(client, sort_by="next_promised_date", sort_dir="desc")
    assert desc[:3] == [later.code, soon.code, late.code] and set(desc[3:]) == {blank.code, done.code}


def test_chua_nhan_du_va_lech_so_kho(env, client_as):  # noqa: F811
    waiting, _, _ = make_po(env)                                         # chờ nhận
    partial, _, _ = make_po(env, deliveries=((100, 40, None),))          # nhận một phần, lệch sổ kho 40 (Thu mua ghi)
    full, item, _ = make_po(env, deliveries=((100, 100, None),))         # nhận đủ, lệch sổ kho 100
    for po_item in (item,):
        po_item.qty_received = 100
    env.db.commit()
    client = client_as(keeper_env(env))

    assert set(_codes(client, receipt_state="not_full")) == {waiting.code, partial.code}
    assert set(_codes(client, receipt_state="stock_gap")) == {partial.code, full.code}
    #  Lệch sổ kho đi cùng ô lọc khác (ở đây: tìm theo số đơn).
    assert _codes(client, receipt_state="stock_gap", q=partial.code) == [partial.code]


def test_lech_so_kho_bang_so_nut_bo_lan_giao_bi_khoa(env, client_as):  # noqa: F811
    """Agent 3 soát dev 21/12 (A1 chốt A): lần giao lệch nhưng DÒNG hoặc ĐƠN đã hoàn thành không có nút Ghi vào sổ kho, nên
    không vào ô lọc Lệch sổ kho; số lọc bằng số đơn có nút."""
    open_po, _, _ = make_po(env, deliveries=((100, 40, None),))
    line_done, done_item, _ = make_po(env, deliveries=((100, 40, None),))
    po_done, _, _ = make_po(env, deliveries=((100, 40, None),))
    done_item.progress_status = "completed"
    po_done.status = "completed"
    env.db.commit()
    client = client_as(keeper_env(env))

    assert _codes(client, receipt_state="stock_gap") == [open_po.code]
    #  Đối chiếu với nút trên màn chi tiết: chỉ đơn trong lọc có lần giao `stock_gap_qty` > 0.
    for po in (open_po, line_done, po_done):
        res = client.get(f"{URL}/{po.id}")
        if res.status_code != 200:
            continue
        gaps = [d["stock_gap_qty"] for it in res.json()["data"]["items"] for d in it["deliveries"]]
        assert (any(g > 0 for g in gaps)) == (po is open_po)
