"""Rà khối *Tiền trong kỳ* ở chi tiết mã (bao-CR-810, biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 15).

Dựng lại ca NAP0070 trên dev: nhập 500 giá 950, nhập 450 giá 950, hủy phiếu 500. Tài liệu 01 (quyết định về phiếu hủy): báo cáo
xuất nhập tồn trừ ngược đúng cột của phiếu gốc, nên trong kỳ chỉ nhập 450 (427.500), không xuất.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import cancel, days_ago, issue, make_doc, post, receipt
from test_bao_cao_kho_cum_d_cr810 import _report
from test_bao_cao_kho_cum_d_cr810 import env as three_level_env  # noqa: F401 — kho ba cấp cho ca phiếu chuyển
from test_the_kho_tien_dieu_chinh_cr810 import _period, _viewer, env  # noqa: F401 — env là fixture

D = Decimal


def _received_twice_first_cancelled(env):  # noqa: F811
    first = receipt(env, 500, cost=950)
    receipt(env, 450, cost=950)
    assert cancel(env, first).posted


def _data(response):
    assert response.status_code == 200, response.text
    return response.json()["data"]


def test_bieu_do_va_kb03_tru_phieu_huy_vao_cot_nhap(env, client_as):  # noqa: F811
    _received_twice_first_cancelled(env)
    client = client_as(_viewer(env, "xem_bieu_do"))
    flow = _data(client.get(f"/api/stock/items/{env.chai.code}/flow"))
    assert (D(str(flow["total_in"])), D(str(flow["total_out"]))) == (D(450), D(0))

    rows = [r for r in _report(client, "KB03", group_by="product")["items"] if r["product_code"] == env.chai.code]
    assert len(rows) == 1
    assert D(str(rows[0]["in_other_value"])) == D(427500)
    assert D(str(rows[0]["out_other_value"])) == D(0)


def test_tien_trong_ky_huy_phieu_nhap_tru_vao_nhap(env, client_as):  # noqa: F811
    _received_twice_first_cancelled(env)
    period = _period(env, client_as, _viewer(env, "ke_toan_huy_nhap"))
    assert period["closing_value"] == D(427500)
    assert (period["in_value"], period["out_value"]) == (D(427500), D(0))


def test_tien_trong_ky_huy_phieu_xuat_tru_vao_xuat(env, client_as):  # noqa: F811
    receipt(env, 100, cost=1000)
    doc, result = issue(env, 40)
    assert result.posted
    assert cancel(env, doc).posted
    period = _period(env, client_as, _viewer(env, "ke_toan_huy_xuat"))
    assert period["closing_value"] == D(100000)
    assert (period["in_value"], period["out_value"]) == (D(100000), D(0))


def _period_of(client, code, **params):
    period = _data(client.get(f"/api/stock/items/{code}", params=params))["period"]
    return {k: D(str(v)) for k, v in period.items() if k.endswith("_value")}


@pytest.mark.parametrize("kind", ["nhap", "xuat"])
def test_huy_phieu_cua_ky_truoc_thi_cot_cua_phieu_goc_am(env, client_as, kind):  # noqa: F811
    """Phiếu gốc trước kỳ, phiếu hủy trong kỳ: cột của phiếu gốc âm, cột kia bằng 0, đầu kỳ và cuối kỳ đúng theo sổ kho."""
    doc = receipt(env, 500, cost=950, doc_date=days_ago(10))
    if kind == "xuat":
        doc, result = issue(env, 200, doc_date=days_ago(9))
        assert result.posted
    assert cancel(env, doc).posted
    client = client_as(_viewer(env, f"ke_toan_ky_truoc_{kind}"))
    period = _period_of(client, env.chai.code, date_from=days_ago(5).isoformat())
    got = tuple(period[k] for k in ("opening_value", "in_value", "out_value", "closing_value"))
    assert got == ((D(475000), D(-475000), D(0), D(0)) if kind == "nhap" else (D(285000), D(0), D(-190000), D(475000)))


def test_phieu_chuyen_va_huy_phieu_chuyen_xem_tai_kho_va_kho_tong(three_level_env, client_as):  # noqa: F811
    """Xem tại kho đi: chuyển đi tính vào xuất, hủy thì xuất về 0, nhập giữ nguyên. Xem Kho tổng: chuyển không tính, trước và sau hủy."""
    env = three_level_env  # noqa: F811
    receipt(env, 200, cost=10, warehouse_id=env.tm_subs["TM1"].id)
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "80"}], warehouse_id=env.tm_subs["TM1"].id,
                    to_warehouse_id=env.transit_sub.id, dest_warehouse_id=env.nm_subs["NM1"].id)
    assert post(env, send).posted
    client = client_as(env.viewer)

    def totals(**params):
        period = _period_of(client, env.chai.code, **params)
        return period["in_value"], period["out_value"], period["closing_value"]

    assert totals(site_id=env.tm.id) == (D(2000), D(800), D(1200))
    assert totals() == (D(2000), D(0), D(2000))
    assert cancel(env, send).posted
    assert totals(site_id=env.tm.id) == totals() == (D(2000), D(0), D(2000))
