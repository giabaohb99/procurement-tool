"""duoc-CR-811 P2 phần Sản phẩm, đợt B: `apply_attribute_filters` (T3) trên dữ liệu nhỏ — (S). Thời gian ba điều kiện (D3) đo ở MySQL."""
import pytest
from fastapi import HTTPException

from app.modules.product.model import Product
from app.modules.product_attribute.attribute_filter_service import AttributeFilter, apply_attribute_filters
from app.modules.product_attribute.model import AttributeOption, AttributeValue
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401
from test_san_pham_p2_tu_dien_cr811 import _attr, _units


def _codes(db, conditions):
    q = apply_attribute_filters(db, db.query(Product), conditions).order_by(Product.code)
    return [p.code for p in q]


def _set(db, p, attr, **cols):
    db.add(AttributeValue(source_type=1, source_id=p.id, attribute_id=attr.id, **cols))
    db.commit()


@pytest.fixture
def data(fk_db):
    u = _units(fk_db)
    neck = _attr(fk_db, "Cổ chai", 4, code="co_chai")
    vol = _attr(fk_db, "Dung tích", 2, code="dung_tich", unit_id=u["ML"].id)
    gan = _attr(fk_db, "Có ganty", 6, code="co_ganty")
    o28, o38 = (AttributeOption(attribute_id=neck.id, code=c, label=c, label_key=c) for c in ("28", "38"))
    fk_db.add_all([o28, o38])
    fk_db.commit()
    a, b, c_, d = (add_product(fk_db, code) for code in ("A", "B", "C", "D"))
    _set(fk_db, a, neck, value_option_id=o28.id); _set(fk_db, a, vol, value_num=500, value_unit_id=u["ML"].id); _set(fk_db, a, gan, value_num=1)    # noqa: E702
    _set(fk_db, b, neck, value_option_id=o38.id); _set(fk_db, b, vol, value_num=1000, value_unit_id=u["Lít"].id); _set(fk_db, b, gan, value_num=0)   # noqa: E702
    _set(fk_db, c_, neck, value_option_id=o28.id); _set(fk_db, c_, vol, value_num=2000)                                                              # noqa: E702
    return {"u": u, "neck": neck, "vol": vol, "gan": gan, "o28": o28, "o38": o38}


def test_option_in_matches_any_listed_option(fk_db, data):
    f = lambda *ids: [{"attribute_id": data["neck"].id, "kind": "option_in", "option_ids": list(ids)}]  # noqa: E731
    assert _codes(fk_db, f(data["o28"].id)) == ["A", "C"]
    assert _codes(fk_db, f(data["o28"].id, data["o38"].id)) == ["A", "B", "C"]
    assert _codes(fk_db, f(999)) == []


def test_range_is_converted_to_base_unit(fk_db, data):
    lit = data["u"]["Lít"].id
    rng = lambda **kw: [{"attribute_id": data["vol"].id, "kind": "num_between", **kw}]  # noqa: E731
    assert _codes(fk_db, rng(min=0.5, max=1, unit_id=lit)) == ["A", "B"]          # 0,5 l = 500 ml đến 1 l = 1000 ml, biên gồm cả hai đầu
    assert _codes(fk_db, rng(min=501, max=1999)) == ["B"]                         # mặc định đơn vị gốc ML
    assert _codes(fk_db, rng(min=1)) == ["A", "B", "C"]
    assert _codes(fk_db, rng(max=1.5, unit_id=lit)) == ["A", "B"]
    assert _codes(fk_db, rng(min=3000)) == []


def test_boolean_has_three_states_including_not_recorded(fk_db, data):
    f = lambda state: [{"attribute_id": data["gan"].id, "kind": "bool", "state": state}]  # noqa: E731
    assert _codes(fk_db, f("yes")) == ["A"]
    assert _codes(fk_db, f("no")) == ["B"]
    assert _codes(fk_db, f("unset")) == ["C", "D"]                                   # chưa ghi = không có dòng


def test_conditions_are_anded_and_do_not_multiply_rows(fk_db, data):
    cond = [{"attribute_id": data["neck"].id, "kind": "option_in", "option_ids": [data["o28"].id]},
            {"attribute_id": data["vol"].id, "kind": "num_between", "min": 1, "unit_id": data["u"]["Lít"].id},
            {"attribute_id": data["gan"].id, "kind": "bool", "state": "unset"}]
    assert _codes(fk_db, cond) == ["C"]                                              # 28, từ 1 l trở lên, chưa ghi ganty
    assert _codes(fk_db, []) == ["A", "B", "C", "D"]
    q = apply_attribute_filters(fk_db, fk_db.query(Product), cond[:1])
    assert q.count() == 2                                                            # không nối bảng giá trị nên không nhân dòng


def test_wrong_type_unit_or_unknown_attribute_is_400_and_shape_is_validated(fk_db, data):
    ml = data["u"]["ML"].id
    for bad in ({"attribute_id": data["vol"].id, "kind": "option_in", "option_ids": [1]},
                {"attribute_id": data["neck"].id, "kind": "bool", "state": "yes"},
                {"attribute_id": 987654, "kind": "bool", "state": "yes"},
                {"attribute_id": data["vol"].id, "kind": "num_between", "min": 1, "unit_id": data["u"]["Kg"].id},     # khác nhóm
                {"attribute_id": data["vol"].id, "kind": "num_between", "min": 1, "unit_id": 999999}):
        with pytest.raises(HTTPException) as e:
            _codes(fk_db, [bad])
        assert e.value.status_code == 400, bad
    cnt = _attr(fk_db, "Số nắp", 2, code="so_nap")                                   # số đếm không có đơn vị
    with pytest.raises(HTTPException):
        _codes(fk_db, [{"attribute_id": cnt.id, "kind": "num_between", "min": 1, "unit_id": ml}])
    from pydantic import ValidationError
    for bad in ({"attribute_id": 1, "kind": "option_in"}, {"attribute_id": 1, "kind": "num_between"}, {"attribute_id": 1, "kind": "bool"},
                {"attribute_id": 1, "kind": "bool", "state": "maybe"}, {"attribute_id": 1, "kind": "num_between", "min": -1}):
        with pytest.raises(ValidationError):
            AttributeFilter(**bad)
