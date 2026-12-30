"""duoc-CR-929: đi trọn luồng lập -> đổi trạng thái theo TỪNG NGƯỜI: cùng một người, khác người, người chỉ có quyền đổi trạng thái."""
from types import SimpleNamespace

import pytest

from app.modules.bom.model import Bom
from app.modules.notification.model import Notification
from san_pham_p4_api_cr814 import bom_client, build_sample, client_as, data, detail_msg, fk_db, no_sync  # noqa: F401

EDITOR = ("read", "create", "write", "delete")
KEYS = ("id", "line_no", "line_role", "component_id", "qty", "qty_basis", "unit_id", "supplied_by")
DRAFT, ACTIVE, RETIRED = 1, 3, 4


@pytest.fixture
def env(fk_db, world, client_as):  # noqa: F811
    s = build_sample(fk_db)
    people = {name: bom_client(world, client_as, actions=actions, key=key) for name, key, actions in (
        ("editor", "a1", EDITOR), ("boss", "b1", (*EDITOR, "approve")), ("approver", "a2", ("read", "approve")))}
    fk_db.commit()
    ids = {name: world.actor(key).user.id for name, key in (("editor", "a1"), ("boss", "b1"), ("approver", "a2"))}
    return SimpleNamespace(db=fk_db, s=s, ids=ids, **people)


def _create(e, who):
    """Lập mới hẳn từ đầu: tạo đầu phiếu rồi khai dòng, không đi đường lập bản sửa."""
    bom = data(who.post("/api/boms", json={"product_id": e.s.p.hh.id}))
    lines = data(who.get(f"/api/boms/{e.s.hh.id}"))["lines"]
    items = [{k: ln[k] for k in KEYS if k != "id"} for ln in lines]
    data(who.put(f"/api/boms/{bom['id']}/lines", json={"items": items}))
    return bom["id"]


def _status(e, bom_id):
    e.db.expire_all()
    return e.db.get(Bom, bom_id).status


def _titles(e, name):
    return [n.title.split(" ", 3)[-1] for n in e.db.query(Notification).filter_by(user_id=e.ids[name]).order_by(Notification.id)]


def test_creator_drafts_and_another_person_changes_the_status(env):
    bom = _create(env, env.editor)
    assert _status(env, bom) == DRAFT
    data(env.editor.patch(f"/api/boms/{bom}", json={"note": "còn sửa được"}))
    assert data(env.approver.post(f"/api/boms/{bom}/activate"))["status"] == ACTIVE
    assert _titles(env, "editor") == ["đã có hiệu lực"] and _titles(env, "approver") == []
    assert "lập bản sửa" in detail_msg(env.editor.patch(f"/api/boms/{bom}", json={"note": "x"}))
    assert data(env.approver.post(f"/api/boms/{bom}/retire", json={"note": "Hết dùng"}))["status"] == RETIRED


def test_one_person_with_both_rights_does_everything(env):
    bom = _create(env, env.boss)
    assert data(env.boss.post(f"/api/boms/{bom}/activate"))["status"] == ACTIVE
    assert _titles(env, "boss") == []                                                         # không tự báo chuông cho mình


def test_creator_without_the_right_cannot_change_any_status(env):
    bom = _create(env, env.editor)
    tries = (("activate", None), ("set-default", None), ("retire", {"note": "x"}))
    for target, status in ((bom, DRAFT), (env.s.hh.id, ACTIVE)):
        assert {env.editor.post(f"/api/boms/{target}/{path}", json=body).status_code for path, body in tries} == {403}
        assert _status(env, target) == status


def test_status_changer_never_edits(env):
    bom, who = _create(env, env.editor), env.approver
    tries = [who.post("/api/boms", json={"product_id": env.s.p.hh.id}), who.patch(f"/api/boms/{bom}", json={"note": "x"}),
             who.post(f"/api/boms/{env.s.hh.id}/revise"), who.delete(f"/api/boms/{bom}")]
    assert {r.status_code for r in tries} == {403}


def test_bell_reaches_both_the_creator_and_the_last_editor(env):
    bom = _create(env, env.editor)
    data(env.boss.patch(f"/api/boms/{bom}", json={"note": "sửa hộ"}))
    data(env.approver.post(f"/api/boms/{bom}/activate"))
    assert _titles(env, "editor") == _titles(env, "boss") == ["đã có hiệu lực"]


def test_second_change_is_refused_after_the_first(env):
    bom = _create(env, env.editor)
    data(env.boss.post(f"/api/boms/{bom}/activate"))
    assert env.approver.post(f"/api/boms/{bom}/activate").status_code == 400
    assert _status(env, bom) == ACTIVE and _titles(env, "editor") == ["đã có hiệu lực"]


def test_there_is_no_send_or_return_step(env):
    bom = _create(env, env.boss)
    assert {env.boss.post(f"/api/boms/{bom}/{path}", json={"reason": "x"}).status_code for path in ("submit", "return")} <= {404, 405}


@pytest.mark.parametrize("name", ["editor", "boss"])
def test_status_cannot_be_smuggled_through_create_or_edit(env, name):
    who = getattr(env, name)
    res = who.post("/api/boms", json={"product_id": env.s.p.hh.id, "status": ACTIVE, "is_default": True})
    bom = data(res)["id"]
    who.patch(f"/api/boms/{bom}", json={"note": "x", "status": ACTIVE, "is_default": True})
    env.db.expire_all()
    row = env.db.get(Bom, bom)
    assert (row.status, row.is_default) == (DRAFT, False)


def test_every_waste_item_route_works_on_active_and_is_locked_on_retired(env):
    bom = _create(env, env.boss)
    items = data(env.boss.post(f"/api/boms/{bom}/waste-items", json={"name": "Bể vỡ", "qty": 1}))
    item = (items["items"] if isinstance(items, dict) and "items" in items else [items])[0]["id"]

    source = _create(env, env.boss)
    data(env.boss.post(f"/api/boms/{source}/waste-items", json={"name": "Rơi vãi", "qty": 1}))
    waste_set = data(env.boss.post("/api/waste-sets", json={"name": "Bộ thử"}))["id"]
    data(env.boss.post(f"/api/waste-sets/{waste_set}/items", json={"name": "Cân sai", "qty": 1}))

    def writes():
        base = f"/api/boms/{bom}/waste-items"
        return [env.boss.post(base, json={"name": "Khác", "qty": 1}), env.boss.put(f"{base}/{item}", json={"name": "Đổi tên", "qty": 2}),
                env.boss.post(f"{base}/remove", json={"item_ids": [item]}), env.boss.delete(f"{base}/{item}"),
                env.boss.post(f"{base}/copy", json={"source_bom_id": source}), env.boss.post(f"{base}/from-set", json={"set_id": waste_set})]
    data(env.boss.post(f"/api/boms/{bom}/activate"))
    # duoc-CR-942: khoản hao hụt chỉ để tính nên bản hiệu lực vẫn sửa được; khoản đã gỡ ở lệnh thứ ba nên lệnh xóa sau đó là 404.
    assert [r.status_code for r in writes()] == [200, 200, 200, 404, 200, 200]
    assert _status(env, bom) == ACTIVE
    data(env.boss.post(f"/api/boms/{bom}/retire", json={"note": "Hết dùng"}))
    assert [r.status_code for r in writes()] == [400] * 6
