"""duoc-CR-814 — bung lượng: hai ca số mục 6.7 (2.000 và 802 chai), E3 đến E18, hợp đồng với Kho."""
import dataclasses
import time
from decimal import Decimal

import pytest
from sqlalchemy import event

from app.modules.bom.explode import explode_bom
from app.modules.bom.explode_types import ExplodedLine
from app.modules.bom.model import Bom, BomLine
from app.modules.bom.quantity_math import BomExplodeError, BomOverflow, BomTooDeep, BomTooLarge
from san_pham_p4_factory_cr814 import (CARTON, CARTON_LABEL, CONTAINER, FEE, INTERMEDIATE, LABEL, OTHER, OWN, PROCESSOR, RAW, USER,
                                       add_units, build_sample, fk_db, line, make_bom, make_products)  # noqa: F401
from app.modules.bom import line_service as lns
from app.modules.bom import lifecycle_service as ls

D = Decimal


def _q(result, code, level=None, by=None):
    rows = [ln for ln in result.lines if ln.component_code == code and (level is None or ln.level == level)
            and (by is None or ln.supplied_by == by)]
    assert len(rows) == 1, (code, [(r.level, r.supplied_by) for r in rows])
    return rows[0].qty


@pytest.mark.parametrize("q, expect", [
    (2000, {"BTPR9001": "2100", "CHT9001": "2000", "NAP9001": "2000", "NHG9036": "2100", "THC9001": "100",
            "NLT9001": "110.46", "NLT9002": "1989.54", "PPT9001": "2100"}),
    (802, {"BTPR9001": "842.1", "CHT9001": "802", "NAP9001": "802", "NHG9036": "843", "THC9001": "41",
           "NLT9001": "44.294", "NLT9002": "797.806", "PPT9001": "842.1"}),
])
def test_spec_examples_6_7(fk_db, q, expect):
    w = build_sample(fk_db)
    res = explode_bom(fk_db, w.hh.id, q)
    got = {ln.component_code: ln.qty for ln in res.lines}
    assert got == {k: D(v) for k, v in expect.items()}
    levels = {ln.component_code: ln.level for ln in res.lines}
    assert levels["BTPR9001"] == 1 and levels["NLT9001"] == 2 and levels["PPT9001"] == 2
    parents = {ln.component_code: ln.parent_product_code for ln in res.lines}
    assert parents["CHT9001"] == "HH9036" and parents["NLT9002"] == "BTPR9001"
    ppt = [ln for ln in res.lines if ln.component_code == "PPT9001"][0]
    assert ppt.is_stock_item is False
    nhg = [ln for ln in res.lines if ln.component_code == "NHG9036"][0]
    assert nhg.line_roles == [LABEL, CARTON_LABEL]


def test_e3_density_on_line_wins(fk_db):
    w = build_sample(fk_db)
    ls.revise_bom(fk_db, w.hh.id, USER)       # bản thay để sửa dòng ruột
    new = fk_db.query(Bom).filter(Bom.replaces_bom_id == w.hh.id).one()
    lines = [{"id": ln.id, "component_id": ln.component_id, "qty": ln.qty, "unit_id": ln.unit_id, "line_role": ln.line_role,
              "qty_basis": ln.qty_basis, "supplied_by": ln.supplied_by, "density": "1.10" if ln.line_role == INTERMEDIATE else None}
             for ln in new.lines]
    lns.save_lines(fk_db, new.id, lines, USER)
    ls.activate_bom(fk_db, new.id, USER)
    res = explode_bom(fk_db, new.id, 2000)
    assert (_q(res, "BTPR9001"), _q(res, "NLT9001"), _q(res, "NLT9002"), _q(res, "PPT9001")) == (
        D("2200"), D("115.72"), D("2084.28"), D("2200"))


def test_e4_loss_compounds_across_levels(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    make_bom(fk_db, p.btpr, [line(p.nlt1, "52.6", u.kg, RAW, loss_pct="5"), line(p.nlt2, "947.4", u.kg, RAW, by=PROCESSOR),
                                  line(p.ppt, "1000", u.kg, FEE)], base_qty=1000, base_unit=u.kg, density="1.05")
    hh = make_bom(fk_db, p.hh, [line(p.btpr, "1", u.lit, INTERMEDIATE, loss_pct="2")], base_unit=u.chai)
    res = explode_bom(fk_db, hh.id, 2000)
    assert (_q(res, "BTPR9001"), _q(res, "NLT9001"), _q(res, "NLT9002"), _q(res, "PPT9001")) == (
        D("2142"), D("118.303"), D("2029.331"), D("2142"))


def test_e5_text_line_rounds_by_line_unit(fk_db):
    w = build_sample(fk_db)
    new = ls.revise_bom(fk_db, w.hh.id, USER).bom
    lines = [{"id": ln.id, "component_id": ln.component_id, "qty": ln.qty, "unit_id": ln.unit_id, "line_role": ln.line_role,
              "qty_basis": ln.qty_basis, "supplied_by": ln.supplied_by} for ln in new.lines]
    lines.append({"component_text": "Băng keo (giả)", "line_role": OTHER, "qty": "2", "unit_id": w.u.cai.id, "qty_basis": 2,
                  "supplied_by": OWN})
    lns.save_lines(fk_db, new.id, lines, USER)
    res = explode_bom(fk_db, new.id, 802)
    text = [ln for ln in res.lines if ln.component_id is None]
    assert len(text) == 1 and text[0].component_text == "Băng keo (giả)" and text[0].qty == D("81")
    assert text[0].child_bom_id is None and text[0].is_stock_item is False


def test_e6_two_lines_same_code_sum_before_rounding(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    hh = make_bom(fk_db, p.hh, [line(p.nhg, "1", u.cai, LABEL, basis=2), line(p.nhg, "1", u.cai, CARTON_LABEL, basis=2)],
                  carton=20, base_unit=u.chai)
    res = explode_bom(fk_db, hh.id, 802)
    assert _q(res, "NHG9036") == D("81")           # 40,1 + 40,1 = 80,2 lên 81, không phải 41 + 41 = 82


def test_e7_same_code_two_suppliers_two_lines(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    make_bom(fk_db, p.btpr, [line(p.nlt1, "52.6", u.kg, RAW, by=OWN), line(p.nlt1, "10", u.kg, RAW, by=PROCESSOR)],
                  base_qty=1000, base_unit=u.kg, density="1.05")
    hh = make_bom(fk_db, p.hh, [line(p.btpr, "1", u.lit, INTERMEDIATE)], base_unit=u.chai)
    res = explode_bom(fk_db, hh.id, 2000)
    assert _q(res, "NLT9001", by=OWN) == D("110.46") and _q(res, "NLT9001", by=PROCESSOR) == D("21")


def test_e8_zero_carton_line_skipped_with_warning(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    hh = make_bom(fk_db, p.hh, [line(p.cht, "1", u.cai, CONTAINER), line(p.thc, "1", u.cai, CARTON, basis=2)], carton=0,
                  base_unit=u.chai)
    res = explode_bom(fk_db, hh.id, 100)
    assert [ln.component_code for ln in res.lines] == ["CHT9001"]
    assert any(w["code"] == "pack_qty_zero" for w in res.warnings)


def test_e9_no_decimal_noise_before_ceiling(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    hh = make_bom(fk_db, p.hh, [line(p.cht, "3", u.cai, CONTAINER)], base_qty=3, base_unit=u.chai)
    assert _q(explode_bom(fk_db, hh.id, 2), "CHT9001") == D("2")


def test_e10_half_up_rounding(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    bt = make_bom(fk_db, p.btpr, [line(p.nlt1, "0.5", u.kg, RAW)], base_qty=1000, base_unit=u.kg)
    assert _q(explode_bom(fk_db, bt.id, 1), "NLT9001") == D("0.001")


def test_e11_base_unit_conversion_kg_to_tan(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    bt = make_bom(fk_db, p.btpr, [line(p.nlt1, "52.6", u.kg, RAW)], base_qty=1, base_unit=u.tan)
    assert _q(explode_bom(fk_db, bt.id, 2100), "NLT9001") == D("110.46")        # 2.100 Kg = 2,1 Tấn


def test_e13_levels_one_and_child_bom(fk_db):
    w = build_sample(fk_db)
    res = explode_bom(fk_db, w.hh.id, 2000, levels=1)
    assert sorted(ln.component_code for ln in res.lines) == ["BTPR9001", "CHT9001", "NAP9001", "NHG9036", "THC9001"]
    btpr = [ln for ln in res.lines if ln.component_code == "BTPR9001"][0]
    assert btpr.child_bom_id == w.btpr.id and btpr.is_stock_item is True


def test_e14_function_keeps_no_state(fk_db):
    w = build_sample(fk_db)
    first = [explode_bom(fk_db, w.hh.id, 802) for _ in range(2)]
    assert [_q(r, "NHG9036") for r in first] == [D("843"), D("843")]
    assert _q(explode_bom(fk_db, w.hh.id, 1604), "NHG9036") == D("1685")


def test_e15_overflow_is_400_not_500(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    bt = make_bom(fk_db, p.btpr, [line(p.nlt1, "999999999999.999999", u.tan, RAW, loss_pct="100")], base_qty="0.0001", base_unit=u.kg)
    with pytest.raises(BomOverflow):
        explode_bom(fk_db, bt.id, 10 ** 9)


def test_e17_ml_line_uses_real_factor(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    make_bom(fk_db, p.btpr, [line(p.nlt1, "52.6", u.kg, RAW), line(p.nlt2, "947.4", u.kg, RAW, by=PROCESSOR),
                             line(p.ppt, "1000", u.kg, FEE)], base_qty=1000, base_unit=u.kg, density="1.05")
    hh = make_bom(fk_db, p.hh, [line(p.btpr, "500", u.ml, INTERMEDIATE)], base_unit=u.chai)
    res = explode_bom(fk_db, hh.id, 2000)
    assert (_q(res, "BTPR9001"), _q(res, "NLT9001"), _q(res, "NLT9002"), _q(res, "PPT9001")) == (
        D("1050"), D("55.23"), D("994.77"), D("1050"))


def test_e18_effective_supplied_by_inherited(fk_db):
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    make_bom(fk_db, p.btpr, [line(p.nlt1, "52.6", u.kg, RAW, by=OWN)], base_qty=1000, base_unit=u.kg, density="1.05")
    hh = make_bom(fk_db, p.hh, [line(p.btpr, "1", u.lit, INTERMEDIATE, by=PROCESSOR)], base_unit=u.chai)
    res = explode_bom(fk_db, hh.id, 2000)
    nlt = [ln for ln in res.lines if ln.component_code == "NLT9001"][0]
    assert nlt.supplied_by == OWN and nlt.effective_supplied_by == PROCESSOR
    top = [ln for ln in res.lines if ln.component_code == "BTPR9001"][0]
    assert top.effective_supplied_by == PROCESSOR


def _raw_chain(db, u, depth):
    """Chuỗi `depth` tầng dựng ORM thẳng (service cấm chuỗi quá 10): mã C0 chứa C1 ... chứa C<depth>."""
    from san_pham_p1_factory_cr809 import add_product
    prods = [add_product(db, f"CH{i:02d}", stock_unit_id=u.kg.id, unit="Kg") for i in range(depth + 1)]
    boms = []
    for i in range(depth):
        b = Bom(code=f"B{i}", product_id=prods[i].id, product_code=prods[i].code, version_no=1, status=3, is_default=True,
                base_unit_id=u.kg.id, base_qty=1)
        db.add(b)
        db.flush()
        db.add(BomLine(bom_id=b.id, line_no=1, component_id=prods[i + 1].id, component_code=prods[i + 1].code, qty=D(1),
                       unit_id=u.kg.id, line_role=9))
        boms.append(b)
    db.commit()
    return boms


def test_e12_ten_levels_ok_eleven_too_deep(fk_db):
    u = add_units(fk_db)
    boms = _raw_chain(fk_db, u, 10)
    res = explode_bom(fk_db, boms[0].id, 1)
    assert max(ln.level for ln in res.lines) == 10 and len(res.lines) == 10
    fk_db.rollback()
    # thêm tầng thứ 11 phía dưới cùng
    from san_pham_p1_factory_cr809 import add_product
    last = fk_db.query(Bom).filter(Bom.code == "B9").one()
    tail = add_product(fk_db, "CH11", stock_unit_id=u.kg.id, unit="Kg")
    extra = Bom(code="B10", product_id=fk_db.query(BomLine).filter(BomLine.bom_id == last.id).one().component_id, product_code="CH10",
                version_no=1, status=3, is_default=True, base_unit_id=u.kg.id, base_qty=1)
    fk_db.add(extra)
    fk_db.flush()
    fk_db.add(BomLine(bom_id=extra.id, line_no=1, component_id=tail.id, component_code="CH11", qty=D(1), unit_id=u.kg.id, line_role=9))
    fk_db.commit()
    with pytest.raises(BomTooDeep):
        explode_bom(fk_db, boms[0].id, 1)


def test_e16_diamond_hits_cap_fast(fk_db):
    from san_pham_p1_factory_cr809 import add_product
    u = add_units(fk_db)
    layers = []
    for i in range(16):
        layers.append((add_product(fk_db, f"RA{i:02d}", stock_unit_id=u.kg.id, unit="Kg"),
                       add_product(fk_db, f"RB{i:02d}", stock_unit_id=u.kg.id, unit="Kg")))
    boms = {}
    for i, (a, b) in enumerate(layers[:-1]):
        nxt_a, nxt_b = layers[i + 1]
        for prod in (a, b):
            bom = Bom(code=f"D{prod.code}", product_id=prod.id, product_code=prod.code, version_no=1, status=3, is_default=True,
                      base_unit_id=u.kg.id, base_qty=1)
            fk_db.add(bom)
            fk_db.flush()
            for n, comp in enumerate((nxt_a, nxt_b), start=1):
                fk_db.add(BomLine(bom_id=bom.id, line_no=n, component_id=comp.id, component_code=comp.code, qty=D(1),
                                  unit_id=u.kg.id, line_role=9))
            boms[prod.code] = bom
    fk_db.commit()
    started = time.monotonic()
    with pytest.raises((BomTooLarge, BomTooDeep)):
        explode_bom(fk_db, boms["RA00"].id, 1)
    assert time.monotonic() - started < 1


def test_input_validation(fk_db):
    w = build_sample(fk_db)
    for bad in (0, -1, 10 ** 9 + 1, "x", float("nan")):
        with pytest.raises(BomExplodeError):
            explode_bom(fk_db, w.hh.id, bad)
    for bad in (0, 11):
        with pytest.raises(BomExplodeError):
            explode_bom(fk_db, w.hh.id, 1, levels=bad)
    with pytest.raises(BomExplodeError):
        explode_bom(fk_db, 999999, 1)


def test_query_count_two_plus_two_per_tier(fk_db):
    w = build_sample(fk_db)
    hh_id = w.hh.id          # nạp lại thuộc tính hết hạn TRƯỚC khi đếm
    counter = []
    engine = fk_db.get_bind()
    listener = lambda conn, cur, stmt, *a: counter.append(stmt)   # noqa: E731
    event.listen(engine, "before_cursor_execute", listener)
    try:
        explode_bom(fk_db, hh_id, 2000)
    finally:
        event.remove(engine, "before_cursor_execute", listener)
    selects = [s for s in counter if s.lstrip().upper().startswith("SELECT")]
    assert len(selects) == 2 + 2 * 2, [(' '.join(s.split())[-70:]) for s in selects]


def test_contract_for_stock_and_order_brand_ignored(fk_db):
    w = build_sample(fk_db)
    names = [f.name for f in dataclasses.fields(ExplodedLine)]
    assert names == ["level", "parent_product_id", "parent_product_code", "parent_bom_id", "component_id", "component_code",
                     "component_text", "line_roles", "supplied_by", "qty", "unit_id", "unit_name", "is_stock_item",
                     "child_bom_id", "effective_supplied_by", "warnings"]
    a = explode_bom(fk_db, w.hh.id, 802)
    b = explode_bom(fk_db, w.hh.id, 802, order_brand_id=123)
    assert a.lines == b.lines
    for ln in a.lines:
        assert isinstance(ln.qty, Decimal) and ln.level >= 1
    by_prod = {ln.parent_product_code: ln.level for ln in a.lines}
    assert by_prod["HH9036"] == 1 and by_prod["BTPR9001"] == 2
