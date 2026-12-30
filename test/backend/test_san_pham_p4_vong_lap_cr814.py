"""duoc-CR-814 — kiểm vòng lặp và trần 10 tầng (C8): theo mã, mọi bản chưa hết hiệu lực, hai chiều."""
import inspect

import pytest
from fastapi import HTTPException
from sqlalchemy import event

from app.modules.bom import cycle_check, header_service as hs, lifecycle_service as ls, line_service as lns
from app.modules.bom.cycle_check import check_bom_graph
from san_pham_p1_factory_cr809 import add_product
from san_pham_p4_factory_cr814 import RAW, USER, add_units, fk_db, line, make_bom  # noqa: F401


@pytest.fixture
def world(fk_db):
    u = add_units(fk_db)
    return fk_db, u


def prods(db, u, n, prefix="V"):
    return [add_product(db, f"{prefix}{i:02d}", stock_unit_id=u.kg.id, unit="Kg") for i in range(n)]


def draft(db, u, product, *components):
    """Bản nháp của `product` chứa `components` (đi qua service nên vòng lặp bị chặn ngay lúc lưu dòng)."""
    bom = hs.create_bom(db, {"product_id": product.id, "base_unit_id": u.kg.id}, USER)
    lns.save_lines(db, bom.id, [line(c, "1", u.kg, RAW) for c in components], USER)
    return bom


def blocked(db, u, product, *components, bom=None, name_chain=False):
    bom = bom or hs.create_bom(db, {"product_id": product.id, "base_unit_id": u.kg.id}, USER)
    with pytest.raises(HTTPException) as err:
        lns.save_lines(db, bom.id, [line(c, "1", u.kg, RAW) for c in components], USER, name_chain=name_chain)
    assert err.value.status_code == 400
    return err.value.detail


def test_self_contained_and_two_way_cycle_message_has_chain(world):
    db, u = world
    a, b, c = prods(db, u, 3)
    assert "V00" in blocked(db, u, a, a, name_chain=True)
    draft(db, u, a, b)
    msg = blocked(db, u, b, a, name_chain=True)
    assert "vòng lặp" in msg and "V00" in msg and "V01" in msg
    msg = blocked(db, u, b, a)                         # mặc định không kể mã: chuỗi đi qua định mức người lưu có thể chưa được xem (duoc-CR-933)
    assert "vòng lặp" in msg and "V0" not in msg


def test_three_level_cycle(world):
    db, u = world
    a, b, c = prods(db, u, 3)
    draft(db, u, a, b)
    draft(db, u, b, c)
    assert "vòng lặp" in blocked(db, u, c, a)


def test_cycle_through_non_default_active_and_draft_boms(world):
    db, u = world
    a, b, c = prods(db, u, 3)
    make_bom(db, b, [line(c, "1", u.kg, RAW)], base_unit=u.kg)         # bản mặc định của B chứa C
    other_b = make_bom(db, b, [line(a, "1", u.kg, RAW)], base_unit=u.kg)           # bản hiệu lực KHÔNG mặc định của B chứa A
    assert other_b.is_default is False
    assert "vòng lặp" in blocked(db, u, a, b)                                      # A chứa B, B chứa A qua bản không mặc định
    d, e = prods(db, u, 2, "W")
    draft(db, u, e, d)                                                              # bản NHÁP của E chứa D
    assert "vòng lặp" in blocked(db, u, d, e)


def test_retired_bom_does_not_count(world):
    db, u = world
    a, b = prods(db, u, 2)
    old = make_bom(db, b, [line(a, "1", u.kg, RAW)], base_unit=u.kg)
    ls.retire_bom(db, old.id, "ngưng", USER)
    draft(db, u, a, b)                                                              # lưu được vì bản cũ của B đã hết hiệu lực


def test_activate_and_set_default_run_the_check(world, monkeypatch):
    db, u = world
    a, b = prods(db, u, 2)
    calls = []
    monkeypatch.setattr(ls, "check_bom_graph", lambda d, pid, lock=True, **_kw: calls.append(pid))
    bom = draft(db, u, a, b)
    ls.activate_bom(db, bom.id, USER)
    ls.set_default_bom(db, make_bom(db, a, [line(b, "2", u.kg, RAW)], base_unit=u.kg).id, USER)
    assert len(calls) >= 3          # lên hiệu lực + lên hiệu lực bản thứ hai + đặt mặc định


def _chain(db, u, n, prefix):
    """n mã nối đuôi: mã i chứa mã i + 1 (n - 1 cạnh)."""
    ps = prods(db, u, n, prefix)
    for i in range(n - 1):
        draft(db, u, ps[i], ps[i + 1])
    return ps


def test_ten_levels_ok_eleventh_blocked_at_the_bottom(world):
    db, u = world
    ps = _chain(db, u, 11, "T")                       # 10 cạnh = 10 tầng: lưu được
    check_bom_graph(db, ps[0].id)
    extra = add_product(db, "T99", stock_unit_id=u.kg.id, unit="Kg")
    assert "quá 10 tầng" in blocked(db, u, ps[10], extra)


def test_up_plus_down_over_ten_blocked(world):
    db, u = world
    top = _chain(db, u, 6, "A")                       # A00 ... A05: 5 tầng
    low = _chain(db, u, 6, "B")                       # B00 ... B05: 5 tầng
    assert "quá 10 tầng" in blocked(db, u, top[5], low[0])         # 5 + 1 + 5 = 11 tầng


def test_one_query_per_level_and_all_reads_are_shared_locks(world):
    db, u = world
    ps = _chain(db, u, 4, "Q")
    first_id = ps[0].id
    seen = []
    engine = db.get_bind()
    listener = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
    event.listen(engine, "before_cursor_execute", listener)
    try:
        check_bom_graph(db, first_id)
    finally:
        event.remove(engine, "before_cursor_execute", listener)
    assert len(seen) == 4 + 1          # xuống: 3 tầng có cạnh + 1 tầng rỗng; lên: 1 tầng rỗng, mỗi tầng một câu
    for fn in (cycle_check._edges_down, cycle_check._edges_up):
        assert "with_for_update(read=True)" in inspect.getsource(fn)
    for fn in (cycle_check._edges_down, cycle_check._edges_up, cycle_check._walk, cycle_check.check_bom_graph):
        assert "RECURSIVE" not in inspect.getsource(fn).upper()
