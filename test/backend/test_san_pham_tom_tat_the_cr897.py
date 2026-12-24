"""Số tóm tắt trên các thẻ của trang mã (duoc-CR-897): `GET /api/products/{pid}/section-summary`.

Canh ba điều: số bằng `total` của danh sách khi mở thẻ, thiếu quyền là `null` chứ không phải 0, và chỉ đếm nên không ghi dấu xem công thức.
"""
import pytest

from app.modules.attachment.model import FileLink
from app.modules.audit.model import AuditLog
from app.modules.product_supplier_code.model import ProductSupplierCode
from app.modules.purchase_history.model import PurchaseHistory
from san_pham_p4_api_cr814 import add_processor, bom_client, client_as, data, fk_db, make_bom, no_sync  # noqa: F401
from san_pham_p4_factory_cr814 import CONTAINER, RAW, USER, add_units, line, make_products
from san_pham_p5_api_cr815 import selects_during

READ = (("product", ("read",)),)


@pytest.fixture
def product(fk_db):  # noqa: F811
    """HH9036 có hai bản (một hiệu lực, một nháp); CHT9001 nằm trong bản hiệu lực; hai cặp mã, ba lần mua, hai tệp."""
    db = fk_db
    u = add_units(db)
    p = make_products(db, u)
    lines = [line(p.cht, "1", u.cai, CONTAINER), line(p.nlt1, "0.5", u.kg, RAW)]
    make_bom(db, p.hh, lines, base_unit=u.chai)
    make_bom(db, p.hh, lines, base_unit=u.chai, activate=False)
    ncc = add_processor(db, "NCC9001")
    db.add_all([ProductSupplierCode(product_id=p.cht.id, supplier_id=ncc.id, supplier_item_code="A-1", status=1, created_by=USER),
                ProductSupplierCode(product_id=p.cht.id, supplier_id=ncc.id, supplier_item_code="A-2", status=2, created_by=USER)])
    db.add_all([PurchaseHistory(product_code=p.cht.code, po_code=f"PO-{i}") for i in range(3)])
    db.add_all([FileLink(file_id=1, entity="product_artwork", entity_id=p.cht.id),
                FileLink(file_id=2, entity="product_certificate", entity_id=p.cht.id),
                FileLink(file_id=3, entity="purchase_order", entity_id=p.cht.id)])
    db.commit()
    return p


def _summary(c, product_id):
    return data(c.get(f"/api/products/{product_id}/section-summary"))


def test_counts_match_the_lists_shown_when_a_section_is_opened(fk_db, world, client_as, product):  # noqa: F811
    c = bom_client(world, client_as, ("read",))
    hh, cht = _summary(c, product.hh.id), _summary(c, product.cht.id)
    assert hh["boms"] == {"total": 2, "active": 1} and hh["where_used"] == 0
    assert hh["boms"]["total"] == data(c.get("/api/boms", params={"product_id": product.hh.id}))["total"]
    assert cht == {"boms": {"total": 0, "active": 0}, "where_used": 1, "purchases": 3,
                   "supplier_codes": {"total": 2, "pending": 1}, "files": 2}
    assert cht["where_used"] == data(c.get("/api/boms/where-used", params={"component_id": product.cht.id}))["total"]
    assert cht["supplier_codes"]["total"] == data(c.get("/api/product-supplier-codes", params={"product_id": product.cht.id}))["total"]


def test_reading_the_summary_is_not_logged_as_a_formula_view(fk_db, world, client_as, product):  # noqa: F811
    c = bom_client(world, client_as, ("read",))
    before = fk_db.query(AuditLog).filter(AuditLog.action == "formula_view").count()
    _summary(c, product.hh.id)
    _summary(c, product.nlt1.id)
    assert fk_db.query(AuditLog).filter(AuditLog.action == "formula_view").count() == before


def test_missing_permission_is_null_not_zero(fk_db, world, client_as, product):  # noqa: F811
    c = bom_client(world, client_as, (), extra=READ)
    got = _summary(c, product.cht.id)
    assert got["boms"] is None and got["where_used"] is None and got["supplier_codes"] is None
    assert got["purchases"] == 3 and got["files"] == 2


def test_supplier_reader_sees_pairs_but_no_bom_numbers(fk_db, world, client_as, product):  # noqa: F811
    c = bom_client(world, client_as, (), extra=(*READ, ("supplier", ("read",))))
    got = _summary(c, product.cht.id)
    assert got["supplier_codes"] == {"total": 2, "pending": 1} and got["boms"] is None


def test_unknown_product_is_404_and_no_product_read_is_403(fk_db, world, client_as, product):  # noqa: F811
    c = bom_client(world, client_as, ("read",))
    assert c.get("/api/products/999999/section-summary").status_code == 404
    other = bom_client(world, client_as, ("read",), key="b1", extra=())
    assert other.get(f"/api/products/{product.hh.id}/section-summary").status_code == 403


def test_query_count_does_not_grow_with_rows(fk_db, world, client_as, product):  # noqa: F811
    c = bom_client(world, client_as, ("read",))
    _summary(c, product.hh.id)
    _, few = selects_during(fk_db, lambda: _summary(c, product.nap.id))
    _, many = selects_during(fk_db, lambda: _summary(c, product.cht.id))
    assert few == many


def test_search_inside_one_product_matches_the_middle_of_the_code_and_the_place(fk_db, world, client_as, product):  # noqa: F811
    """Mọi bản của một mã cùng phần đầu, nên trong một mã `q` tìm giữa chuỗi; ngoài mã thì vẫn tìm đầu chuỗi như cũ."""
    from app.modules.bom.model import Bom
    c = bom_client(world, client_as, ("read",))
    first, second = fk_db.query(Bom).filter(Bom.product_id == product.hh.id).order_by(Bom.version_no).all()
    place = add_processor(fk_db, "NCC9002")
    place.name = "Xưởng Bình Tân"
    first.processor_id = place.id
    fk_db.commit()

    def codes(**params):
        return [b["code"] for b in data(c.get("/api/boms", params=params))["items"]]

    assert codes(product_id=product.hh.id, q=second.code[-2:]) == [second.code]
    assert codes(product_id=product.hh.id, q="Bình") == [first.code]
    assert codes(product_id=product.hh.id, q="%") == []
    assert codes(product_id=product.cht.id, q="Bình") == []
    assert codes(q="Bình") == [] and codes(q=second.code[-3:]) == []
