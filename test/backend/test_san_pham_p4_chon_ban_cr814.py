"""duoc-CR-814 — chọn bản định mức (C23): bốn bước mục 6.6, hai chế độ `exact` / `card`, ghim, bản thuế, một truy vấn."""
import pytest
from sqlalchemy import event

from app.modules.bom import lifecycle_service as ls
from app.modules.bom.pick import pick_bom, pick_boms
from app.modules.company.model import Company
from san_pham_p4_factory_cr814 import (CONTAINER, RAW, USER, add_processor, add_units, fk_db, line, make_bom, make_products)  # noqa: F401
from san_pham_p1_factory_cr809 import add_product


def _world(db):
    """HH9036 làm ở A (`_01`, rồi `_03` thay `_01`) và B (`_02`); C không có bản."""
    u = add_units(db)
    p = make_products(db, u)
    a, b, c = add_processor(db, "A"), add_processor(db, "B"), add_processor(db, "C")
    lines = [line(p.cht, "1", u.cai, CONTAINER)]
    v1 = make_bom(db, p.hh, lines, processor=a, carton=20, base_unit=u.chai)
    v2 = make_bom(db, p.hh, lines, processor=b, carton=24, base_unit=u.chai)
    v3 = ls.revise_bom(db, v1.id, USER).bom
    ls.activate_bom(db, v3.id, USER)
    ls.set_default_bom(db, v3.id, USER)
    ls.retire_bom(db, v1.id, "đã có bản thay", USER)
    return u, p, a, b, c, v1, v2, v3


def test_exact_by_processor_and_no_guess(fk_db):
    u, p, a, b, c, v1, v2, v3 = _world(fk_db)
    assert pick_bom(fk_db, p.hh.id, a.id).bom_id == v3.id
    assert pick_bom(fk_db, p.hh.id, b.id).bom_id == v2.id
    miss = pick_bom(fk_db, p.hh.id, c.id)
    assert miss.bom_id is None and miss.reason and not miss.candidates         # không đoán
    assert pick_bom(fk_db, p.hh.id, None).bom_id is None                          # nơi làm trống = dùng chung, mã này không có


def test_pin_follows_replacement_chain_and_reports_break(fk_db):
    u, p, a, b, c, v1, v2, v3 = _world(fk_db)
    assert pick_bom(fk_db, p.hh.id, b.id, pin=v1.id).bom_id == v3.id             # `_01` đã hết hiệu lực, đi theo chuỗi tới `_03`
    ls.retire_bom(fk_db, v3.id, "ngưng", USER)
    broken = pick_bom(fk_db, p.hh.id, b.id, pin=v1.id)
    assert broken.bom_id == v2.id and broken.warnings                              # chuỗi đứt: cảnh báo rồi bước 2


def test_card_mode_lists_candidates_by_version(fk_db):
    u, p, a, b, c, v1, v2, v3 = _world(fk_db)
    card = pick_bom(fk_db, p.hh.id, mode="card")
    assert card.bom_id is None and card.candidates == [v2.id, v3.id]               # version_no 2, 3
    ls.retire_bom(fk_db, v3.id, "ngưng", USER)
    assert pick_bom(fk_db, p.hh.id, mode="card").bom_id == v2.id
    ls.retire_bom(fk_db, v2.id, "ngưng", USER)
    none = pick_bom(fk_db, p.hh.id, mode="card")
    assert none.bom_id is None and not none.candidates and none.reason


def test_shared_vs_specific_default_and_nested_uses_parent_processor(fk_db):
    u, p, a, b, c, v1, v2, v3 = _world(fk_db)
    shared = make_bom(fk_db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_qty=1000, base_unit=u.kg)
    assert pick_bom(fk_db, p.btpr.id, a.id).bom_id == shared.id                    # chỉ có bản dùng chung
    own = make_bom(fk_db, p.btpr, [line(p.nlt2, "1", u.kg, RAW)], base_qty=1000, base_unit=u.kg, processor=a)
    assert pick_bom(fk_db, p.btpr.id, a.id).bom_id == own.id
    assert pick_bom(fk_db, p.btpr.id, b.id).bom_id == shared.id
    from app.modules.bom.explode import explode_bom
    top = make_bom(fk_db, add_product(fk_db, "HH9051", stock_unit_id=u.chai.id, unit="Chai"),
                   [line(p.btpr, "1", u.kg, 8)], processor=a, base_unit=u.chai)
    codes = {ln.component_code for ln in explode_bom(fk_db, top.id, 10).lines}
    assert "NLT9002" in codes and "NLT9001" not in codes                           # tầng dưới lấy nơi làm của bản cha


def test_tax_bom_by_purpose_and_company(fk_db):
    u, p, a, b, c, v1, v2, v3 = _world(fk_db)
    co = Company(code="CT9", name="Công ty thử (giả)")
    fk_db.add(co)
    fk_db.commit()
    tax = make_bom(fk_db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_qty=1000, base_unit=u.kg, purpose=2, company_id=co.id)
    assert pick_bom(fk_db, p.btpr.id, purpose=2, company_id=co.id).bom_id == tax.id
    assert pick_bom(fk_db, p.btpr.id, purpose=1).bom_id is None


def test_pick_boms_many_codes_one_query(fk_db):
    u = add_units(fk_db)
    prods = [add_product(fk_db, f"PK{i:03d}", stock_unit_id=u.kg.id, unit="Kg") for i in range(200)]
    ids = [x.id for x in prods]
    seen = []
    engine = fk_db.get_bind()
    listener = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
    event.listen(engine, "before_cursor_execute", listener)
    try:
        out = pick_boms(fk_db, ids)
    finally:
        event.remove(engine, "before_cursor_execute", listener)
    assert len(out) == 200 and len(seen) == 1
    with pytest.raises(ValueError):
        pick_boms(fk_db, ids, mode="bad")
