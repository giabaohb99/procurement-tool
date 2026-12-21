"""bao-CR-810 (soát dev 21/12, A1 duyệt): tồn trước / tồn sau của phiếu kho ĐÃ vào sổ, tính lại từ sổ kho.

Popup dòng của phiếu đã xác nhận ghi *Không lưu trên phiếu* vì xem trước chỉ chạy cho phiếu nháp. Nay máy chủ cộng dồn
`tab_stock_ledger` theo khóa dòng tồn, xếp theo thứ tự vào sổ (`posted_at` rồi `id`), một truy vấn cho cả phiếu
(`stock/posted_stock.py`, `GET /api/stock/docs/{id}/posted-stock`).
"""
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401
from kho_factory import build_stock_env, cancel, days_ago, issue, make_doc, post, receipt
from nhan_hang_factory import grant, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _numbers(env, doc) -> list[tuple[D, D, D]]:
    from app.modules.stock.posted_stock import posted_stock_lines

    return [(row["qty_before"], row["qty_change"], row["qty_after"]) for row in posted_stock_lines(env.db, env.db.merge(doc))]


def test_phieu_nhap_roi_phieu_xuat_ra_ton_truoc_sau_dung(env):
    first = receipt(env, 10, 5, doc_date=days_ago(3))
    out, result = issue(env, 4)
    assert result.posted
    assert _numbers(env, first) == [(D(0), D(10), D(10))]
    assert _numbers(env, out) == [(D(10), D(-4), D(6))]


def test_hai_dong_cung_dong_ton_trong_mot_phieu_noi_tiep_nhau(env):
    receipt(env, 10, 5, doc_date=days_ago(3))
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "3"}, {"qty": "2"}])
    assert post(env, doc).posted
    assert _numbers(env, doc) == [(D(10), D(-3), D(7)), (D(7), D(-2), D(5))]


def test_phieu_ghi_lui_ngay_tinh_theo_thu_tu_vao_so_khong_theo_ngay_phieu(env):
    """Phiếu B ghi lùi ngày (ngày phiếu trước phiếu A) nhưng vào sổ sau A: tồn trước của B đã trừ phần A xuất."""
    receipt(env, 10, 5, doc_date=days_ago(10))
    doc_a, result_a = issue(env, 3)
    assert result_a.posted
    doc_b, result_b = issue(env, 2, doc_date=days_ago(5))
    assert result_b.posted, [i.message for i in result_b.errors]
    assert _numbers(env, doc_a) == [(D(10), D(-3), D(7))]
    assert _numbers(env, doc_b) == [(D(7), D(-2), D(5))]


def test_dong_ton_khac_nhau_khong_cong_lan(env):
    """Khác thương hiệu là khác dòng tồn: số của dòng này không lẫn số của dòng kia."""
    receipt(env, 10, 5, doc_date=days_ago(3))
    receipt(env, 4, 5, doc_date=days_ago(3), line={"brand_id": env.aba.id})
    out, result = issue(env, 1, line={"brand_id": env.aba.id})
    assert result.posted
    assert _numbers(env, out) == [(D(4), D(-1), D(3))]


def test_phieu_da_huy_giu_so_luc_xac_nhan(env):
    receipt(env, 10, 5, doc_date=days_ago(3))
    out, _ = issue(env, 4)
    assert cancel(env, out).posted
    #  Phiếu hủy là phiếu khác: số của phiếu gốc vẫn là số lúc xác nhận.
    assert _numbers(env, out) == [(D(10), D(-4), D(6))]


def test_phieu_nhap_rong(env):
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}])
    assert _numbers(env, doc) == []


def test_duong_api_che_theo_quyen_xem_ton_va_bao_phieu_da_huy(env, client_as):  # noqa: F811
    receipt(env, 10, 5, doc_date=days_ago(3))
    out, _ = issue(env, 4)
    assert cancel(env, out).posted

    viewer = make_user(env, "xem_phieu_va_ton")
    grant(env, viewer, "stock_doc", "all", ("read",))
    grant(env, viewer, "stock", "all", ("read",))
    res = client_as(viewer).get(f"/api/stock/docs/{out.id}/posted-stock")
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["cancelled"] is True
    (row,) = data["lines"]
    assert (D(str(row["qty_before"])), D(str(row["qty_after"]))) == (D(10), D(6))

    blind = make_user(env, "xem_phieu_khong_xem_ton")
    grant(env, blind, "stock_doc", "all", ("read",))
    res = client_as(blind).get(f"/api/stock/docs/{out.id}/posted-stock")
    assert res.status_code == 200, res.text
    (row,) = res.json()["data"]["lines"]
    assert row["qty_before"] is None and row["qty_after"] is None and row["qty_change"] is None
