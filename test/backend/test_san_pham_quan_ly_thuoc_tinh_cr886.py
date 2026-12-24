"""duoc-CR-886: màn quản lý thuộc tính — số mã đang dùng, chi tiết một thuộc tính, gộp lựa chọn (S, SQLite có khóa ngoài)."""
from sqlalchemy import event

from app.modules.audit.model import AuditLog
from app.modules.catalog.name_key import normalize_name_key
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue, ItemGroupAttribute
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_group, add_product, fk_db  # noqa: F401


def _client(world, client_as, actions=("read", "write", "approve"), key="a1"):  # noqa: F811
    world.grant(key, "product", "all", actions=actions)
    return client_as(world.actor(key))


def _attr(db, name="Chất liệu", labels=(), data_type=4):
    key = normalize_name_key(name)
    attr = Attribute(code=key.replace(" ", "_"), name=name, name_key=key, data_type=data_type)
    db.add(attr)
    db.flush()
    opts = [AttributeOption(attribute_id=attr.id, code=f"o{i}", label=x, label_key=normalize_name_key(x), sort_order=i)
            for i, x in enumerate(labels)]
    db.add_all(opts)
    db.commit()
    return attr, opts


def _use(db, attr, option_id, *product_ids):
    db.add_all([AttributeValue(source_type=1, source_id=p, attribute_id=attr.id, value_option_id=option_id) for p in product_ids])
    db.commit()


def _url(attr, option):
    return f"/api/attributes/{attr.id}/options/{option.id}/merge"


def test_usage_counts_distinct_products_and_lists_groups(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    attr, (pet, hdpe) = _attr(fk_db, labels=("PET", "HDPE"))
    unused, _ = _attr(fk_db, "Màu")
    _use(fk_db, attr, pet.id, 1, 2)
    _use(fk_db, attr, hdpe.id, 2)                     # dữ liệu cũ: một mã hai dòng, vẫn đếm là một mã
    group = add_group(fk_db, "Chai nhựa")
    fk_db.add(ItemGroupAttribute(item_group_id=group.id, attribute_id=attr.id))
    fk_db.commit()
    rows = {r["attribute_id"]: r for r in c.get("/api/attributes/usage").json()["data"]}
    assert rows[attr.id] == {"attribute_id": attr.id, "product_count": 2, "groups": [{"id": group.id, "name": group.name}],
                             "top_options": ["PET", "HDPE"]}
    assert unused.id not in rows


def test_usage_query_count_is_fixed(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)

    def count():
        c.get("/api/attributes/usage")
        seen = []
        hook = lambda *a, **k: seen.append(1)  # noqa: E731
        event.listen(fk_db.get_bind(), "before_cursor_execute", hook)
        try:
            assert c.get("/api/attributes/usage").status_code == 200
        finally:
            event.remove(fk_db.get_bind(), "before_cursor_execute", hook)
        return len(seen)

    before = count()
    for i in range(12):
        attr, opts = _attr(fk_db, f"Ô {i}", ("A",))
        _use(fk_db, attr, opts[0].id, 1, 2, 3)
    assert count() == before


def test_detail_has_counts_per_option_and_404(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, actions=("read",))
    attr, (pet, hdpe) = _attr(fk_db, labels=("PET", "HDPE"))
    _use(fk_db, attr, pet.id, 1, 2, 3)
    data = c.get(f"/api/attributes/{attr.id}").json()["data"]
    assert data["product_count"] == 3 and data["groups"] == []
    assert {o["label"]: o["product_count"] for o in data["options"]} == {"PET": 3, "HDPE": 0}
    assert c.get("/api/attributes/99999").status_code == 404


def test_merge_moves_products_drops_duplicates_and_logs_once(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    attr, (pet, chai_pet) = _attr(fk_db, labels=("PET", "Chai Pet"))
    _use(fk_db, attr, pet.id, 1)
    _use(fk_db, attr, chai_pet.id, 1, 2, 3)           # mã 1 có cả hai dòng: không được vấp khóa duy nhất
    attr_id, pet_id, old_id = attr.id, pet.id, chai_pet.id
    res = c.post(_url(attr, chai_pet), json={"target_option_id": pet_id})
    assert res.status_code == 200 and res.json()["data"] == {"moved": 3}, res.text
    fk_db.expire_all()
    values = fk_db.query(AttributeValue).filter_by(attribute_id=attr_id).all()
    assert sorted((v.source_id, v.value_option_id) for v in values) == [(1, pet_id), (2, pet_id), (3, pet_id)]
    assert fk_db.get(AttributeOption, old_id) is None
    logs = fk_db.query(AuditLog).filter_by(entity="attribute", entity_id=attr_id, action="attribute_change").all()
    assert len(logs) == 1 and "Chai Pet" in logs[0].message and "3 mã" in logs[0].message


def test_merge_rejects_self_stopped_foreign_and_changes_nothing(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    attr, (a, b) = _attr(fk_db, labels=("A", "B"))
    other, (x,) = _attr(fk_db, "Màu", ("X",))
    _use(fk_db, attr, a.id, 1)
    b.is_active = False
    fk_db.commit()
    url = _url(attr, a)
    assert c.post(url, json={"target_option_id": a.id}).status_code == 400
    assert c.post(url, json={"target_option_id": b.id}).status_code == 400
    assert c.post(url, json={"target_option_id": x.id}).status_code == 404
    assert c.post(url, json={}).status_code == 422
    assert fk_db.query(AttributeValue).filter_by(value_option_id=a.id).count() == 1


def test_merge_needs_approve(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, actions=("read", "write"))
    attr, (a, b) = _attr(fk_db, labels=("A", "B"))
    assert c.post(_url(attr, a), json={"target_option_id": b.id}).status_code == 403


def test_products_of_attribute_filter_search_and_page(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, actions=("read",))
    attr, (pet, hdpe) = _attr(fk_db, labels=("PET", "HDPE"))
    a, b, z = (add_product(fk_db, code, name) for code, name in (("A1", "Chai tròn"), ("B1", "Chai 100%"), ("Z1", "Không dùng")))
    _use(fk_db, attr, pet.id, a.id, b.id)
    _use(fk_db, attr, hdpe.id, b.id)                  # dữ liệu cũ hai dòng: B1 vẫn chỉ hiện một lần
    url = f"/api/attributes/{attr.id}/products"
    get = lambda **params: c.get(url, params=params).json()["data"]  # noqa: E731
    assert [(r["code"], r["value"]["option_label"]) for r in get()["items"]] == [("A1", "PET"), ("B1", "PET")]
    only = get(option_id=hdpe.id)
    assert only["total"] == 1 and only["items"][0]["value"]["option_label"] == "HDPE"
    assert [r["code"] for r in get(q="0%")["items"]] == ["B1"]          # ký tự % là chữ, không phải ký tự đại diện
    assert get(q="_")["total"] == 0
    second = get(page=2, page_size=1)
    assert second["total"] == 2 and [r["code"] for r in second["items"]] == ["B1"]
    assert c.get("/api/attributes/99999/products").status_code == 404
    assert z.code not in {r["code"] for r in get()["items"]}


def test_products_of_attribute_need_product_read(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, actions=("print",))
    attr, _ = _attr(fk_db)
    assert c.get(f"/api/attributes/{attr.id}/products").status_code == 403
