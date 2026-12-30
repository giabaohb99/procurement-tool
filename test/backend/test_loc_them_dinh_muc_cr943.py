"""duoc-CR-943: lọc định mức theo vật tư, quy cách thùng, thời hạn, khoảng ngày hiệu lực; tệp Excel theo cùng bộ lọc."""
from datetime import date, timedelta

import pytest

from app.core.vn_time import vn_today
from app.modules.bom.model import Bom
from san_pham_p1_factory_cr809 import add_product
from san_pham_p4_api_cr814 import (RAW, add_units, bom_client, client_as, data, fk_db, line, make_bom)  # noqa: F401
from test_quyen_theo_tab_san_pham_cr927 import ALL, _login


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    u = add_units(db)
    a = add_product(db, "NL-A", stock_unit_id=u.kg.id, unit="Kg", item_role=1)
    b = add_product(db, "NL-B", stock_unit_id=u.kg.id, unit="Kg", item_role=1)
    fin = add_product(db, "TP-A", stock_unit_id=u.chai.id, unit="Chai", item_role=4)
    one = make_bom(db, fin, [line(a, "1", u.kg, RAW)], base_unit=u.chai, activate=False)
    two = make_bom(db, fin, [line(b, "1", u.kg, RAW)], base_unit=u.chai, activate=False)
    return db, bom_client(world, client_as), fin, a, one.id, two.id


def ids(res) -> set[int]:
    return {i["id"] for i in data(res)["items"]}


def set_fields(db, bom_id: int, **fields):
    db.query(Bom).filter(Bom.id == bom_id).update(fields)
    db.commit()


def test_component_filter(api):
    db, c, fin, a, one, two = api
    assert ids(c.get("/api/boms", params={"product_id": fin.id, "component_id": a.id})) == {one}
    assert ids(c.get("/api/boms", params={"component_id": a.id})) == {one}
    assert c.get("/api/boms", params={"component_id": 0}).status_code == 422


def test_component_filter_never_reveals_hidden_lines(api, world, client_as):  # noqa: F811
    """Người không xem được nguyên liệu lọc theo mã nguyên liệu thì không ra bản nào, kể cả trong một mã."""
    db, _, fin, a, one, two = api
    c = _login(world, client_as, "a2", bom=ALL, product=("read",), bom_where_used=("read",))
    assert ids(c.get("/api/boms", params={"product_id": fin.id})) == {one, two}
    assert ids(c.get("/api/boms", params={"product_id": fin.id, "component_id": a.id})) == set()


def test_component_filter_over_all_products_needs_where_used(api, world, client_as):  # noqa: F811
    db, _, fin, a, one, two = api
    c = _login(world, client_as, "a2", bom=ALL, product=("read",))
    for url in ("/api/boms", "/api/boms/export"):
        assert c.get(url, params={"component_id": a.id}).status_code == 403
        assert c.get(url, params={"component_id": a.id, "product_id": fin.id}).status_code == 200


def test_carton_filter(api):
    db, c, fin, a, one, two = api
    set_fields(db, one, carton_qty=20)
    set_fields(db, two, carton_qty=200)
    assert ids(c.get("/api/boms", params={"carton_qty": 20})) == {one}


@pytest.mark.parametrize("start, end, expected", [
    (None, None, {"current", "no_end"}),
    (None, 0, {"current", "expiring"}),               # ngày cuối vẫn còn hạn
    (None, 30, {"current", "expiring"}),
    (None, 31, {"current"}),
    (None, -1, {"expired"}),
    (1, None, {"upcoming", "no_end"}),
    (1, 10, {"upcoming"}),
    (0, None, {"current", "no_end"}),
])
def test_validity_filter(api, start, end, expected):
    db, c, fin, a, one, two = api
    today = vn_today()
    day = lambda n: None if n is None else today + timedelta(days=n)   # noqa: E731
    set_fields(db, one, valid_from=day(start), valid_to=day(end))
    got = {v for v in ("current", "expiring", "expired", "upcoming", "no_end") if one in ids(c.get("/api/boms", params={"validity": v}))}
    assert got == expected
    assert c.get("/api/boms", params={"validity": "x"}).status_code == 422


def test_validity_range_keeps_boms_usable_on_any_day_of_it(api):
    db, c, fin, a, one, two = api
    set_fields(db, one, valid_from=date(2026, 1, 10), valid_to=date(2026, 1, 20))
    set_fields(db, two, valid_from=date(2026, 1, 21), valid_to=None)
    span = lambda f, t: ids(c.get("/api/boms", params={"valid_from": f, "valid_to": t}))   # noqa: E731
    assert span("2026-01-20", "2026-01-20") == {one}
    assert span("2026-01-20", "2026-01-21") == {one, two}
    assert span("2026-02-01", "2026-03-01") == {two}
    assert span("2025-01-01", "2026-01-09") == set()
    assert c.get("/api/boms", params={"valid_from": "2026-02-01", "valid_to": "2026-01-01"}).status_code == 422
