"""duoc-CR-915 (A6, B02): `GET /api/product-attributes/search` tra mã theo thuộc tính trong một phân loại — (S) SQLite.

Khóa: quyền, phân loại bắt buộc, ba loại điều kiện, đổi đơn vị, xếp, phân trang không lặp, chuỗi điều kiện hỏng không thành 500, và
số truy vấn không tăng theo số mã.
"""
import json

import pytest
from sqlalchemy import event

from app.modules.product_attribute.model import AttributeOption, AttributeValue, ItemGroupAttribute
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_brand, add_group, add_product, fk_db  # noqa: F401
from test_san_pham_p2_tu_dien_cr811 import _attr, _client, _units

URL = "/api/product-attributes/search"


def _set(db, product, attr, **cols):
    db.add(AttributeValue(source_type=1, source_id=product.id, attribute_id=attr.id, **cols))
    db.commit()


class Data:
    pass


@pytest.fixture
def d(fk_db):  # noqa: F811
    x, u = Data(), _units(fk_db)
    x.u, x.db = u, fk_db
    x.group, x.other = add_group(fk_db, "Chai"), add_group(fk_db, "Nhãn")
    x.neck = _attr(fk_db, "Cổ chai", 4, code="co_chai")
    x.vol = _attr(fk_db, "Dung tích", 2, code="dung_tich", unit_id=u["ML"].id)
    x.gan = _attr(fk_db, "Có ganty", 6, code="co_ganty")
    x.foreign = _attr(fk_db, "Khổ giấy", 2, code="kho_giay")
    x.o28, x.o38 = (AttributeOption(attribute_id=x.neck.id, code=c, label=c, label_key=c) for c in ("28", "38"))
    fk_db.add_all([x.o28, x.o38])
    fk_db.add_all([ItemGroupAttribute(item_group_id=x.group.id, attribute_id=a.id, sort_order=i) for i, a in enumerate((x.neck, x.vol, x.gan))])
    fk_db.commit()
    x.brand = add_brand(fk_db)
    x.a = add_product(fk_db, "A", "Chai trắng", item_group_id=x.group.id, brand_id=x.brand.id)
    x.b = add_product(fk_db, "B", "Chai xanh", item_group_id=x.group.id, biz_status=2)
    x.c = add_product(fk_db, "C", "Chai cũ", item_group="Chai")          # mã cũ: phân loại chỉ là chữ
    x.d = add_product(fk_db, "D", "Nhãn trắng", item_group_id=x.other.id)
    _set(fk_db, x.a, x.neck, value_option_id=x.o28.id)
    _set(fk_db, x.a, x.vol, value_num=500, value_unit_id=u["ML"].id)
    _set(fk_db, x.a, x.gan, value_num=1)
    _set(fk_db, x.b, x.neck, value_option_id=x.o38.id)
    _set(fk_db, x.b, x.vol, value_num=1000, value_unit_id=u["Lít"].id)
    _set(fk_db, x.b, x.gan, value_num=0)
    _set(fk_db, x.d, x.vol, value_num=500)
    return x


def _get(c, d, conditions=None, **params):
    if conditions is not None:
        params["conditions"] = conditions if isinstance(conditions, str) else json.dumps(conditions)
    return c.get(URL, params={"item_group_id": d.group.id, **params})


def _codes(res):
    assert res.status_code == 200, res.text
    return [i["code"] for i in res.json()["data"]["items"]]


def test_needs_product_read_and_an_item_group(world, client_as, d):  # noqa: F811
    world.grant("a2", "supplier", "all", actions=("read",))
    assert _get(client_as(world.actor("a2")), d).status_code == 403
    c = _client(world, client_as)
    assert c.get(URL).status_code == 422
    assert _get(c, d, item_group_id=0).status_code == 422
    assert _get(c, d, item_group_id=999999).status_code == 400


def test_group_only_lists_its_products_including_text_only_legacy_ones(world, client_as, d):  # noqa: F811
    c = _client(world, client_as)
    assert _codes(_get(c, d)) == ["A", "B", "C"]
    assert _codes(_get(c, d, sort_dir="desc")) == ["C", "B", "A"]


def test_row_carries_values_brand_and_status(world, client_as, d):  # noqa: F811
    items = _get(_client(world, client_as), d).json()["data"]["items"]
    first, second, third = items
    assert (first["brand_name"], first["biz_status_label"]) == ("IDA", "Đang dùng")
    assert first["values"][str(d.neck.id)]["option_label"] == "28"
    assert first["values"][str(d.gan.id)] == {"flag": True}
    liter = second["values"][str(d.vol.id)]
    assert (float(liter["input_number"]), liter["unit_name"]) == (1.0, "Lít")      # hiện theo đơn vị người nhập
    assert third["values"] == {} and third["brand_name"] == ""


def test_three_kinds_of_conditions_and_unit_conversion(world, client_as, d):  # noqa: F811
    c = _client(world, client_as)
    lit = d.u["Lít"].id
    assert _codes(_get(c, d, [{"attribute_id": d.neck.id, "kind": "option_in", "option_ids": [d.o28.id, d.o38.id]}])) == ["A", "B"]
    vol = {"attribute_id": d.vol.id, "kind": "num_between", "unit_id": lit}
    assert _codes(_get(c, d, [{**vol, "min": 0.5, "max": 0.9}])) == ["A"]
    for state, want in (("yes", ["A"]), ("no", ["B"]), ("unset", ["C"])):
        assert _codes(_get(c, d, [{"attribute_id": d.gan.id, "kind": "bool", "state": state}])) == want
    both = [{**vol, "min": 0.1}, {"attribute_id": d.gan.id, "kind": "bool", "state": "no"}]
    assert _codes(_get(c, d, both)) == ["B"]


def test_brand_status_and_word_search(world, client_as, d):  # noqa: F811
    c = _client(world, client_as)
    assert _codes(_get(c, d, brand_id=d.brand.id)) == ["A"]
    assert _codes(_get(c, d, brand_id=-1)) == ["B", "C"]                            # dùng chung, không gắn thương hiệu
    assert _codes(_get(c, d, biz_status=2)) == ["B"]
    assert _codes(_get(c, d, q="trang chai")) == ["A"]


def test_sorts_by_filtered_number_only(world, client_as, d):  # noqa: F811
    c = _client(world, client_as)
    key, cond = f"attr_{d.vol.id}", [{"attribute_id": d.vol.id, "kind": "num_between", "min": 0}]
    assert _codes(_get(c, d, cond, sort_by=key, sort_dir="desc")) == ["B", "A"]
    assert _codes(_get(c, d, cond, sort_by=key)) == ["A", "B"]
    assert _get(c, d, sort_by=key).status_code == 422                               # chưa lọc thì không xếp được
    assert _get(c, d, cond, sort_by="name").status_code == 422


def test_paging_with_equal_values_never_repeats_or_drops_a_row(world, client_as, d):  # noqa: F811
    for i in range(7):
        _set(d.db, add_product(d.db, f"P{i}", item_group_id=d.group.id), d.vol, value_num=250)
    c, seen = _client(world, client_as), []
    cond = [{"attribute_id": d.vol.id, "kind": "num_between", "max": 300}]
    for page in (1, 2, 3):
        res = _get(c, d, cond, sort_by=f"attr_{d.vol.id}", page=page, page_size=3)
        assert res.json()["data"]["total"] == 7
        seen += _codes(res)
    assert sorted(seen) == [f"P{i}" for i in range(7)]


@pytest.mark.parametrize("raw", ["{", "{}", "[1]", "null", "[" * 3000, '[{"attribute_id":1}]', '[{"attribute_id":"x","kind":"bool","state":"yes"}]',
                                 '[{"attribute_id":1,"kind":"num_between"}]', '[{"attribute_id":1,"kind":"num_between","min":NaN}]',
                                 '[{"attribute_id":1,"kind":"num_between","min":5,"max":1}]',
                                 '[{"attribute_id":99999999999999999999999,"kind":"bool","state":"yes"}]', "x" * 4001,
                                 json.dumps([{"attribute_id": i, "kind": "bool", "state": "yes"} for i in range(16)]),
                                 json.dumps([{"attribute_id": 1, "kind": "bool", "state": "yes"}] * 2)])
def test_broken_conditions_are_422_not_500(world, client_as, d, raw):  # noqa: F811
    assert _get(_client(world, client_as), d, raw).status_code == 422


def test_wrong_type_foreign_attribute_or_unit_is_400(world, client_as, d):  # noqa: F811
    c = _client(world, client_as)
    for bad in ({"attribute_id": d.vol.id, "kind": "bool", "state": "yes"},
                {"attribute_id": d.foreign.id, "kind": "num_between", "min": 1},     # không thuộc bộ của phân loại
                {"attribute_id": d.vol.id, "kind": "num_between", "min": 1, "unit_id": d.u["Kg"].id}):
        assert _get(c, d, [bad]).status_code == 400, bad


def test_query_count_does_not_grow_with_rows(world, client_as, d):  # noqa: F811
    c = _client(world, client_as)
    cond = [{"attribute_id": d.vol.id, "kind": "num_between", "min": 0, "unit_id": d.u["Lít"].id}]

    def count():
        d.db.expire_all()
        hits = []
        listener = lambda *a: hits.append(a[2])  # noqa: E731
        event.listen(d.db.get_bind(), "before_cursor_execute", listener)
        try:
            assert _get(c, d, cond, page_size=100).status_code == 200
        finally:
            event.remove(d.db.get_bind(), "before_cursor_execute", listener)
        return len(hits)

    count()
    few = count()
    for i in range(30):
        _set(d.db, add_product(d.db, f"Q{i:02}", item_group_id=d.group.id, brand_id=d.brand.id), d.vol, value_num=i + 1, value_unit_id=d.u["ML"].id)
    assert count() == few


GROUPS_URL = "/api/product-attributes/search-groups"


def test_groups_count_products_like_the_search_does(world, client_as, d):  # noqa: F811
    c = _client(world, client_as)
    items = {i["name"]: i for i in c.get(GROUPS_URL).json()["data"]["items"]}
    assert items["Chai"]["product_count"] == 3 == len(_codes(_get(c, d)))          # kể cả mã cũ chỉ ghi phân loại bằng chữ
    assert items["Chai"]["filled_count"] == 2
    assert items["Chai"]["attribute_names"] == ["Cổ chai", "Dung tích", "Có ganty"]
    #  Nhãn có một mã mang giá trị, nhưng thuộc tính đó không thuộc bộ của Nhãn nên không tính.
    assert (items["Nhãn"]["product_count"], items["Nhãn"]["filled_count"], items["Nhãn"]["attribute_names"]) == (1, 0, [])


def test_groups_hide_retired_ones_without_products(world, client_as, d):  # noqa: F811
    empty = add_group(d.db, "Hết dùng")
    empty.is_active = d.group.is_active = False
    d.db.commit()
    names = [i["name"] for i in _client(world, client_as).get(GROUPS_URL).json()["data"]["items"]]
    assert "Chai" in names and "Hết dùng" not in names


def test_groups_need_product_read_and_keep_a_fixed_query_count(world, client_as, d):  # noqa: F811
    world.grant("a2", "supplier", "all", actions=("read",))
    assert client_as(world.actor("a2")).get(GROUPS_URL).status_code == 403
    c = _client(world, client_as)

    def count():
        d.db.expire_all()
        hits = []
        listener = lambda *a: hits.append(a[2])  # noqa: E731
        event.listen(d.db.get_bind(), "before_cursor_execute", listener)
        try:
            assert c.get(GROUPS_URL).status_code == 200
        finally:
            event.remove(d.db.get_bind(), "before_cursor_execute", listener)
        return len(hits)

    count()
    few = count()
    for i in range(10):
        add_product(d.db, f"G{i:02}", item_group_id=add_group(d.db, f"Nhóm {i}").id)
    assert count() == few


@pytest.mark.parametrize("typed, expected", [
    ("cổ 28", ["A"]), ("co chai 28", ["A"]), ("cổ 280", []),
    ("500ml", ["A", "D"]), ("0,5 lít", ["A", "D"]), ("1 lít", ["B"]), ("1.000ml", ["B"]),
    ("chai cổ 38 1l", ["B"]), ("chai cổ 28 1l", []),
    ("có ganty", ["A"]), ("chai trắng", ["A"]), ("chai", ["A", "B", "C"]),
    ("%", []), ("1.2.3", []), ("x" * 100, []),
])
def test_free_text_searches_attributes_groups_and_names_without_a_group(world, client_as, d, typed, expected):  # noqa: F811
    res = _client(world, client_as).get(URL, params={"q": typed})
    assert sorted(_codes(res)) == expected


def test_free_text_puts_declared_attributes_before_plain_text_hits(world, client_as, d):  # noqa: F811
    add_product(d.db, "0-28", "Mã chỉ trùng chữ 28")
    c = _client(world, client_as)
    assert _codes(c.get(URL, params={"q": "28"})) == ["A", "0-28"]
    assert _codes(c.get(URL, params={"q": "28", "sort_by": "code"})) == ["0-28", "A"]


def test_free_text_finds_names_that_were_never_declared(world, client_as, d):  # noqa: F811
    add_product(d.db, "N1", "Nắp dùng chung cổ 28 đỏ")
    assert sorted(_codes(_client(world, client_as).get(URL, params={"q": "cổ 28"}))) == ["A", "N1"]


def test_free_text_needs_words_or_a_group_and_a_group_for_conditions(world, client_as, d):  # noqa: F811
    c = _client(world, client_as)
    assert c.get(URL, params={"q": "  "}).status_code == 422
    cond = json.dumps([{"attribute_id": d.gan.id, "kind": "bool", "state": "yes"}])
    assert c.get(URL, params={"q": "chai", "conditions": cond}).status_code == 400
