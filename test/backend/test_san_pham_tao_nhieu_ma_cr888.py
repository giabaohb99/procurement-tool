"""duoc-CR-888: ô bắt buộc theo phân loại và tạo nhiều mã một lượt (S, SQLite có khóa ngoài)."""
import pytest

from app.modules.audit.model import AuditLog
from app.modules.catalog.model import ItemGroup
from app.modules.catalog.name_key import normalize_name_key
from app.modules.product.model import Product
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401

URL = "/api/products/batch"


@pytest.fixture
def ctx(fk_db):  # noqa: F811
    def attr(name, kind):
        a = Attribute(code=normalize_name_key(name).replace(" ", "_"), name=name, name_key=normalize_name_key(name), data_type=kind)
        fk_db.add(a)
        fk_db.flush()
        return a
    color, height, neck = attr("Màu sắc", 4), attr("Cao", 2), attr("Cổ chai", 1)
    red, blue = (AttributeOption(attribute_id=color.id, code=x, label=x, label_key=x, sort_order=0) for x in ("do", "xanh"))
    groups = [ItemGroup(code=f"ZG{i}", name=n) for i, n in enumerate(("Chai", "Nắp"))]
    fk_db.add_all([red, blue, *groups])
    fk_db.commit()
    return {"color": color.id, "height": height.id, "neck": neck.id, "red": red.id, "blue": blue.id, "chai": groups[0].id, "nap": groups[1].id}


def _row(ctx, code, option, height=20):
    return {"code": code, "name": f"Chai {code}", "items": [
        {"attribute_id": ctx["color"], "option_id": ctx[option]}, {"attribute_id": ctx["height"], "value": height},
        {"attribute_id": ctx["neck"], "value": "43"}]}


def _body(*rows, **base):
    return {"base": {"item_role": 1, "item_group": "Chai", "unit": "Cái", **base}, "rows": list(rows)}


def _codes(db):
    return {c for (c,) in db.query(Product.code)}


def _creator(world, client_as, actions=("read", "create", "write")):  # noqa: F811
    world.grant("a1", "product", "all", actions=actions)
    return client_as(world.actor("a1"))


def test_creates_every_code_with_shared_fields_and_own_attributes(world, client_as, fk_db, ctx):  # noqa: F811
    c = _creator(world, client_as)
    res = c.post(URL, json=_body(_row(ctx, " cht 01", "red"), _row(ctx, "CHT02", "blue", 25)))
    assert res.status_code in (200, 201), res.text
    rows = res.json()["data"]
    assert [r["code"] for r in rows] == ["CHT01", "CHT02"]
    products = fk_db.query(Product).filter(Product.id.in_([r["id"] for r in rows])).order_by(Product.code).all()
    assert {(p.item_group, p.unit, int(p.item_role)) for p in products} == {("Chai", "Cái", 1)}
    heights = [float(v.value_num) for p in products for v in fk_db.query(AttributeValue).filter_by(source_id=p.id, attribute_id=ctx["height"])]
    assert heights == [20, 25]
    assert fk_db.query(AuditLog).filter(AuditLog.entity == "product", AuditLog.action == "create",
                                        AuditLog.entity_id.in_([r["id"] for r in rows])).count() == 2


def test_one_bad_row_creates_nothing(world, client_as, fk_db, ctx):  # noqa: F811
    add_product(fk_db, "CHT02", "Chai cũ")
    fk_db.commit()
    c, before = _creator(world, client_as), _codes(fk_db)
    res = c.post(URL, json=_body(_row(ctx, "CHT01", "red"), _row(ctx, "cht02", "blue")))
    assert res.status_code == 400 and "CHT02" in res.text
    wrong = _row(ctx, "CHT04", "blue")
    wrong["items"][0]["option_id"] = 999999
    assert c.post(URL, json=_body(_row(ctx, "CHT03", "red"), wrong)).status_code == 400
    assert _codes(fk_db) == before


def test_rejects_repeated_codes_blank_names_and_too_many_rows(world, client_as, fk_db, ctx):  # noqa: F811
    c = _creator(world, client_as)
    assert c.post(URL, json=_body(_row(ctx, "CHT1", "red"), _row(ctx, "cht 1", "blue"))).status_code == 422
    assert c.post(URL, json=_body({"code": "A1", "name": "  "})).status_code == 422
    assert c.post(URL, json=_body({"code": "  ", "name": "x"})).status_code == 422
    assert c.post(URL, json=_body()).status_code == 422
    assert c.post(URL, json=_body(*[{"code": f"A{i}", "name": "x"} for i in range(31)])).status_code == 422


def test_attributes_need_the_write_right(world, client_as, fk_db, ctx):  # noqa: F811
    c = _creator(world, client_as, ("read", "create"))
    assert c.post(URL, json=_body(_row(ctx, "CHT01", "red"))).status_code == 403
    assert c.post(URL, json=_body({"code": "CHT01", "name": "Chai"})).status_code in (200, 201)


def test_reading_alone_cannot_create_or_check(world, client_as, ctx):  # noqa: F811
    c = _creator(world, client_as, ("read",))
    assert c.post(URL, json=_body({"code": "A1", "name": "x"})).status_code == 403
    assert c.post("/api/products/batch-check", json={"rows": []}).status_code == 403


def test_check_answers_row_by_row(world, client_as, fk_db, ctx):  # noqa: F811
    c = _creator(world, client_as)
    assert c.post(URL, json=_body(_row(ctx, "CHT01", "red"))).status_code in (200, 201)
    rows = [{k: v for k, v in _row(ctx, code, color).items() if k != "name"} for code, color in (("", "red"), ("cht01", "blue"), ("CHT09", "blue"))]
    res = c.post("/api/products/batch-check", json={"item_group": "Chai", "rows": [*rows, {"code": "", "items": []}]})
    assert res.status_code == 200, res.text
    out = res.json()["data"]
    assert [bool(r["taken"]) for r in out] == [False, True, False, False]
    assert [[s["code"] for s in r["similar"]] for r in out] == [["CHT01"], [], [], []]


def test_suggests_a_run_of_free_codes(world, client_as, fk_db, ctx):  # noqa: F811
    for n in (1, 2, 3, 5):
        add_product(fk_db, f"ZCH{n:04d}", "Chai").item_group = "Chai"
    add_product(fk_db, "ZCH0007", "Mã khác nhóm").item_group = "Nắp"
    fk_db.commit()
    c = _creator(world, client_as)
    data = c.get("/api/products/code-suggestion", params={"item_group": "Chai", "count": 3}).json()["data"]
    assert data["code"] == "ZCH0006" and data["codes"] == ["ZCH0006", "ZCH0008", "ZCH0009"]


def test_required_boxes_survive_reordering_and_are_copied(world, client_as, fk_db, ctx):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "approve"))
    c, url = client_as(world.actor("a1")), f"/api/item-groups/{ctx['chai']}/attributes"
    ids = [ctx["color"], ctx["height"]]
    required = lambda rows: [r["attribute_id"] for r in rows.json()["data"] if r["is_required"]]  # noqa: E731
    assert required(c.put(url, json={"attribute_ids": ids, "required_ids": [ctx["color"]]})) == [ctx["color"]]
    assert required(c.put(url, json={"attribute_ids": [*reversed(ids), ctx["neck"]]})) == [ctx["color"]]
    assert c.put(url, json={"attribute_ids": ids, "required_ids": [ctx["neck"]]}).status_code == 400
    listed = c.get("/api/attributes", params={"item_group_id": ctx["chai"]}).json()["data"]["items"]
    assert [a["id"] for a in listed if a["is_required"]] == [ctx["color"]]
    assert required(c.post(f"/api/item-groups/{ctx['nap']}/attributes/copy-from/{ctx['chai']}")) == [ctx["color"]]
    assert required(c.put(url, json={"attribute_ids": ids, "required_ids": []})) == []
