"""Rà khối *Tiền trong kỳ* ở chi tiết mã (bao-CR-810, biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 15).

Dựng lại ca NAP0070 trên dev: nhập 500 giá 950, nhập 450 giá 950, hủy phiếu 500. Tài liệu 01 (quyết định về phiếu hủy): báo cáo
xuất nhập tồn trừ ngược đúng cột của phiếu gốc, nên trong kỳ chỉ nhập 450 (427.500), không xuất.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import cancel, issue, receipt
from test_bao_cao_kho_cum_d_cr810 import _report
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


@pytest.mark.xfail(strict=True, reason="Chưa sửa: Tiền trong kỳ xếp nhập / xuất theo dấu tiền, không xét phiếu hủy")
def test_tien_trong_ky_huy_phieu_nhap_tru_vao_nhap(env, client_as):  # noqa: F811
    _received_twice_first_cancelled(env)
    period = _period(env, client_as, _viewer(env, "ke_toan_huy_nhap"))
    assert period["closing_value"] == D(427500)
    assert (period["in_value"], period["out_value"]) == (D(427500), D(0))


@pytest.mark.xfail(strict=True, reason="Chưa sửa: Tiền trong kỳ xếp nhập / xuất theo dấu tiền, không xét phiếu hủy")
def test_tien_trong_ky_huy_phieu_xuat_tru_vao_xuat(env, client_as):  # noqa: F811
    receipt(env, 100, cost=1000)
    doc, result = issue(env, 40)
    assert result.posted
    assert cancel(env, doc).posted
    period = _period(env, client_as, _viewer(env, "ke_toan_huy_xuat"))
    assert period["closing_value"] == D(100000)
    assert (period["in_value"], period["out_value"]) == (D(100000), D(0))
