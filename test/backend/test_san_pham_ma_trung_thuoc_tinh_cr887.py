"""duoc-CR-887: dò mã đã có trùng bộ thuộc tính trước khi tạo mã mới (S, SQLite có khóa ngoài)."""
import pytest

from app.modules.catalog.name_key import normalize_name_key
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401

URL = "/api/products/similar"


@pytest.fixture
def bottle(fk_db):  # noqa: F811
    """Mã chai PET, cao 20, có ganty; và hàm dựng thân gọi."""
    def attr(name, kind):
        a = Attribute(code=normalize_name_key(name).replace(" ", "_"), name=name, name_key=normalize_name_key(name), data_type=kind)
        fk_db.add(a)
        fk_db.flush()
        return a
    material, height, flag = attr("Chất liệu", 4), attr("Cao", 2), attr("Có ganty", 6)
    pet, hdpe = (AttributeOption(attribute_id=material.id, code=x, label=x, label_key=x.lower(), sort_order=0) for x in ("PET", "HDPE"))
    fk_db.add_all([pet, hdpe])
    product = add_product(fk_db, "CPT0001", "Chai PET")
    product.item_group, product.brand_id = "Chai", None
    fk_db.flush()
    values = ((material, {"value_option_id": pet.id}), (height, {"value_num": 20}), (flag, {"value_num": 1}))
    fk_db.add_all([AttributeValue(source_type=1, source_id=product.id, attribute_id=a.id, **v) for a, v in values])
    fk_db.commit()
    ids = {"m": material.id, "h": height.id, "f": flag.id, "pet": pet.id, "hdpe": hdpe.id}

    def body(option="pet", height_value=20, **over):
        return {"item_group": "Chai", "items": [{"attribute_id": ids["m"], "option_id": ids[option]},
                                                {"attribute_id": ids["h"], "value": height_value},
                                                {"attribute_id": ids["f"], "value": True}], **over}
    return product, body


def _codes(res):
    assert res.status_code == 200, res.text
    return [r["code"] for r in res.json()["data"]]


def test_finds_only_an_exact_match(world, client_as, bottle):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read",))
    c, (_, body) = client_as(world.actor("a1")), bottle
    assert _codes(c.post(URL, json=body())) == ["CPT0001"]
    assert _codes(c.post(URL, json=body("hdpe"))) == []
    assert _codes(c.post(URL, json=body(height_value=21))) == []
    assert _codes(c.post(URL, json=body(item_group="Nắp"))) == []
    assert _codes(c.post(URL, json=body(hh_code="HH0001"))) == []
    assert _codes(c.post(URL, json=body(brand_id=999))) == []


def test_too_few_attributes_say_nothing(world, client_as, bottle):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read",))
    c, (_, body) = client_as(world.actor("a1")), bottle
    two = body()
    two["items"][2] = {"attribute_id": two["items"][2]["attribute_id"], "clear": True}
    assert _codes(c.post(URL, json=two)) == []
    assert _codes(c.post(URL, json=body(items=[]))) == []


def test_bad_values_and_permission(world, client_as, bottle):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read",))
    c, (_, body) = client_as(world.actor("a1")), bottle
    assert c.post(URL, json=body(height_value="cao")).status_code == 400
    assert c.post(URL, json=body(item_group="x" * 151)).status_code == 422
    world.grant("b1", "product", "all", actions=("print",))
    assert client_as(world.actor("b1")).post(URL, json=body()).status_code == 403
