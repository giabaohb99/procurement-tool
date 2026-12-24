"""duoc-CR-811 P2 phần Sản phẩm, đợt B: giá trị thuộc tính của một mã (C17), quyền, phạm vi, nhật ký, số truy vấn — (S) SQLite có khóa ngoài.

Làm tròn nửa lên trên MySQL, tràn sau đổi đơn vị và hai luồng đổi lựa chọn là ca (M) ở `scripts/kiem_san_pham_p2_gia_tri_mysql.py`.
"""
from decimal import Decimal

import pytest
from pydantic import ValidationError
from sqlalchemy import event

from app.modules.audit.model import AuditLog
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue, ItemGroupAttribute
from app.modules.product_attribute.schema import AttributeValueInput, AttributeValuesPatch
from app.modules.product_attribute.unit_conversion import from_base_value, round_half_up, to_base_value
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_group, add_product, fk_db  # noqa: F401
from test_san_pham_p2_tu_dien_cr811 import _attr, _units

RW = ("read", "write")


def _client(world, client_as, actions=RW, key="a1", scope="all"):  # noqa: F811
    world.grant(key, "product", scope, actions=actions)
    return client_as(world.actor(key))


def _opt(db, attr, label, **over):
    row = AttributeOption(attribute_id=attr.id, code=over.pop("code", label.lower()), label=label, label_key=label.lower(), **over)
    db.add(row)
    db.commit()
    return row


def _patch(c, pid, *items):
    return c.patch(f"/api/products/{pid}/attributes", json={"items": list(items)})


def _rows(db, pid, attr=None):
    q = db.query(AttributeValue).filter_by(source_type=1, source_id=pid)
    return (q.filter_by(attribute_id=attr.id) if attr is not None else q).all()


def _world(db):
    """Mã P1 cùng bốn thuộc tính: Dung tích (số, ML), Ghi chú (chữ), Cổ chai (chọn), Có ganty (có / không), Số lượng (số đếm)."""
    u = _units(db)
    attrs = {
        "vol": _attr(db, "Dung tích", 2, code="dung_tich", unit_id=u["ML"].id),
        "note": _attr(db, "Ghi chú", 1, code="ghi_chu"),
        "neck": _attr(db, "Cổ chai", 4, code="co_chai"),
        "gan": _attr(db, "Có ganty", 6, code="co_ganty"),
        "cnt": _attr(db, "Số nắp", 2, code="so_nap"),
    }
    return u, attrs, add_product(db, "CHAI1")


# ── Đổi đơn vị (C17) ────────────────────────────────────────────────────────────
def test_one_litre_is_stored_as_1000_ml_and_shown_back_as_one_litre(fk_db, world, client_as):  # noqa: F811
    u, a, p = _world(fk_db)
    c = _client(world, client_as)
    res = _patch(c, p.id, {"attribute_id": a["vol"].id, "value": 1, "unit_id": u["Lít"].id})
    assert res.status_code == 200, res.text
    row = _rows(fk_db, p.id, a["vol"])[0]
    assert Decimal(str(row.value_num)) == 1000 and row.value_unit_id == u["Lít"].id
    item = next(i for i in res.json()["data"]["items"] if i["id"] == a["vol"].id)
    assert item["value"]["number"] == 1000 and item["value"]["input_number"] == 1 and item["value"]["unit_name"] == "Lít"
    # đổi sang ML (đơn vị gốc, mặc định khi thiếu unit_id): cùng một dòng, hiện lại 250 ml
    assert _patch(c, p.id, {"attribute_id": a["vol"].id, "value": 250}).status_code == 200
    rows = _rows(fk_db, p.id, a["vol"])
    assert len(rows) == 1 and Decimal(str(rows[0].value_num)) == 250 and rows[0].value_unit_id == u["ML"].id


@pytest.mark.parametrize("src,dst,factor", [("Lít", "ML", 1000), ("Kg", "Gram", 1000), ("Tấn", "Gram", 1_000_000), ("m", "mm", 1000),
                                            ("cm", "mm", 10), ("ML", "ML", 1), ("Gram", "Gram", 1)])
def test_conversion_table_for_every_standard_pair_of_same_group(fk_db, src, dst, factor):
    u = _units(fk_db)
    assert to_base_value(Decimal("2"), u[src], u[dst]) == 2 * factor
    assert from_base_value(Decimal(2 * factor), u[dst], u[src]) == 2


def test_other_group_unit_or_missing_factor_is_400(fk_db, world, client_as):  # noqa: F811
    u, a, p = _world(fk_db)
    c = _client(world, client_as)
    for unit in (u["Kg"], u["m"]):                                               # khác nhóm với ML
        res = _patch(c, p.id, {"attribute_id": a["vol"].id, "value": 1, "unit_id": unit.id})
        assert res.status_code == 400 and "khác nhóm" in res.json()["error"]["message"], unit.name
    res = _patch(c, p.id, {"attribute_id": a["vol"].id, "value": 1, "unit_id": u["Cái"].id})   # nhóm đếm, không hệ số
    assert res.status_code == 400
    assert _patch(c, p.id, {"attribute_id": a["vol"].id, "value": 1, "unit_id": 999999}).status_code == 400
    # thuộc tính không có đơn vị (số đếm): gửi đơn vị là 400
    assert _patch(c, p.id, {"attribute_id": a["cnt"].id, "value": 4, "unit_id": u["ML"].id}).status_code == 400
    assert _patch(c, p.id, {"attribute_id": a["cnt"].id, "value": 4}).status_code == 200
    # đơn vị thuộc đúng nhóm nhưng bị xóa hệ số: 400, không 500
    u["Lít"].factor_to_base = None
    fk_db.commit()
    res = _patch(c, p.id, {"attribute_id": a["vol"].id, "value": 1, "unit_id": u["Lít"].id})
    assert res.status_code == 400 and "hệ số" in res.json()["error"]["message"]
    assert _rows(fk_db, p.id, a["vol"]) == []


def test_rounding_is_half_up_and_range_checked_after_conversion(fk_db):
    u = _units(fk_db)
    assert round_half_up(Decimal("0.00005")) == Decimal("0.0001")           # nửa chẵn sẽ ra 0.0000
    assert round_half_up(Decimal("0.00015")) == Decimal("0.0002")
    assert round_half_up(Decimal("0.00004")) == Decimal("0.0000")
    assert to_base_value(0.00005, u["ML"], u["ML"]) == Decimal("0.0001")    # số thực 5e-05 qua chuỗi nên không lệch nhị phân
    assert to_base_value(Decimal("0.00015"), u["Lít"], u["ML"]) == Decimal("0.1500")
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as e:
        to_base_value(10 ** 9, u["Tấn"], u["Gram"])                          # 10^15 Gram: MySQL sẽ báo 1264
    assert e.value.status_code == 400
    assert to_base_value(99_999_999, u["Tấn"], u["Gram"]) == 99_999_999 * 1_000_000


def test_huge_ton_value_is_400_not_500_through_api(fk_db, world, client_as):  # noqa: F811
    u = _units(fk_db)
    a = _attr(fk_db, "Khối lượng", 2, code="khoi_luong", unit_id=u["Gram"].id)
    p = add_product(fk_db, "NANG")
    res = _patch(_client(world, client_as), p.id, {"attribute_id": a.id, "value": 10 ** 9, "unit_id": u["Tấn"].id})
    assert res.status_code == 400 and "vượt giới hạn" in res.json()["error"]["message"]


# ── Các kiểu còn lại ────────────────────────────────────────────────────────────
def test_text_value_trims_and_updates_in_place(fk_db, world, client_as):  # noqa: F811
    _, a, p = _world(fk_db)
    c = _client(world, client_as)
    assert _patch(c, p.id, {"attribute_id": a["note"].id, "value": "  Cổ 28  "}).status_code == 200
    assert _patch(c, p.id, {"attribute_id": a["note"].id, "value": "Cổ 38"}).status_code == 200
    rows = _rows(fk_db, p.id, a["note"])
    assert [r.value_text for r in rows] == ["Cổ 38"]
    assert _patch(c, p.id, {"attribute_id": a["note"].id, "value": 5}).status_code == 400      # sai kiểu


def test_choice_keeps_one_row_and_updates_option_in_place(fk_db, world, client_as):  # noqa: F811
    _, a, p = _world(fk_db)
    c = _client(world, client_as)
    o1, o2 = _opt(fk_db, a["neck"], "28"), _opt(fk_db, a["neck"], "38")
    assert _patch(c, p.id, {"attribute_id": a["neck"].id, "option_id": o1.id}).status_code == 200
    first = _rows(fk_db, p.id, a["neck"])[0].id
    res = _patch(c, p.id, {"attribute_id": a["neck"].id, "option_id": o2.id})
    rows = _rows(fk_db, p.id, a["neck"])
    assert len(rows) == 1 and rows[0].id == first and rows[0].value_option_id == o2.id
    item = next(i for i in res.json()["data"]["items"] if i["id"] == a["neck"].id)
    assert item["value"] == {"option_id": o2.id, "option_label": "38"}
    assert _patch(c, p.id, {"attribute_id": a["neck"].id, "value": "38"}).status_code == 400    # kiểu chọn phải gửi option_id


def test_choice_rejects_other_attribute_inactive_option_and_cleans_legacy_duplicates(fk_db, world, client_as):  # noqa: F811
    u, a, p = _world(fk_db)
    c = _client(world, client_as)
    other = _attr(fk_db, "Màu", 4, code="mau")
    foreign, dead, ok = _opt(fk_db, other, "Đỏ"), _opt(fk_db, a["neck"], "Cũ", is_active=False), _opt(fk_db, a["neck"], "28")
    for oid in (foreign.id, dead.id, 987654):
        assert _patch(c, p.id, {"attribute_id": a["neck"].id, "option_id": oid}).status_code == 400, oid
    assert _rows(fk_db, p.id) == []
    # dữ liệu cũ có hai dòng cho cùng thuộc tính chọn: lưu lại thì còn đúng một
    fk_db.add_all([AttributeValue(source_type=1, source_id=p.id, attribute_id=a["neck"].id, value_option_id=ok.id),
                   AttributeValue(source_type=1, source_id=p.id, attribute_id=a["neck"].id, value_option_id=dead.id)])
    fk_db.commit()
    assert _patch(c, p.id, {"attribute_id": a["neck"].id, "option_id": ok.id}).status_code == 200
    assert [r.value_option_id for r in _rows(fk_db, p.id, a["neck"])] == [ok.id]


def test_boolean_true_false_and_null_clears(fk_db, world, client_as):  # noqa: F811
    _, a, p = _world(fk_db)
    c = _client(world, client_as)
    gid = a["gan"].id
    _patch(c, p.id, {"attribute_id": gid, "value": True})
    assert [Decimal(str(r.value_num)) for r in _rows(fk_db, p.id, a["gan"])] == [1]
    res = _patch(c, p.id, {"attribute_id": gid, "value": False})
    assert [Decimal(str(r.value_num)) for r in _rows(fk_db, p.id, a["gan"])] == [0]
    assert next(i for i in res.json()["data"]["items"] if i["id"] == gid)["value"] == {"flag": False}
    _patch(c, p.id, {"attribute_id": gid, "value": None})
    assert _rows(fk_db, p.id, a["gan"]) == []
    _patch(c, p.id, {"attribute_id": gid, "value": True})
    _patch(c, p.id, {"attribute_id": gid, "clear": True})
    assert _rows(fk_db, p.id, a["gan"]) == []


# ── Hình dạng thân, trần, ngưng ─────────────────────────────────────────────────
def test_body_shape_is_422(fk_db, world, client_as):  # noqa: F811
    _, a, p = _world(fk_db)
    c = _client(world, client_as)
    aid = a["vol"].id
    for item in ({"attribute_id": aid}, {"attribute_id": aid, "value": 1, "clear": True}, {"attribute_id": aid, "value": 1, "option_id": 3},
                 {"attribute_id": aid, "value": -1}, {"attribute_id": aid, "value": 10 ** 9 + 1}, {"attribute_id": aid, "value": "  "},
                 {"attribute_id": aid, "value": "x" * 501}, {"attribute_id": aid, "value": True, "unit_id": 1}, {"attribute_id": aid, "bogus": 1}):
        assert _patch(c, p.id, item).status_code == 422, item
    assert c.patch(f"/api/products/{p.id}/attributes", json={"items": []}).status_code == 422
    dup = [{"attribute_id": aid, "value": 1}, {"attribute_id": aid, "value": 2}]
    assert c.patch(f"/api/products/{p.id}/attributes", json={"items": dup}).status_code == 422
    for bad in (float("nan"), float("inf")):                  # tầng schema (thân JSON có `NaN` trần làm bộ xử lý 422 chung hỏng: ghi ở báo cáo)
        with pytest.raises(ValidationError):
            AttributeValueInput(attribute_id=aid, value=bad)
    assert _patch(c, p.id, {"attribute_id": 424242, "value": 1}).status_code == 400            # thuộc tính không có


def test_schema_limits_text_and_list_size():
    AttributeValueInput(attribute_id=1, value="x" * 500)
    for bad in ("x" * 501, "   "):
        with pytest.raises(ValidationError):
            AttributeValueInput(attribute_id=1, value=bad)
    with pytest.raises(ValidationError):
        AttributeValuesPatch(items=[{"attribute_id": i, "value": 1} for i in range(61)])
    AttributeValuesPatch(items=[{"attribute_id": i, "value": 1} for i in range(60)])


def test_inactive_attribute_can_only_be_cleared(fk_db, world, client_as):  # noqa: F811
    _, a, p = _world(fk_db)
    c = _client(world, client_as)
    assert _patch(c, p.id, {"attribute_id": a["note"].id, "value": "A"}).status_code == 200
    a["note"].is_active = False
    fk_db.commit()
    res = _patch(c, p.id, {"attribute_id": a["note"].id, "value": "B"})
    assert res.status_code == 400 and "ngưng" in res.json()["error"]["message"]
    got = c.get(f"/api/products/{p.id}/attributes").json()["data"]["items"]
    assert [(i["id"], i["is_active"], i["value"]["text"]) for i in got] == [(a["note"].id, False, "A")]   # ngưng nhưng còn giá trị: vẫn trả
    assert _patch(c, p.id, {"attribute_id": a["note"].id, "clear": True}).status_code == 200
    assert _rows(fk_db, p.id) == []


def test_resending_unchanged_value_of_retired_attribute_or_option_is_accepted(fk_db, world, client_as):  # noqa: F811
    """Rà mã N2: ngưng lựa chọn thừa là thao tác thường — biểu mẫu gửi cả bộ ô thì mã mang giá trị đã ngưng vẫn lưu được,
    miễn là giá trị đó KHÔNG đổi. Đổi sang giá trị khác (hay chọn lựa chọn đã ngưng) vẫn bị chặn như cũ."""
    _, a, p = _world(fk_db)
    c = _client(world, client_as)
    old, new = _opt(fk_db, a["neck"], "Cũ"), _opt(fk_db, a["neck"], "Mới")
    assert _patch(c, p.id, {"attribute_id": a["neck"].id, "option_id": old.id},
                  {"attribute_id": a["note"].id, "value": "A"}).status_code == 200
    old.is_active = False
    a["note"].is_active = False
    fk_db.commit()
    # cả bộ ô gửi lại đúng như đang có + sửa một ô khác: được
    res = _patch(c, p.id, {"attribute_id": a["neck"].id, "option_id": old.id}, {"attribute_id": a["note"].id, "value": "A"},
                 {"attribute_id": a["gan"].id, "value": True})
    assert res.status_code == 200, res.json()
    assert [r.value_option_id for r in _rows(fk_db, p.id, a["neck"])] == [old.id]
    # đổi giá trị của thuộc tính đã ngưng / chọn lựa chọn đã ngưng cho mã chưa có: vẫn 400
    assert _patch(c, p.id, {"attribute_id": a["note"].id, "value": "B"}).status_code == 400
    p2 = add_product(fk_db, "KHAC")
    assert _patch(c, p2.id, {"attribute_id": a["neck"].id, "option_id": old.id}).status_code == 400
    # đổi từ lựa chọn đã ngưng sang lựa chọn đang dùng: được
    assert _patch(c, p.id, {"attribute_id": a["neck"].id, "option_id": new.id}).status_code == 200
    assert [r.value_option_id for r in _rows(fk_db, p.id, a["neck"])] == [new.id]


def test_cap_of_60_attributes_counts_after_the_change(fk_db, world, client_as):  # noqa: F811
    p = add_product(fk_db, "NHIEU")
    attrs = [_attr(fk_db, f"T{i}", 1, code=f"t{i}") for i in range(62)]
    c = _client(world, client_as)
    first = [{"attribute_id": a.id, "value": "x"} for a in attrs[:60]]
    assert c.patch(f"/api/products/{p.id}/attributes", json={"items": first}).status_code == 200
    res = _patch(c, p.id, {"attribute_id": attrs[60].id, "value": "x"})
    assert res.status_code == 400 and "60" in res.json()["error"]["message"]
    # xóa một và thêm một trong cùng lần lưu: còn 60, được; sửa giá trị có sẵn khi đã đủ 60: được
    assert _patch(c, p.id, {"attribute_id": attrs[0].id, "clear": True}, {"attribute_id": attrs[60].id, "value": "y"}).status_code == 200
    assert _patch(c, p.id, {"attribute_id": attrs[1].id, "value": "z"}).status_code == 200
    assert len({r.attribute_id for r in _rows(fk_db, p.id)}) == 60


# ── Quyền, phạm vi, GET ─────────────────────────────────────────────────────────
def test_permissions_and_unknown_product(fk_db, world, client_as):  # noqa: F811
    _, a, p = _world(fk_db)
    ro = _client(world, client_as, ("read",), key="a2")
    assert _patch(ro, p.id, {"attribute_id": a["note"].id, "value": "A"}).status_code == 403
    assert ro.get(f"/api/products/{p.id}/attributes").status_code == 200
    none = _client(world, client_as, ("create",), key="a3")
    assert none.get(f"/api/products/{p.id}/attributes").status_code == 403
    rw = _client(world, client_as)
    assert rw.get("/api/products/999999/attributes").status_code == 404
    assert _patch(rw, 999999, {"attribute_id": a["note"].id, "value": "A"}).status_code == 404


def test_get_returns_group_set_plus_valued_attributes_with_contract(fk_db, world, client_as):  # noqa: F811
    u, a, _ = _world(fk_db)
    g = add_group(fk_db, "Chai Pet")
    p = add_product(fk_db, "CHAIG", item_group_id=g.id)
    stopped = _attr(fk_db, "Đã ngưng", 1, code="da_ngung", is_active=False)
    fk_db.add_all([ItemGroupAttribute(item_group_id=g.id, attribute_id=a["vol"].id, sort_order=1),
                   ItemGroupAttribute(item_group_id=g.id, attribute_id=a["neck"].id, sort_order=2),
                   ItemGroupAttribute(item_group_id=g.id, attribute_id=stopped.id, sort_order=3)])
    fk_db.commit()
    c = _client(world, client_as)
    _patch(c, p.id, {"attribute_id": a["note"].id, "value": "Ngoài bộ ô"})            # thuộc tính ngoài bộ ô của phân loại
    data = c.get(f"/api/products/{p.id}/attributes").json()["data"]
    assert data["product_id"] == p.id and data["item_group_id"] == g.id
    got = [(i["code"], i["in_group_set"], i["value"] is not None) for i in data["items"]]
    assert got == [("dung_tich", True, False), ("co_chai", True, False), ("ghi_chu", False, True)]   # ngưng + chưa giá trị: ẩn
    assert {"data_type", "data_type_label", "unit_name", "options", "is_active", "is_system"} <= set(data["items"][0])
    plain = c.get(f"/api/products/{add_product(fk_db, 'KHONG').id}/attributes").json()["data"]
    assert plain["items"] == []                                                       # mã không phân loại, chưa có giá trị


def test_record_scope_hides_other_products(fk_db, world, client_as):  # noqa: F811
    from app.core.scoping import SCOPE_FIELDS, PUBLIC
    # `product` là PUBLIC (không cột để lọc): mọi mã thấy được; đường vẫn đi qua `get_scoped` (bài canh BB-4 giữ điều đó)
    assert SCOPE_FIELDS["product"] is PUBLIC
    import inspect
    from app.modules.product_attribute import value_controller
    assert "get_scoped" in inspect.getsource(value_controller)


# ── Nhật ký, không đổi, số truy vấn ─────────────────────────────────────────────
def test_one_log_per_changing_save_and_none_when_nothing_changes(fk_db, world, client_as):  # noqa: F811
    u, a, p = _world(fk_db)
    c = _client(world, client_as)
    body = [{"attribute_id": a["vol"].id, "value": 1, "unit_id": u["Lít"].id}, {"attribute_id": a["note"].id, "value": "A"}]
    res = c.patch(f"/api/products/{p.id}/attributes", json={"items": body})
    assert res.json()["data"]["changes"] == {"added": 2, "updated": 0, "removed": 0}
    logs = fk_db.query(AuditLog).filter_by(entity="product", entity_id=p.id, action="product_attribute").all()
    assert len(logs) == 1 and "Dung tích" in logs[0].message and "Ghi chú" in logs[0].message
    res = c.patch(f"/api/products/{p.id}/attributes", json={"items": body})          # y hệt: không đổi
    assert res.status_code == 200 and res.json()["data"]["changes"] == {"added": 0, "updated": 0, "removed": 0}
    assert fk_db.query(AuditLog).filter_by(action="product_attribute").count() == 1
    # 1000 ML nhập lại là 1 Lít: vẫn không đổi (so theo số lưu)
    _patch(c, p.id, {"attribute_id": a["vol"].id, "value": 2, "unit_id": u["Lít"].id})
    assert fk_db.query(AuditLog).filter_by(action="product_attribute").count() == 2
    _patch(c, p.id, {"attribute_id": a["note"].id, "clear": True})
    assert fk_db.query(AuditLog).filter_by(action="product_attribute").count() == 3
    _patch(c, p.id, {"attribute_id": a["note"].id, "clear": True})                    # xóa cái đã không còn
    assert fk_db.query(AuditLog).filter_by(action="product_attribute").count() == 3


def test_save_query_count_is_fixed_not_growing_with_items(fk_db, world, client_as):  # noqa: F811
    attrs = [_attr(fk_db, f"S{i}", 1, code=f"s{i}") for i in range(40)]
    p5, p40 = add_product(fk_db, "Q5"), add_product(fk_db, "Q40")
    c = _client(world, client_as)
    engine, seen = fk_db.get_bind(), []

    def hook(conn, cursor, statement, *a):
        seen.append(statement)

    def count(pid, n):
        body = {"items": [{"attribute_id": x.id, "value": "v"} for x in attrs[:n]]}   # dựng trước: `x.id` hết hạn sau commit là một truy vấn
        seen.clear()
        event.listen(engine, "before_cursor_execute", hook)
        try:
            res = c.patch(f"/api/products/{pid}/attributes", json=body)
        finally:
            event.remove(engine, "before_cursor_execute", hook)
        assert res.status_code == 200, res.text
        return sum(1 for s in seen if "tab_attribute" in s and s.lstrip().upper().startswith("SELECT"))

    assert count(p5.id, 5) == count(p40.id, 40)


def test_get_query_count_is_fixed(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    engine, seen = fk_db.get_bind(), []
    p = add_product(fk_db, "G1")
    assert c.get(f"/api/products/{p.id}/attributes").status_code == 200      # khởi động nguội: nạp hồ sơ quyền một lần
    for n in (3, 30):
        for i in range(n):
            _attr(fk_db, f"G{n}-{i}", 1, code=f"g{n}_{i}")
        for a in fk_db.query(Attribute).all():
            if not fk_db.query(AttributeValue).filter_by(source_id=p.id, attribute_id=a.id).count():
                fk_db.add(AttributeValue(source_type=1, source_id=p.id, attribute_id=a.id, value_text="v"))
        fk_db.commit()
        seen.clear()
        hook = lambda conn, cursor, statement, *a: seen.append(statement)  # noqa: E731
        event.listen(engine, "before_cursor_execute", hook)
        try:
            assert c.get(f"/api/products/{p.id}/attributes").status_code == 200
        finally:
            event.remove(engine, "before_cursor_execute", hook)
        counts = len([s for s in seen if "tab_" in s])
        if n == 3:
            base = counts
    assert counts == base
