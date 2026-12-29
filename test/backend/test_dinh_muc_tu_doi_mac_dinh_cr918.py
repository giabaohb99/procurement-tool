"""duoc-CR-918 — một mã nhiều bản định mức có thời hạn; bản mặc định hết hạn thì cờ tự sang bản kế tiếp."""
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi import HTTPException

from app.core import celery_app as celery_module
from app.core.vn_time import vn_today
from app.modules.audit.model import AuditLog
from app.modules.bom import header_service as hs
from app.modules.bom import lifecycle_service as ls
from app.modules.bom.model import Bom
from app.modules.bom.pick import pick_bom
from app.modules.bom.validity import roll_over_expired
from san_pham_p4_factory_cr814 import (CONTAINER, USER, add_processor, add_units, fk_db, line, make_bom,  # noqa: F401
                                       make_products)

DRAFT, ACTIVE, RETIRED = 1, 3, 4
TODAY = vn_today()


def day(n: int):
    return TODAY + timedelta(days=n)


@pytest.fixture
def w(fk_db):  # noqa: F811
    u = add_units(fk_db)
    p = make_products(fk_db, u)

    def bom(**kw):
        return make_bom(fk_db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai, **kw)
    return fk_db, p, bom


def state(db, *boms):
    db.expire_all()
    return [(db.get(Bom, b.id).status, db.get(Bom, b.id).is_default) for b in boms]


def test_expired_default_hands_over_to_next_started_bom(w):
    db, p, bom = w
    a, b, later = bom(valid_to=day(5)), bom(valid_from=day(6), valid_to=day(20)), bom(valid_from=day(21))
    assert state(db, a, b, later) == [(ACTIVE, True), (ACTIVE, False), (ACTIVE, False)]
    assert roll_over_expired(db, day(5))["changed"] == 0                    # ngày cuối vẫn còn dùng
    assert roll_over_expired(db, day(6)) == {"products": 1, "changed": 2, "failed": 0}
    assert state(db, a, b, later) == [(RETIRED, False), (ACTIVE, True), (ACTIVE, False)]
    assert pick_bom(db, p.hh.id).bom_id == b.id
    assert db.get(Bom, a.id).note.startswith("Hết hiệu lực: hết hạn ngày")
    assert db.query(AuditLog).filter(AuditLog.entity == "bom", AuditLog.entity_id == b.id,
                                     AuditLog.message.like("Tự đặt mặc định%")).count() == 1
    assert roll_over_expired(db, day(6))["changed"] == 0                    # chạy lại không đổi gì
    roll_over_expired(db, day(21))
    assert state(db, b, later) == [(RETIRED, False), (ACTIVE, True)]


def test_without_successor_the_expired_default_is_kept_until_one_starts(w):
    db, p, bom = w
    a, b = bom(valid_to=day(5)), bom(valid_from=day(10))
    assert roll_over_expired(db, day(7))["changed"] == 0
    assert state(db, a, b) == [(ACTIVE, True), (ACTIVE, False)]
    assert pick_bom(db, p.hh.id).bom_id == a.id
    roll_over_expired(db, day(10))
    assert state(db, a, b) == [(RETIRED, False), (ACTIVE, True)]


def test_live_default_is_never_replaced_and_expired_spare_is_retired(w):
    db, _, bom = w
    a, spare = bom(), bom(valid_to=day(3))
    roll_over_expired(db, day(4))
    assert state(db, a, spare) == [(ACTIVE, True), (RETIRED, False)]


def test_each_processor_set_rolls_over_on_its_own(w):
    db, _, bom = w
    proc = add_processor(db, "A")
    shared, at_a = bom(), bom(processor=proc, valid_to=day(2))
    roll_over_expired(db, day(3))
    assert state(db, shared, at_a) == [(ACTIVE, True), (ACTIVE, True)]      # bản khác nơi làm không phải bản kế tiếp


def test_newest_start_wins_among_successors(w):
    db, _, bom = w
    a, old, new = bom(valid_to=day(1)), bom(valid_from=day(-30)), bom(valid_from=day(-1))
    roll_over_expired(db, day(2))
    assert state(db, a, old, new) == [(RETIRED, False), (ACTIVE, False), (ACTIVE, True)]


def test_replacement_is_preferred_when_the_old_one_expires(w):
    db, _, bom = w
    a, spare = bom(), bom(valid_from=day(-1))
    new = ls.revise_bom(db, a.id, USER).bom
    hs.update_header(db, new.id, {"valid_from": day(10)}, USER)
    ls.activate_bom(db, new.id, USER)
    assert state(db, a, new) == [(ACTIVE, True), (ACTIVE, False)]
    assert db.get(Bom, a.id).valid_to is None                               # duoc-CR-923: không đụng ngày của bản cũ
    hs.update_header(db, a.id, {"valid_to": day(9)}, USER)
    roll_over_expired(db, day(10))
    assert state(db, a, spare, new) == [(RETIRED, False), (ACTIVE, False), (ACTIVE, True)]


def test_shortening_valid_to_or_activating_switches_at_once(w):
    db, _, bom = w
    a, b = bom(), bom()
    hs.update_header(db, a.id, {"valid_to": day(-1)}, USER)
    assert state(db, a, b) == [(RETIRED, False), (ACTIVE, True)]
    hs.update_header(db, b.id, {"valid_to": day(-1)}, USER)                 # hết người kế: giữ
    assert state(db, b) == [(ACTIVE, True)]
    c = bom()
    assert state(db, b, c) == [(RETIRED, False), (ACTIVE, True)]


def test_expired_bom_cannot_be_activated_or_made_default(w):
    db, _, bom = w
    draft = bom(activate=False, valid_to=day(-1))
    with pytest.raises(HTTPException) as err:
        ls.activate_bom(db, draft.id, USER)
    assert err.value.status_code == 400 and state(db, draft) == [(DRAFT, False)]
    bom()
    spare = bom(valid_to=day(3))
    db.get(Bom, spare.id).valid_to = day(-1)
    db.commit()
    with pytest.raises(HTTPException) as err:
        ls.set_default_bom(db, spare.id, USER)
    assert err.value.status_code == 400


def test_nightly_job_is_scheduled():
    assert '"app.modules.bom.tasks"' in Path(celery_module.__file__).read_text(encoding="utf-8")
    assert celery_module.celery_app.conf.beat_schedule["bom-roll-over-expired"]["task"] == "bom.roll_over_expired"
