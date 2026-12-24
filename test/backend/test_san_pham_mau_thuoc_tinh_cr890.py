"""duoc-CR-890: mẫu thuộc tính — lưu, thay, xóa, quyền, và mẫu đi theo khi gộp lựa chọn (S, SQLite có khóa ngoài)."""
import pytest

from app.modules.product_attribute.model import AttributeTemplate
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_group, fk_db  # noqa: F401
from test_san_pham_quan_ly_thuoc_tinh_cr886 import _attr, _url

URL = "/api/attribute-templates"


def _login(world, client_as, key="a1", actions=("read", "write")):  # noqa: F811
    world.grant(key, "product", "all", actions=actions)
    return client_as(world.actor(key))


def _body(items, **over):
    return {"name": "Chai HDPE 500ml", "item_role": 1, "item_group": "Chai Hdpe", "items": items, **over}


def test_save_and_list_keeps_values_and_blank_boxes(fk_db, world, client_as):  # noqa: F811
    c = _login(world, client_as)
    add_group(fk_db, "Chai Hdpe")
    attr, (hdpe,) = _attr(fk_db, labels=("HDPE",))
    size, _ = _attr(fk_db, "Dung tích", data_type=2)
    note, _ = _attr(fk_db, "Ghi chú", data_type=1)
    items = [{"attribute_id": attr.id, "option_id": hdpe.id}, {"attribute_id": size.id, "value": 500}, {"attribute_id": note.id}]
    assert c.post(URL, json=_body(items)).json()["success"]
    row = c.get(URL).json()["data"][0]
    assert (row["name"], row["item_role"], row["item_group"], row["items"], row["can_manage"]) == (
        "Chai HDPE 500ml", 1, "Chai Hdpe", items, True)


def test_unknown_group_is_dropped_not_rejected(fk_db, world, client_as):  # noqa: F811
    c = _login(world, client_as)
    attr, _ = _attr(fk_db, data_type=1)
    assert c.post(URL, json=_body([{"attribute_id": attr.id}], item_group="Phân loại cũ")).json()["success"]
    assert c.get(URL).json()["data"][0]["item_group"] == ""


@pytest.mark.parametrize("extra", [{"value": "abc"}, {"option_id": 999}, {"value": 1, "option_id": 1}, {"clear": True}, {"unit_id": 1}])
def test_wrong_value_is_rejected(fk_db, world, client_as, extra):  # noqa: F811
    c = _login(world, client_as)
    attr, _ = _attr(fk_db, labels=("HDPE",))
    assert c.post(URL, json=_body([{"attribute_id": attr.id, **extra}])).status_code in (400, 422)
    assert fk_db.query(AttributeTemplate).count() == 0


def test_rejects_empty_repeated_unknown_and_stopped(fk_db, world, client_as):  # noqa: F811
    c = _login(world, client_as)
    attr, (hdpe,) = _attr(fk_db, labels=("HDPE",))
    one = {"attribute_id": attr.id, "option_id": hdpe.id}
    assert c.post(URL, json=_body([])).status_code == 422
    assert c.post(URL, json=_body([one, one])).status_code == 422
    assert c.post(URL, json=_body([{"attribute_id": 9999}])).status_code == 400
    assert c.post(URL, json=_body([one], name="   ")).status_code == 422
    hdpe.is_active = False
    fk_db.commit()
    assert c.post(URL, json=_body([one])).status_code == 400


def test_same_name_ignoring_accents_is_refused(fk_db, world, client_as):  # noqa: F811
    c = _login(world, client_as)
    attr, _ = _attr(fk_db, data_type=1)
    items = [{"attribute_id": attr.id}]
    assert c.post(URL, json=_body(items, name="Nhãn trắng")).status_code in (200, 201)
    res = c.post(URL, json=_body(items, name="nhan TRANG"))
    assert res.status_code == 400 and "Nhãn trắng" in res.text


def test_only_owner_or_manager_replaces_and_deletes(fk_db, world, client_as):  # noqa: F811
    attr, _ = _attr(fk_db, data_type=1)
    items = [{"attribute_id": attr.id}]
    template_id = _login(world, client_as, "a1").post(URL, json=_body(items)).json()["data"]["id"]
    other = _login(world, client_as, "a2")
    assert other.get(URL).json()["data"][0]["can_manage"] is False
    assert other.put(f"{URL}/{template_id}", json=_body(items)).status_code == 403
    assert other.delete(f"{URL}/{template_id}").status_code == 403
    manager = _login(world, client_as, "b1", ("read", "write", "approve"))
    changed = [{"attribute_id": attr.id, "value": "mới"}]
    assert manager.put(f"{URL}/{template_id}", json=_body(changed)).json()["success"]
    assert manager.get(URL).json()["data"][0]["items"] == changed
    assert manager.delete(f"{URL}/{template_id}").json()["success"]
    assert manager.delete(f"{URL}/{template_id}").status_code == 404


def test_reader_sees_but_cannot_save(fk_db, world, client_as):  # noqa: F811
    c = _login(world, client_as, "a1", ("read",))
    attr, _ = _attr(fk_db, data_type=1)
    assert c.get(URL).status_code == 200
    assert c.post(URL, json=_body([{"attribute_id": attr.id}])).status_code == 403


def test_merging_an_option_updates_templates(fk_db, world, client_as):  # noqa: F811
    c = _login(world, client_as, "a1", ("read", "write", "approve"))
    attr, (old, new) = _attr(fk_db, labels=("Nhựa PET", "PET"))
    c.post(URL, json=_body([{"attribute_id": attr.id, "option_id": old.id}]))
    new_id = new.id
    assert c.post(_url(attr, old), json={"target_option_id": new_id}).json()["success"]
    fk_db.expire_all()
    assert c.get(URL).json()["data"][0]["items"] == [{"attribute_id": attr.id, "option_id": new_id}]
