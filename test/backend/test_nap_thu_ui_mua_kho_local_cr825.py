"""Bài kiểm bảng dữ liệu của bộ nạp thử lịch sử mua hàng và tồn kho (duoc-CR-825): khóa duy nhất, ngày hợp lệ, đủ tình huống cần thấy.

Chỉ kiểm dữ liệu khai trong script (không đụng DB): việc ghi thật đi qua API nghiệp vụ và đã chạy thử trên MySQL local.
"""
from datetime import date

from scripts.nap_thu_ui_mua_kho_local_cr825_chung import RECEIVE_SITE, SITES
from scripts.nap_thu_ui_mua_kho_local_cr825_don_mua_du_lieu import CASES, PRODUCT_NAME
from scripts.nap_thu_ui_mua_kho_local_cr825_kho_phieu_du_lieu import DOCS, LOTS

TODAY = date(2026, 12, 15)


def test_case_keys_unique_and_product_known():
    keys = [c["key"] for c in CASES]
    assert len(keys) == len(set(keys))
    assert all(c["product"] in PRODUCT_NAME for c in CASES)


def test_receipts_not_in_future_and_not_before_order():
    for case in CASES:
        order = date.fromisoformat(case["date"])
        assert order <= TODAY
        for day, qty in case["receipts"]:
            assert order <= date.fromisoformat(day) <= TODAY, case["key"]
            assert qty > 0


def test_receipt_total_not_over_order_and_cancelled_have_none():
    for case in CASES:
        got = sum(q for _, q in case["receipts"])
        assert got <= case["qty"], case["key"]
        assert bool(case.get("cancel")) == (got == 0), case["key"]


def test_covers_needed_situations():
    partial = [c for c in CASES if 0 < sum(q for _, q in c["receipts"]) < c["qty"]]
    old = [c for c in CASES if c["date"] < "2025-12-15"]
    suppliers = {c["supplier"] for c in CASES}
    assert partial and old and any(c.get("cancel") for c in CASES)
    assert len(suppliers) >= 5 and {c["company"] for c in CASES} == {1, 2}
    assert any(c.get("factor") for c in CASES)


def test_price_moves_for_tp1():
    prices = [c["price"] for c in sorted(CASES, key=lambda c: c["date"]) if c["product"] == "TP1" and c["unit"] == "Chai"]
    assert len(set(prices)) >= 6


def test_doc_keys_unique_and_conditions_cover_all():
    assert len({d["key"] for d in DOCS}) == len(DOCS)
    conds = {line[2] for d in DOCS for line in d["lines"]}
    assert conds == {1, 2, 3, 4}
    lot_keys = {k for k, *_ in LOTS}
    assert {line[3] for d in DOCS for line in d["lines"] if len(line) > 3} <= lot_keys


def test_sites_and_receive_site_consistent():
    codes = {s[0] for s in SITES}
    assert set(RECEIVE_SITE.values()) <= codes
    assert all(c.isalnum() for c in codes)      # luật mã kho: chữ không dấu và số, không gạch
