"""duoc-CR-937: bản hiệu lực sai nhãn, chưa sản xuất thì sửa thẳng mã nhãn; đã sản xuất thì lập bản sửa, bản sai tự hết hiệu lực."""
from datetime import date, timedelta

import pytest

from app.core.production_codes import ProductionOrderStatus as St
from app.modules.bom.model import Bom, BomLine
from app.modules.company.model import Company
from app.modules.production.model import ProductionOrder, ProductionOrderLine
from san_pham_p4_api_cr814 import bom_client, client_as, data, detail_msg, fk_db, no_sync  # noqa: F401
from san_pham_p4_factory_cr814 import CONTAINER, INTERMEDIATE, add_processor, line, make_bom
from test_nhan_cung_ten_giua_dinh_muc_cr928 import env  # noqa: F401


def _add_order(e, product, *, status=St.COMPLETED, is_deleted=False):
    company = e.db.query(Company).first() or Company(code="CT1", name="Công ty")
    e.db.add(company)
    e.db.flush()
    order = ProductionOrder(company_id=company.id, processor_id=add_processor(e.db, "DH").id, order_date=date.today(), status=int(status),
                            is_deleted=is_deleted)
    e.db.add(order)
    e.db.flush()
    e.db.add(ProductionOrderLine(order_id=order.id, line_no=1, product_id=product.id, product_code=product.code))
    e.db.commit()


def _labels(e, bom):
    e.db.expire_all()
    return [(ln.component_code, float(ln.qty)) for ln in e.db.query(BomLine).filter_by(bom_id=bom.id, line_role=3).order_by(BomLine.line_no)]


def _fix(e, bom, product, line_id=None, client=None):
    return (client or e.client).put(f"/api/boms/{bom.id}/labels", json={"items": [{"line_id": line_id, "component_id": product.id}]})


def _wrong(e, label=None):
    """Bản mặc định nhãn đúng, bản thứ hai cùng bộ nhãn sai."""
    right = e.bom(e.a)
    wrong = e.bom(*([label or e.b]))
    e.db.commit()
    [item] = e.check()["items"]
    assert item["id"] == wrong.id
    return right, wrong, item


def _revise(e, bom, label=None, **header):
    new = data(e.client.post(f"/api/boms/{bom.id}/revise"))
    if label is not None:
        keys = ("id", "line_no", "line_role", "component_id", "qty", "qty_basis", "unit_id", "supplied_by")
        items = [{k: ln[k] for k in keys} for ln in new["lines"]]
        for it in items:
            if it["line_role"] == 3:
                it["component_id"] = label.id
        data(e.client.put(f"/api/boms/{new['id']}/lines", json={"items": items}))
    if header:
        data(e.client.patch(f"/api/boms/{new['id']}", json=header))
    return new["id"]


def _state(e, bom_id):
    e.db.expire_all()
    b = e.db.get(Bom, bom_id)
    return b.status, bool(b.is_default)


# ── Sửa thẳng ───────────────────────────────────────────────────────────────────
def test_unused_active_bom_gets_its_label_replaced_in_place(env):  # noqa: F811
    _right, wrong, item = _wrong(env)
    assert item["can_fix_label"] is True and env.check()["expected_labels"][0]["component_id"] == env.a.id
    out = data(_fix(env, wrong, env.a, item["labels"][0]["line_id"]))
    assert out["status"] == 3 and len(out["lines"]) == 2
    assert _labels(env, wrong) == [("NH1", 1.0)] and env.check()["items"] == []
    assert "lập bản sửa" in detail_msg(_fix(env, wrong, env.b, item["labels"][0]["line_id"]))      # đúng rồi thì khóa lại


def test_missing_label_gets_a_new_line(env):  # noqa: F811
    env.bom(env.a)
    bare = env.bom()
    env.db.commit()
    data(_fix(env, bare, env.a))
    assert _labels(env, bare) == [("NH1", 1.0)] and env.check()["items"] == []


@pytest.mark.parametrize("over, locked", [({}, True), ({"status": St.NOT_SENT}, True), ({"status": St.CANCELLED}, False), ({"is_deleted": True}, False)])
def test_any_real_order_locks_the_label(env, over, locked):  # noqa: F811
    _right, wrong, item = _wrong(env)
    _add_order(env, env.hh, **over)
    assert env.check()["items"][0]["can_fix_label"] is not locked
    res = _fix(env, wrong, env.a, item["labels"][0]["line_id"])
    assert res.status_code == (400 if locked else 200)
    if locked:
        assert "lập bản sửa" in detail_msg(res) and _labels(env, wrong) == [("NH3", 1.0)]


def test_order_of_a_finished_product_locks_its_ingredient(env):  # noqa: F811
    parent = env.a.__class__(code="HHCHA", name="Cha", item_role=4, stock_unit_id=env.u.cai.id, unit="Cái")
    env.db.add(parent)
    env.db.flush()
    _right, wrong, _item = _wrong(env)
    make_bom(env.db, parent, [line(env.jar, 1, env.u.cai, CONTAINER), line(env.hh, 1, env.u.cai, INTERMEDIATE)], base_unit=env.u.cai)
    _add_order(env, parent)
    assert env.check()["items"][0]["can_fix_label"] is False


def test_only_label_lines_and_valid_codes_are_accepted(env):  # noqa: F811
    _right, wrong, item = _wrong(env)
    jar_line = env.db.query(BomLine).filter_by(bom_id=wrong.id, line_role=1).one().id
    assert _fix(env, wrong, env.a, jar_line).status_code == 400
    assert _fix(env, wrong, env.hh, item["labels"][0]["line_id"]).status_code == 400
    env.a.is_active = False
    env.db.commit()
    assert _fix(env, wrong, env.a, item["labels"][0]["line_id"]).status_code == 400


def test_fix_needs_both_write_and_approve(env, world, client_as):  # noqa: F811
    _right, wrong, item = _wrong(env)
    for key, actions in (("a2", ("read", "write")), ("b1", ("read", "approve"))):
        client = bom_client(world, client_as, actions=actions, key=key)
        env.db.commit()
        assert _fix(env, wrong, env.a, item["labels"][0]["line_id"], client).status_code in (403, 404)
    assert _labels(env, wrong) == [("NH3", 1.0)]


# ── Bản sửa thay bản sai ────────────────────────────────────────────────────────
def test_revision_with_the_right_label_retires_the_wrong_bom(env):  # noqa: F811
    right, wrong, _item = _wrong(env)
    new = _revise(env, wrong, env.a)
    out = data(env.client.post(f"/api/boms/{new}/activate"))
    assert "replaced_retired" in [w["code"] for w in out["warnings"]]
    assert (_state(env, wrong.id), _state(env, new), _state(env, right.id)) == ((4, False), (3, False), (3, True))
    assert "nhãn khác tên" in env.db.get(Bom, wrong.id).note and env.check()["items"] == []


def test_default_flag_moves_to_the_revision(env):  # noqa: F811
    only = env.bom(env.b)
    env.db.commit()
    new = _revise(env, only, env.a)
    data(env.client.post(f"/api/boms/{new}/activate"))
    assert (_state(env, only.id), _state(env, new)) == ((4, False), (3, True))


@pytest.mark.parametrize("label, header", [
    (None, {}),                                                                        # nhãn giữ nguyên: bản cũ vẫn hiệu lực (duoc-CR-923)
    ("b", {"valid_from": (date.today() + timedelta(days=30)).isoformat()}),            # chưa tới ngày
])
def test_old_bom_stays_when_labels_match_or_revision_is_not_due(env, label, header):  # noqa: F811
    old = env.bom(env.a)
    env.db.commit()
    new = _revise(env, old, env.b if label else None, **header)
    data(env.client.post(f"/api/boms/{new}/activate"))
    assert _state(env, old.id) == (3, True) and _state(env, new) == (3, False)


def test_revision_that_introduces_a_wrong_label_does_not_retire_the_right_bom(env):  # noqa: F811
    old = env.bom(env.a)
    env.bom(env.a)
    env.db.commit()
    new = _revise(env, old, env.b)
    data(env.client.post(f"/api/boms/{new}/activate"))
    assert _state(env, old.id) == (3, True)
