"""duoc-CR-930: nhân bản một định mức ở mọi trạng thái thành bản nháp độc lập của cùng mã."""
from datetime import date

import pytest

from app.modules.bom.model import Bom
from app.modules.product.model import Product
from san_pham_p4_api_cr814 import bom_client, build_sample, client_as, data, detail_msg, fk_db, no_sync, set_columns  # noqa: F401

EDITOR = ("read", "create", "write", "delete")
LINE_KEYS = ("line_no", "line_role", "component_id", "component_bom_id", "qty", "qty_basis", "unit_id", "loss_pct", "supplied_by", "note")


@pytest.fixture
def env(fk_db, world, client_as):  # noqa: F811
    from types import SimpleNamespace
    s = build_sample(fk_db)
    editor = bom_client(world, client_as, actions=EDITOR, key="a1")
    boss = bom_client(world, client_as, key="b1")
    fk_db.commit()
    return SimpleNamespace(db=fk_db, s=s, hh=s.hh.id, product_id=s.p.hh.id, editor=editor, boss=boss, world=world, client_as=client_as)


def _copy(e, bom_id):
    res = e.editor.post(f"/api/boms/{bom_id}/duplicate")
    assert res.status_code == 201, res.text
    return res.json()["data"]


def test_copy_of_an_active_bom_is_an_independent_draft_with_the_same_content(env):
    source = data(env.editor.get(f"/api/boms/{env.hh}"))
    copy = _copy(env, env.hh)
    assert (copy["status"], copy["is_default"], copy["replaces_bom_id"], copy["product_id"]) == (1, False, None, env.product_id)
    assert copy["code"] != source["code"] and copy["version_no"] > source["version_no"]
    assert [[ln[k] for k in LINE_KEYS] for ln in copy["lines"]] == [[ln[k] for k in LINE_KEYS] for ln in source["lines"]] and copy["lines"]
    after = data(env.editor.get(f"/api/boms/{env.hh}"))
    assert (after["status"], after["is_default"], after["lines_signature"]) == (3, source["is_default"], source["lines_signature"])


def test_editing_the_copy_leaves_the_source_alone(env):
    copy = _copy(env, env.hh)
    data(env.editor.put(f"/api/boms/{copy['id']}/lines", json={"items": []}))
    assert data(env.editor.get(f"/api/boms/{env.hh}"))["lines"]


def test_waste_items_follow(env):
    draft = _copy(env, env.hh)["id"]
    data(env.editor.post(f"/api/boms/{draft}/waste-items", json={"name": "Bể vỡ", "qty": 3}))
    again = _copy(env, draft)["id"]                                         # nhân bản từ bản nháp
    assert "Bể vỡ" in env.editor.get(f"/api/boms/{again}/waste-items").text


def test_each_call_makes_another_copy_and_never_blocks_a_revision(env):
    first, second = _copy(env, env.hh), _copy(env, env.hh)
    assert first["id"] != second["id"] and first["code"] != second["code"]
    revision = data(env.editor.post(f"/api/boms/{env.hh}/revise"))
    assert revision["id"] not in (first["id"], second["id"]) and revision["replaces_bom_id"] == env.hh


def test_copy_of_a_retired_bom_drops_the_retire_reason_and_goes_active_only_by_the_right_person(env):
    data(env.boss.post(f"/api/boms/{env.hh}/retire", json={"note": "Đổi chai"}))
    copy = _copy(env, env.hh)
    assert copy["status"] == 1 and copy["note"] == ""
    assert env.editor.post(f"/api/boms/{copy['id']}/activate").status_code == 403
    assert data(env.boss.post(f"/api/boms/{copy['id']}/activate"))["status"] == 3


def test_expired_dates_are_cleared_but_valid_ones_are_kept(env):
    row = env.db.get(Bom, env.hh)
    set_columns(env.db, row, valid_from=date(2020, 1, 1), valid_to=date(2020, 2, 1))
    copy = _copy(env, env.hh)
    assert (copy["valid_from"], copy["valid_to"]) == (None, None)
    set_columns(env.db, env.db.get(Bom, env.hh), valid_from=date(2020, 1, 1), valid_to=date(2099, 2, 1))
    assert str(_copy(env, env.hh)["valid_to"]).startswith("2099-02-01")


def test_refusals(env):
    viewer = bom_client(env.world, env.client_as, actions=("read", "write", "approve"), key="a2")
    env.db.commit()
    assert viewer.post(f"/api/boms/{env.hh}/duplicate").status_code == 403
    assert env.editor.post("/api/boms/999999/duplicate").status_code == 404
    env.db.get(Product, env.product_id).is_active = False
    env.db.commit()
    assert "ngưng dùng" in detail_msg(env.editor.post(f"/api/boms/{env.hh}/duplicate"))


def test_person_without_formula_right_cannot_copy_or_read_a_secret_bom(env):
    env.world.grant("a2", "bom", "all", actions=("read", "create"))
    env.db.commit()
    outsider = env.client_as(env.world.actor("a2"))
    assert outsider.post(f"/api/boms/{env.s.btpr.id}/duplicate").status_code == 403
    before = data(env.editor.get(f"/api/boms/{env.hh}"))
    copy = data(outsider.post(f"/api/boms/{env.hh}/duplicate"))
    assert copy["formula_hidden"] is True and len(copy["lines"]) < len(before["lines"])
    assert len(data(env.editor.get(f"/api/boms/{copy['id']}"))["lines"]) == len(before["lines"])      # dòng bị giấu vẫn được chép đủ
