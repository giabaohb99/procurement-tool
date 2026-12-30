"""duoc-CR-824 đợt 2a: BE-5 (bốn lọc nâng cao của danh sách định mức B05) và BE-8 (tên nơi làm, đơn vị ở tra ngược B06)."""
from datetime import datetime

import pytest
from sqlalchemy import event

from app.core import bom_codes as bc
from app.modules.bom.content_access import FULL_ACCESS
from app.modules.bom.model import Bom
from app.modules.bom.where_used_service import where_used
from san_pham_p1_factory_cr809 import add_product
from san_pham_p4_api_cr814 import (INTERMEDIATE, RAW, add_processor, add_units, bom_client, client_as, data, fk_db, line,  # noqa: F401
                                   make_bom)

PROCESSOR_LO = bc.BomSupplier.PROCESSOR


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    u = add_units(db)
    comp = add_product(db, "NL-A", stock_unit_id=u.kg.id, unit="Kg", item_role=1)
    fin = add_product(db, "TP-A", stock_unit_id=u.chai.id, unit="Chai", item_role=4)
    mid = add_product(db, "BTP-A", stock_unit_id=u.kg.id, unit="Kg", item_role=3)
    proc = add_processor(db, "NGC1")
    full = make_bom(db, fin, [line(comp, "1", u.kg, RAW)], base_unit=u.chai, processor=proc)
    unnamed = make_bom(db, mid, [line(comp, "1", u.kg, RAW), line(None, "1", u.kg, INTERMEDIATE, component_text="Ruột chưa mã")],
                       base_unit=u.kg, activate=False)
    return db, bom_client(world, client_as), SimpleNs(full=full, unnamed=unnamed, comp=comp, fin=fin, mid=mid, proc=proc, u=u)


class SimpleNs:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def ids(res) -> set[int]:
    return {i["id"] for i in data(res)["items"]}


def test_item_role_filter(api):
    db, c, s = api
    assert ids(c.get("/api/boms", params={"item_role": 4})) == {s.full.id}
    assert ids(c.get("/api/boms", params={"item_role": 3})) == {s.unnamed.id}
    assert data(c.get("/api/boms", params={"item_role": 2}))["total"] == 0
    assert c.get("/api/boms", params={"item_role": 9}).status_code == 422


def test_unnamed_lines_filter_true_false(api):
    db, c, s = api
    assert ids(c.get("/api/boms", params={"has_unnamed_lines": True})) == {s.unnamed.id}
    assert ids(c.get("/api/boms", params={"has_unnamed_lines": False})) == {s.full.id}
    assert ids(c.get("/api/boms")) == {s.full.id, s.unnamed.id}          # không gửi: như cũ


def test_unnamed_filter_ignores_processor_supplied_lines(api):
    db, c, s = api
    fin2 = add_product(db, "TP-B", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4)
    only_proc = make_bom(db, fin2, [line(None, "1", s.u.kg, RAW, by=PROCESSOR_LO, component_text="Nơi gia công lo")],
                         base_unit=s.u.chai, activate=False)
    assert only_proc.id not in ids(c.get("/api/boms", params={"has_unnamed_lines": True}))


def test_revision_filter(api):
    db, c, s = api
    rev = data(c.post(f"/api/boms/{s.full.id}/revise"))
    assert ids(c.get("/api/boms", params={"is_revision": True})) == {rev["id"]}
    assert ids(c.get("/api/boms", params={"is_revision": False})) == {s.full.id, s.unnamed.id}


def test_updated_range_inclusive_and_inverted_is_422(api):
    db, c, s = api
    db.query(Bom).filter(Bom.id == s.full.id).update({"updated_at": datetime(2026, 3, 10, 23, 59, 30)})
    db.query(Bom).filter(Bom.id == s.unnamed.id).update({"updated_at": datetime(2026, 3, 11, 0, 0, 0)})
    db.commit()
    assert ids(c.get("/api/boms", params={"updated_from": "2026-03-10", "updated_to": "2026-03-10"})) == {s.full.id}
    assert ids(c.get("/api/boms", params={"updated_from": "2026-03-11"})) == {s.unnamed.id}
    assert ids(c.get("/api/boms", params={"updated_to": "2026-03-10"})) == {s.full.id}
    assert c.get("/api/boms", params={"updated_from": "2026-03-12", "updated_to": "2026-03-10"}).status_code == 422
    assert c.get("/api/boms", params={"updated_from": "abc"}).status_code == 422


def test_filters_combine_with_old_filters_and_keep_old_keys(api):
    db, c, s = api
    got = data(c.get("/api/boms", params={"item_role": 4, "status": [3], "processor_id": s.proc.id}))
    assert [i["id"] for i in got["items"]] == [s.full.id] and got["total"] == 1
    assert {"line_count", "unnamed_line_count", "processor_name", "updated_at"} <= set(got["items"][0])


def selects(db, fn) -> int:
    seen: list[str] = []
    eng = db.get_bind()
    hook = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
    event.listen(eng, "before_cursor_execute", hook)
    try:
        fn()
    finally:
        event.remove(eng, "before_cursor_execute", hook)
    return len([x for x in seen if x.lstrip().upper().startswith("SELECT")])


def test_new_filters_do_not_add_queries(api):
    db, c, s = api
    plain = min(selects(db, lambda: c.get("/api/boms")) for _ in range(2))
    full = min(selects(db, lambda: c.get("/api/boms", params={"item_role": 4, "has_unnamed_lines": False, "is_revision": False,
                                                          "updated_from": "2020-01-01", "updated_to": "2099-01-01"})) for _ in range(2))
    assert full == plain


def test_where_used_has_processor_and_unit_names_fixed_queries(api):
    db, c, s = api
    got = data(c.get("/api/boms/where-used", params={"component_id": s.comp.id}))
    row = next(i for i in got["items"] if i["bom_id"] == s.full.id)
    assert row["processor_name"] == s.proc.name and row["unit_name"] == "Kg"
    shared = data(c.get("/api/boms/where-used", params={"component_id": s.comp.id, "status": [1]}))["items"][0]
    assert shared["processor_name"] == "" and shared["unit_name"] == "Kg"          # nơi làm dùng chung: chuỗi rỗng
    assert {"bom_id", "bom_code", "line_role_label", "qty", "unit_id"} <= set(row)    # khóa cũ còn đủ
    #  Đếm riêng lớp dịch vụ: đường API còn ghi dấu *xem công thức* theo từng bản (không thuộc BE-8).
    call = lambda: where_used(db, s.comp.id, statuses=[1, 3], access=FULL_ACCESS)   # noqa: E731
    few = min(selects(db, call) for _ in range(2))
    for i in range(6):
        extra = add_product(db, f"TPX{i}", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4)
        make_bom(db, extra, [line(s.comp, "2", s.u.kg, RAW)], base_unit=s.u.chai, processor=s.proc)
    many = min(selects(db, call) for _ in range(2))
    assert len(call()["items"]) >= 7
    assert many == few
