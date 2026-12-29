"""duoc-CR-921 — sửa thẳng dòng của định mức đang hiệu lực khi không còn đơn hàng sản xuất chưa đóng nào dùng tới."""
from datetime import date, datetime

import pytest

from app.core.production_codes import ProductionOrderStatus as St
from app.modules.company.model import Company
from app.modules.production.model import ProductionOrder, ProductionOrderLine
from san_pham_p4_api_cr814 import (BOM_ALL, CONTAINER, INTERMEDIATE, add_processor, bom_client, build_sample, client_as, data,  # noqa: F401
                                   detail_msg, fk_db, line, make_bom)


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    return fk_db, bom_client(world, client_as), build_sample(fk_db)


def _add_order(db, product, *, status=St.NOT_SENT, closed_at=None, is_deleted=False) -> ProductionOrder:
    company = db.query(Company).first()
    order = ProductionOrder(company_id=company.id, processor_id=add_processor(db, f"DH{db.query(ProductionOrder).count()}").id,
                            order_date=date.today(), status=int(status), closed_at=closed_at, is_deleted=is_deleted)
    db.add(order)
    db.flush()
    db.add(ProductionOrderLine(order_id=order.id, line_no=1, product_id=product.id, product_code=product.code))
    db.commit()
    return order


def _items(detail) -> list[dict]:
    keys = ("id", "line_no", "line_role", "component_id", "qty", "qty_basis", "unit_id", "supplied_by")
    return [{k: ln[k] for k in keys} for ln in detail["lines"]]


def _save(c, bom_id, items):
    return c.put(f"/api/boms/{bom_id}/lines", json={"items": items})


def _changed(c, bom_id) -> list[dict]:
    items = _items(data(c.get(f"/api/boms/{bom_id}")))
    items[0]["qty"] = "7"
    return items


def test_active_lines_can_be_edited_when_nothing_is_in_production(api):
    _db, c, s = api
    detail = data(c.get(f"/api/boms/{s.hh.id}"))
    assert detail["status"] == 3 and detail["in_production"] is False
    saved = data(_save(c, s.hh.id, _changed(c, s.hh.id)))
    assert saved["changes"] == {"added": 0, "updated": 1, "removed": 0}
    assert saved["status"] == 3 and float(saved["lines"][0]["qty"]) == 7


def test_open_order_locks_the_finished_product_and_its_ingredients(api):
    db, c, s = api
    _add_order(db, s.p.hh)
    for bom in (s.hh, s.btpr):                                    # BTPR9001 là ruột của HH9036
        assert data(c.get(f"/api/boms/{bom.id}"))["in_production"] is True
        res = _save(c, bom.id, _changed(c, bom.id))
        assert res.status_code == 400 and "bản thay" in detail_msg(res)


def test_order_of_the_ingredient_does_not_lock_the_finished_product(api):
    db, c, s = api
    _add_order(db, s.p.btpr)
    assert data(c.get(f"/api/boms/{s.hh.id}"))["in_production"] is False
    assert data(c.get(f"/api/boms/{s.btpr.id}"))["in_production"] is True


@pytest.mark.parametrize("over", [{"status": St.COMPLETED}, {"status": St.CANCELLED}, {"closed_at": datetime(2026, 12, 1)}, {"is_deleted": True}])
def test_closed_or_deleted_orders_do_not_lock(api, over):
    db, c, s = api
    _add_order(db, s.p.hh, **over)
    assert data(c.get(f"/api/boms/{s.hh.id}"))["in_production"] is False
    assert _save(c, s.hh.id, _changed(c, s.hh.id)).status_code == 200


def test_parent_pinned_to_another_version_does_not_count(api):
    """Thành phẩm ghim hẳn một bản khác của ruột thì đơn của nó không khóa bản này."""
    db, c, s = api
    u, p = s.u, s.p
    other = make_bom(db, p.nlt1, [line(p.nap, "1", u.cai)], base_unit=u.kg)
    pinned = make_bom(db, p.nlt1, [line(p.nap, "2", u.cai)], base_unit=u.kg, processor=add_processor(db, "GHIM"))
    make_bom(db, p.thc, [line(p.nlt1, "1", u.kg, INTERMEDIATE, component_bom_id=pinned.id)], base_unit=u.cai)
    _add_order(db, p.thc)
    assert data(c.get(f"/api/boms/{pinned.id}"))["in_production"] is True
    assert data(c.get(f"/api/boms/{other.id}"))["in_production"] is False


def test_active_edit_needs_approve_and_at_least_one_line(api, world, client_as):  # noqa: F811
    _db, c, s = api
    items = _changed(c, s.hh.id)
    empty = _save(c, s.hh.id, [])
    assert empty.status_code == 400 and "ít nhất một dòng" in detail_msg(empty)
    writer = bom_client(world, client_as, actions=("read", "write"), key="b1")
    assert _save(writer, s.hh.id, items).status_code == 403


def test_retired_version_stays_locked(api):
    _db, c, s = api
    items = _changed(c, s.hh.id)
    data(c.post(f"/api/boms/{s.hh.id}/retire", json={"note": "Ngưng"}))
    assert data(c.get(f"/api/boms/{s.hh.id}"))["in_production"] is False
    assert _save(c, s.hh.id, items).status_code == 400
