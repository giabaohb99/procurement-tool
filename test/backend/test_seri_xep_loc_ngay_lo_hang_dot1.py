"""Màn Lô hàng đợt 1 (plan 261229 bản 0.3 mục 5.4), phần máy chủ của Agent 3: `GET /api/stock/serials` nhận `sort`
(`serial_no`, `lot_no`, `last_date`, dấu trừ là giảm, ô trống cuối) và `date_from`, `date_to` theo ngày phiếu của lần đi gần
nhất (tính cả hai đầu). Dữ liệu giả.
"""
from datetime import timedelta

import pytest
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import today
from test_kho_seri_cum_9_cr810 import URL, _get, _in, _nos, _out, _viewer, env  # noqa: F401


def _world(env):
    """SN-A lô L-B vào 10 ngày trước; SN-B lô L-A vào 5 ngày trước rồi ra hôm qua; SN-C không lô vào hôm nay. Không lọc
    trạng thái thì danh sách gồm cả seri đã ra (chỉ bỏ *Chưa nhập*)."""
    from app.modules.stock import lot_service

    la, lb = (lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": no}])[0] for no in ("L-A", "L-B"))
    d10, d5, d1 = (today() - timedelta(days=n) for n in (10, 5, 1))
    _in(env, ["SN-A"], lot_id=lb.id, doc_date=d10)
    _in(env, ["SN-B"], lot_id=la.id, doc_date=d5)
    _out(env, ["SN-B"], doc_date=d1)
    _in(env, ["SN-C"])
    return d10, d5, d1


def test_xep_theo_lo_va_ngay_trong_cuoi(env, client_as):  # noqa: F811
    _world(env)
    client = _viewer(env, client_as)
    assert _nos(client) == ["SN-A", "SN-B", "SN-C"], "mặc định như cũ: theo số"
    assert _nos(client, status=2) == ["SN-B"]
    assert _nos(client, sort="-serial_no") == ["SN-C", "SN-B", "SN-A"]
    assert _nos(client, sort="lot_no") == ["SN-B", "SN-A", "SN-C"], "lô trống nằm cuối"
    assert _nos(client, sort="-lot_no") == ["SN-A", "SN-B", "SN-C"], "giảm dần lô trống vẫn cuối"
    assert _nos(client, sort="last_date") == ["SN-A", "SN-B", "SN-C"]
    assert _nos(client, sort="-last_date") == ["SN-C", "SN-B", "SN-A"]


def test_loc_ngay_lan_di_gan_nhat_ca_hai_dau(env, client_as):  # noqa: F811
    d10, d5, d1 = _world(env)
    client = _viewer(env, client_as)
    assert _nos(client, date_from=str(d10), date_to=str(d10)) == ["SN-A"], "tính cả hai đầu"
    assert _nos(client, date_from=str(d5)) == ["SN-B", "SN-C"], "SN-B lần đi gần nhất là phiếu xuất hôm qua"
    assert _nos(client, status=2, date_to=str(d1)) == ["SN-B"], "seri đã ra lọc theo ngày phiếu xuất"
    data = _get(client, date_from=str(d10), sort="-last_date")
    assert data["total"] == 3 and data["items"][0]["last_doc_date"] == str(today())


@pytest.mark.parametrize("params", [{"sort": "--serial_no"}, {"sort": "warehouse"},
                                    {"date_from": "2026-12-10", "date_to": "2026-12-01"}])
def test_tham_so_sai_la_400(env, client_as, params):  # noqa: F811
    assert _viewer(env, client_as).get(URL, params=params).status_code == 400
