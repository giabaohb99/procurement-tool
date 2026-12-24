"""duoc-CR-888: ô bắt buộc theo phân loại (S, SQLite có khóa ngoài)."""
import pytest

from app.modules.catalog.model import ItemGroup
from app.modules.catalog.name_key import normalize_name_key
from app.modules.product_attribute.model import Attribute, AttributeOption
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import fk_db  # noqa: F401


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
