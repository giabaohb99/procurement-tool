"""duoc-CR-923 — bản thay của định mức lên hiệu lực mà bản cũ vẫn còn hiệu lực, vẫn giữ cờ mặc định và ngày."""
from datetime import timedelta

import pytest

from app.core.vn_time import vn_today
from app.modules.bom import header_service as hs
from app.modules.bom import lifecycle_service as ls
from app.modules.bom.model import Bom, BomLine
from app.modules.bom.pick import pick_bom
from app.modules.bom.validity import roll_over_expired
from san_pham_p4_factory_cr814 import CONTAINER, USER, add_units, fk_db, line, make_bom, make_products  # noqa: F401

DRAFT, ACTIVE, RETIRED = 1, 3, 4
TODAY = vn_today()


def day(n: int):
    return TODAY + timedelta(days=n)


@pytest.fixture
def w(fk_db):  # noqa: F811
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    old = make_bom(fk_db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai)
    return fk_db, p, old


def state(db, *boms):
    db.expire_all()
    return [(db.get(Bom, b.id).status, db.get(Bom, b.id).is_default) for b in boms]


def activate_replacement(db, src, **header) -> Bom:
    new = ls.revise_bom(db, src.id, USER).bom
    if header:
        hs.update_header(db, new.id, header, USER)
    return ls.activate_bom(db, new.id, USER).bom


@pytest.mark.parametrize("start", [None, 10])
def test_old_bom_is_untouched_when_its_replacement_is_activated(w, start):
    db, p, old = w
    hs.update_header(db, old.id, {"valid_to": day(30)}, USER)
    new = activate_replacement(db, old, **({"valid_from": day(start)} if start else {}))
    assert state(db, old, new) == [(ACTIVE, True), (ACTIVE, False)]
    assert db.get(Bom, old.id).valid_to == day(30)
    assert pick_bom(db, p.hh.id).bom_id == old.id
    assert pick_bom(db, p.hh.id, pin=old.id).bom_id == old.id


def test_default_and_retire_are_separate_steps(w):
    db, p, old = w
    new = activate_replacement(db, old)
    ls.set_default_bom(db, new.id, USER)
    assert state(db, old, new) == [(ACTIVE, False), (ACTIVE, True)]
    assert ls.retire_bom(db, old.id, "không dùng nữa", USER).warnings == []
    assert state(db, old, new) == [(RETIRED, False), (ACTIVE, True)]
    assert pick_bom(db, p.hh.id, pin=old.id).bom_id == new.id               # ghim bản cũ vẫn đi theo chuỗi bản thay


def test_replacement_becomes_default_when_the_set_has_none(w):
    db, _, old = w
    new = ls.revise_bom(db, old.id, USER).bom
    ls.retire_bom(db, old.id, "ngưng", USER)
    ls.activate_bom(db, new.id, USER)
    assert state(db, old, new) == [(RETIRED, False), (ACTIVE, True)]


def test_expired_default_still_hands_over_to_the_replacement(w):
    db, _, old = w
    hs.update_header(db, old.id, {"valid_to": day(5)}, USER)
    new = activate_replacement(db, old, valid_to=None)
    roll_over_expired(db, day(5))
    assert state(db, old, new) == [(ACTIVE, True), (ACTIVE, False)]
    roll_over_expired(db, day(6))
    assert state(db, old, new) == [(RETIRED, False), (ACTIVE, True)]


def test_old_bom_can_be_revised_again_after_its_replacement_went_live(w):
    """`uq_tab_bom_replaces` chỉ cho một bản thay: bản sửa thứ hai chép đủ dòng nhưng không ghi thay cho bản nào."""
    db, _, old = w
    first = activate_replacement(db, old)
    second = ls.revise_bom(db, old.id, USER)
    assert second.created and second.bom.id != first.id and second.bom.replaces_bom_id is None
    assert db.query(BomLine).filter(BomLine.bom_id == second.bom.id).count() == 1
    ls.activate_bom(db, second.bom.id, USER)
    assert state(db, old, first, second.bom) == [(ACTIVE, True), (ACTIVE, False), (ACTIVE, False)]
