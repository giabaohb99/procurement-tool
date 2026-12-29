"""duoc-CR-929: bản hiệu lực khóa sửa, muốn đổi thì lập bản sửa; chỉ người có `bom.approve` đổi được trạng thái."""
import pytest

from app.modules.bom import status_notice
from app.modules.bom.model import Bom
from app.modules.notification.model import Notification
from san_pham_p4_api_cr814 import bom_client, build_sample, client_as, data, detail_msg, fk_db, no_sync  # noqa: F401

EDITOR = ("read", "create", "write", "delete")
KEYS = ("id", "line_no", "line_role", "component_id", "qty", "qty_basis", "unit_id", "supplied_by")


@pytest.fixture
def env(fk_db, world, client_as):  # noqa: F811
    from types import SimpleNamespace
    s = build_sample(fk_db)
    editor = bom_client(world, client_as, actions=EDITOR, key="a1")
    boss = bom_client(world, client_as, key="b1")
    fk_db.commit()          # chưa commit thì câu 400 đầu tiên cuộn mất phần vừa cấp quyền
    return SimpleNamespace(db=fk_db, s=s, editor=editor, boss=boss, editor_id=world.actor("a1").user.id, boss_id=world.actor("b1").user.id)


def _draft(e):
    return data(e.editor.post(f"/api/boms/{e.s.hh.id}/revise"))["id"]


def _status(e, bom_id):
    e.db.expire_all()
    return e.db.get(Bom, bom_id).status


def _writes(client, bom):
    """Mọi đường sửa nội dung của một bản."""
    detail = data(client.get(f"/api/boms/{bom}"))
    items = [{k: ln[k] for k in KEYS} for ln in detail["lines"]]
    items[0]["qty"] = "7"
    return [client.patch(f"/api/boms/{bom}", json={"carton_qty": 99}), client.patch(f"/api/boms/{bom}", json={"note": "Ghi chú khác"}),
            client.patch(f"/api/boms/{bom}", json={"valid_to": "2099-01-01"}), client.put(f"/api/boms/{bom}/lines", json={"items": items}),
            client.post(f"/api/boms/{bom}/waste-items", json={"name": "Bể vỡ", "qty": 1})]


def _bells(e, user_id):
    return [(n.title, n.body, n.link) for n in e.db.query(Notification).filter_by(user_id=user_id).order_by(Notification.id)]


def test_active_bom_is_locked_even_for_the_approver(env):
    for client in (env.editor, env.boss):
        for res in _writes(client, env.s.hh.id):
            assert res.status_code == 400 and "lập bản sửa" in detail_msg(res)
        assert client.delete(f"/api/boms/{env.s.hh.id}").status_code == 400


def test_active_bom_changes_only_through_a_revision(env):
    bom = _draft(env)
    assert {r.status_code for r in _writes(env.editor, bom)} == {200}
    assert env.editor.post(f"/api/boms/{bom}/activate").status_code == 403 and _status(env, bom) == 1
    assert data(env.boss.post(f"/api/boms/{bom}/activate"))["status"] == 3
    assert _status(env, env.s.hh.id) == 3                                   # duoc-CR-923: bản cũ vẫn hiệu lực


def test_revising_again_returns_the_open_draft(env):
    bom = _draft(env)
    again = data(env.editor.post(f"/api/boms/{env.s.hh.id}/revise"))
    assert (again["id"], again["status"]) == (bom, 1)


def test_bell_names_the_product_but_no_line(env):
    bom = _draft(env)
    code = env.db.get(Bom, bom).code
    data(env.boss.post(f"/api/boms/{bom}/activate"))
    assert _bells(env, env.editor_id) == [(f"Định mức {code} đã có hiệu lực", "Sản phẩm HH9036.", f"/production/boms/{bom}")]


def test_broken_bell_does_not_break_the_change(env, monkeypatch):
    def boom(**_kwargs):
        raise RuntimeError("chuông hỏng")
    monkeypatch.setattr(status_notice, "Notification", boom)
    bom = _draft(env)
    assert data(env.boss.post(f"/api/boms/{bom}/activate"))["status"] == 3 and _status(env, bom) == 3
