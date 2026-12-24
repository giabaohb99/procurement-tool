"""Bộ lọc, xếp cột và ô chọn của bảng Lịch sử mua hàng (duoc-CR-897)."""
import pytest

from app.modules.purchase_history.model import PurchaseHistory
from san_pham_p4_api_cr814 import client_as, data, fk_db  # noqa: F401

FULL = (("product", ("read",)), ("supplier", ("read",)))
NO_SUPPLIER = (("product", ("read",)),)
URL = "/api/products/SP1/purchase-history"


@pytest.fixture
def history(fk_db):  # noqa: F811
    """SP1 có bốn lần mua (hai nhà cung cấp, một công ty mang hai id, một dòng thiếu ngày); SP2 một lần."""
    rows = [("SP1", "A", "Nhà A", "2025-01-10", 300, 1, "DEGO", "legacy", ""), ("SP1", "B", "Nhà B", "2025-06-01", 100, 15, "DEGO", "system", "PO-2"),
            ("SP1", "A", "Nhà A", "2026-02-01", 200, 2, "IDA", "system", "PO-3"), ("SP1", "A", "Nhà A", "", 50, 2, "IDA", "system", "PO-4"),
            ("SP2", "A", "Nhà A", "2026-03-01", 10, 1, "DEGO", "system", "PO-5")]
    fk_db.add_all([PurchaseHistory(product_code=p, product_name=f"Tên {p}", supplier_code=s, supplier_name=n, order_date=d, price=g,
                                   company_id=c, company_name=cn, source=src, po_code=po) for p, s, n, d, g, c, cn, src, po in rows])
    fk_db.commit()


def _client(world, client_as, grants):  # noqa: F811
    for entity, actions in grants:
        world.grant("a1", entity, "all", actions=actions)
    return client_as(world.actor("a1"))


def _prices(c, url=URL, **params):
    body = data(c.get(url, params=params))
    prices = [int(r["price"]) for r in body["items"]]
    assert body["total"] == len(prices)
    return prices


def test_each_filter_narrows_the_list(world, client_as, history):  # noqa: F811
    c = _client(world, client_as, FULL)
    assert _prices(c) == [200, 100, 300, 50]
    assert _prices(c, date_from="2025-06-01") == [200, 100]
    assert _prices(c, date_to="2025-06-01") == [100, 300]          # dòng thiếu ngày không lọt vào
    assert _prices(c, partner_code="B") == [100]
    assert _prices(c, company_name="DEGO") == [100, 300]            # hai id cùng tên là một công ty
    assert _prices(c, source="legacy") == [300]
    assert _prices(c, partner_code="A", company_name="IDA", date_from="2026-01-01") == [200]


def test_sorting_covers_every_column_and_keeps_blanks_last(world, client_as, history):  # noqa: F811
    c = _client(world, client_as, FULL)
    assert _prices(c, sort_by="price", sort_dir="asc") == [50, 100, 200, 300]
    assert _prices(c, sort_by="order_date", sort_dir="asc") == [300, 100, 200, 50]
    assert _prices(c, sort_by="partner", sort_dir="desc")[0] == 100
    for key in ("po_code", "unit", "qty_order", "vat", "amount", "company_name", "khoa_la"):
        assert len(_prices(c, sort_by=key, sort_dir="asc")) == 4


def test_bad_input_is_rejected(world, client_as, history):  # noqa: F811
    c = _client(world, client_as, FULL)
    for params in ({"date_from": "2026-01-02", "date_to": "2026-01-01"}, {"date_from": "hôm qua"}, {"source": "x"}, {"sort_dir": "x"}):
        assert c.get(URL, params=params).status_code == 422


def test_viewer_without_supplier_permission_cannot_probe_suppliers(world, client_as, history):  # noqa: F811
    c = _client(world, client_as, NO_SUPPLIER)
    default = _prices(c)
    assert _prices(c, partner_code="B") == default and _prices(c, partner_code="KHONG-CO") == default
    assert _prices(c, sort_by="partner", sort_dir="asc") == default
    options = data(c.get(f"{URL}/filters"))
    assert options["partners"] == [] and [o["value"] for o in options["companies"]] == ["DEGO", "IDA"]
    assert c.get("/api/suppliers/A/purchase-history/filters").status_code == 403


def test_options_hold_only_values_present_in_this_history(world, client_as, history):  # noqa: F811
    c = _client(world, client_as, FULL)
    assert data(c.get(f"{URL}/filters")) == {
        "partners": [{"value": "A", "label": "Nhà A", "count": 3}, {"value": "B", "label": "Nhà B", "count": 1}],
        "companies": [{"value": "DEGO", "label": "DEGO", "count": 2}, {"value": "IDA", "label": "IDA", "count": 2}]}
    by_supplier = data(c.get("/api/suppliers/A/purchase-history/filters"))
    assert [(o["value"], o["count"]) for o in by_supplier["partners"]] == [("SP1", 3), ("SP2", 1)]
    assert _prices(c, "/api/suppliers/A/purchase-history", partner_code="SP2") == [10]
