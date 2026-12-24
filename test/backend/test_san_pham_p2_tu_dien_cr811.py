"""duoc-CR-811 P2 phần Sản phẩm, đợt A: từ điển thuộc tính, lựa chọn, bộ ô theo phân loại, quyền, sổ chặn đơn vị / phân loại,
mã sinh, nhật ký, số truy vấn — (S) SQLite có bật khóa ngoài (`fk_db`)."""
import pytest
from pydantic import ValidationError
from sqlalchemy import event

from app.core import reference_guard
from app.modules.audit.model import AuditLog
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.standard_units import ensure_standard_units
from app.modules.catalog.unit_rules import check_unit_change, merge_unit_values
from app.modules.product_attribute.code_gen import make_unique_code, slugify
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue, ItemGroupAttribute
from app.modules.product_attribute.schema import AttributeCreate, AttributeOptionCreate, AttributeUpdate
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_group, add_product, fk_db  # noqa: F401

APPROVE = ("read", "write", "approve")


def _client(world, client_as, actions=APPROVE, key="a1"):  # noqa: F811
    world.grant(key, "product", "all", actions=actions)
    return client_as(world.actor(key))


def _units(db):
    ensure_standard_units(db)
    db.commit()
    return {u.name: u for u in db.query(Unit).all()}


def _create(c, name="Màu sắc", data_type=4, **extra):
    return c.post("/api/attributes", json={"name": name, "data_type": data_type, **extra})


def _attr(db, name="Cổ chai", data_type=4, **over):
    from app.modules.catalog.name_key import normalize_name_key
    row = Attribute(code=over.pop("code", normalize_name_key(name).replace(" ", "_")), name=name,
                    name_key=normalize_name_key(name), data_type=data_type, **over)
    db.add(row)
    db.commit()
    return row


def _value(db, attr, source_id=1, **over):
    row = AttributeValue(source_type=1, source_id=source_id, attribute_id=attr.id, **over)
    db.add(row)
    db.commit()
    return row


# ── Từ điển: tạo, trùng tên, mã sinh (C18) ─────────────────────────────────────
def test_create_attribute_generates_code_and_sort_order(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    res = _create(c, "Cổ chai")
    assert res.status_code == 201, res.text
    data = res.json()["data"]
    assert (data["code"], data["name"], data["data_type"], data["is_system"], data["is_active"]) == ("co_chai", "Cổ chai", 4, False, True)
    assert data["data_type_label"] == "Chọn một" and data["options"] == []
    assert _create(c, "Dài", 2).json()["data"]["sort_order"] == data["sort_order"] + 1


def test_duplicate_name_after_removing_accents_is_400(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    assert _create(c, "Cổ chai").status_code == 201
    for name in ("co chai", "CỔ  CHAI", " Cổ chai "):
        res = _create(c, name)
        assert res.status_code == 400 and "Cổ chai" in res.json()["error"]["message"], name


def test_code_suffix_on_collision_and_symbol_only_name(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    assert _create(c, "Màu").json()["data"]["code"] == "mau"
    assert _create(c, "Mau!").json()["data"]["code"] == "mau_2"          # tên khác nhau, cùng dạng mã
    assert _create(c, "mau?").json()["data"]["code"] == "mau_3"
    assert _create(c, "Ø%").json()["data"]["code"] == "attr"             # tên toàn ký hiệu
    assert _create(c, "#@!").json()["data"]["code"] == "attr_2"


def test_code_cut_to_50_chars_keeps_room_for_suffix():
    assert slugify("a" * 100, "attr") == "a" * 50
    taken = {"a" * 50}
    code = make_unique_code("a" * 99, taken, "attr")
    assert code == "a" * 48 + "_2" and len(code) == 50
    assert make_unique_code("Mau", {"MAU"}, "attr") == "mau_2"           # so bằng fold: hoa thường là một
    assert make_unique_code("", set(), "opt") == "opt"


@pytest.mark.parametrize("data_type", [0, 3, 5, 7, 8, 9])
def test_unsupported_data_types_are_422(fk_db, world, client_as, data_type):  # noqa: F811
    c = _client(world, client_as)
    assert _create(c, "X", data_type).status_code == 422
    attr = _attr(fk_db, "Chữ", 1)
    assert c.patch(f"/api/attributes/{attr.id}", json={"data_type": data_type}).status_code == 422


def test_attribute_source_type_other_than_product_is_not_usable():
    from app.core.product_codes import ATTRIBUTE_USABLE_SOURCES, AttributeSourceType
    assert ATTRIBUTE_USABLE_SOURCES == {AttributeSourceType.PRODUCT} and len(AttributeSourceType) == 4


def test_empty_or_oversize_names_are_rejected_by_schema():
    with pytest.raises(ValidationError):
        AttributeCreate(name="x" * 101, data_type=1)
    with pytest.raises(ValidationError):
        AttributeCreate(name="   ", data_type=1)
    with pytest.raises(ValidationError):
        AttributeUpdate(name="x" * 101)
    with pytest.raises(ValidationError):
        AttributeOptionCreate(label="x" * 101)
    assert AttributeCreate(name="  Dài  ", data_type=2).name == "Dài"


# ── Đơn vị của thuộc tính số ────────────────────────────────────────────────────
def test_number_attribute_accepts_only_base_unit_of_physical_group(fk_db, world, client_as):  # noqa: F811
    units = _units(fk_db)
    c = _client(world, client_as)
    ok = _create(c, "Dung tích", 2, unit_id=units["ML"].id)
    assert ok.status_code == 201 and ok.json()["data"]["unit_name"] == "ML"
    for bad in (units["Lít"], units["Kg"], units["Cái"], units["Chai"]):          # không phải đơn vị gốc / nhóm đếm
        assert _create(c, f"Số {bad.name}", 2, unit_id=bad.id).status_code == 400, bad.name
    assert _create(c, "Số đếm", 2).status_code == 201                              # để trống = số đếm
    assert _create(c, "Chữ có đơn vị", 1, unit_id=units["ML"].id).status_code == 400
    assert _create(c, "Chọn có đơn vị", 4, unit_id=units["ML"].id).status_code == 400
    assert _create(c, "Đơn vị ma", 2, unit_id=999999).status_code == 400


def test_base_unit_without_factor_is_rejected(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    odd = Unit(code="U1", name="Lạ", is_active=True, category=2, is_base=True, factor_to_base=None)
    fk_db.add(odd)
    fk_db.commit()
    assert _create(c, "Lạ", 2, unit_id=odd.id).status_code == 400


# ── Đổi, ngưng, khóa kiểu / đơn vị, xóa (C18) ─────────────────────────────────
def test_rename_deactivate_and_noop_patch(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    a = _attr(fk_db, "Cổ chai", is_system=True, code="co_chai")
    b = _attr(fk_db, "Màu", code="mau")
    assert c.patch(f"/api/attributes/{a.id}", json={"name": "mau"}).status_code == 400            # trùng tên của b
    res = c.patch(f"/api/attributes/{a.id}", json={"name": "Cổ nắp chai", "is_active": False})   # thuộc tính hệ thống vẫn đổi tên, ngưng
    assert res.status_code == 200 and res.json()["data"]["is_active"] is False
    assert c.patch(f"/api/attributes/{b.id}", json={"name": "MÀU"}).status_code == 200            # chỉ đổi hoa thường của chính nó
    logs = fk_db.query(AuditLog).filter_by(entity="attribute", action="attribute_change").count()
    assert c.patch(f"/api/attributes/{b.id}", json={}).status_code == 200                          # không đổi gì: không ghi nhật ký
    assert fk_db.query(AuditLog).filter_by(entity="attribute", action="attribute_change").count() == logs
    assert c.patch("/api/attributes/999999", json={"name": "Z"}).status_code == 404


def test_type_and_unit_locked_for_system_and_for_attributes_with_values(fk_db, world, client_as):  # noqa: F811
    units = _units(fk_db)
    c = _client(world, client_as)
    system = _attr(fk_db, "Dung tích", 2, is_system=True, code="dung_tich", unit_id=units["ML"].id)
    assert c.patch(f"/api/attributes/{system.id}", json={"data_type": 1}).status_code == 400
    assert c.patch(f"/api/attributes/{system.id}", json={"unit_id": None}).status_code == 400
    custom = _attr(fk_db, "Chiều dày", 2, code="dday", unit_id=units["mm"].id)
    ok = c.patch(f"/api/attributes/{custom.id}", json={"unit_id": None})                           # chưa có giá trị: đổi được
    assert ok.status_code == 200 and ok.json()["data"]["unit_id"] is None
    assert c.patch(f"/api/attributes/{custom.id}", json={"unit_id": units["Gram"].id}).status_code == 200   # từ trống sang đơn vị
    assert c.patch(f"/api/attributes/{custom.id}", json={"unit_id": units["mm"].id}).status_code == 400    # khác nhóm
    _value(fk_db, custom, value_num=3)
    res = c.patch(f"/api/attributes/{custom.id}", json={"data_type": 1})                           # có giá trị, cả thuộc tính người dùng tạo
    assert res.status_code == 400 and "1 mã" in res.json()["error"]["message"]
    assert c.patch(f"/api/attributes/{custom.id}", json={"name": "Dày"}).status_code == 200        # đổi tên vẫn được
    # đổi kiểu sang không phải số thì đơn vị tự về trống
    other = _attr(fk_db, "Dài", 2, code="dai", unit_id=units["mm"].id)
    res = c.patch(f"/api/attributes/{other.id}", json={"data_type": 1})
    assert res.status_code == 200 and res.json()["data"]["unit_id"] is None and res.json()["data"]["data_type"] == 1


def test_delete_attribute_rules_and_cascade(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    system = _attr(fk_db, "Chất liệu", is_system=True, code="chat_lieu")
    assert c.delete(f"/api/attributes/{system.id}").status_code == 400
    used = _attr(fk_db, "Màu", code="mau")
    _value(fk_db, used, 1, value_option_id=0, value_text="x")
    _value(fk_db, used, 2, value_option_id=0, value_text="y")
    res = c.delete(f"/api/attributes/{used.id}")
    assert res.status_code == 400 and "2 mã" in res.json()["error"]["message"]
    free = _attr(fk_db, "Hình dạng", code="hinh_dang")
    group = add_group(fk_db, "Chai Pet")
    c.post(f"/api/attributes/{free.id}/options", json={"label": "Tròn"})
    assert c.put(f"/api/item-groups/{group.id}/attributes", json={"attribute_ids": [free.id]}).status_code == 200
    assert c.delete(f"/api/attributes/{free.id}").status_code == 200
    assert fk_db.query(AttributeOption).count() == 0 and fk_db.query(ItemGroupAttribute).count() == 0   # cascade thật (khóa ngoài bật)
    assert c.delete(f"/api/attributes/{free.id}").status_code == 404


# ── Lựa chọn (C18, C19) ────────────────────────────────────────────────────────
def test_options_add_rename_dedupe_and_codes(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    a = _attr(fk_db, "Chất liệu", code="chat_lieu")
    url = f"/api/attributes/{a.id}/options"
    first = c.post(url, json={"label": "Giấy cán bóng"})
    assert first.status_code == 201 and first.json()["data"]["code"] == "giay_can_bong"
    assert c.post(url, json={"label": "giay can bong"}).status_code == 400                   # trùng nhãn sau bỏ dấu
    assert c.post(url, json={"label": "A-B"}).json()["data"]["code"] == "a_b"
    assert c.post(url, json={"label": "A B"}).json()["data"]["code"] == "a_b_2"              # hai nhãn khác nhau, cùng dạng mã
    oid = first.json()["data"]["id"]
    assert c.patch(f"{url}/{oid}", json={"label": "A b"}).status_code == 400                 # đổi nhãn thành nhãn đã có
    renamed = c.patch(f"{url}/{oid}", json={"label": "Giấy mờ", "is_active": False})
    assert renamed.status_code == 200 and renamed.json()["data"]["is_active"] is False
    assert c.patch(f"{url}/999999", json={"label": "Z"}).status_code == 404
    text = _attr(fk_db, "Ghi chú", 1, code="ghi_chu")
    assert c.post(f"/api/attributes/{text.id}/options", json={"label": "A"}).status_code == 400   # không phải kiểu chọn


def test_option_cap_is_300(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    a = _attr(fk_db, "Nhiều", code="nhieu")
    fk_db.add_all([AttributeOption(attribute_id=a.id, code=f"o{i}", label=f"L{i}", label_key=f"l{i}") for i in range(300)])
    fk_db.commit()
    res = c.post(f"/api/attributes/{a.id}/options", json={"label": "Thứ 301"})
    assert res.status_code == 400 and "300" in res.json()["error"]["message"]


def test_option_delete_only_when_unused(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    a = _attr(fk_db, "Màu", code="mau")
    used = c.post(f"/api/attributes/{a.id}/options", json={"label": "Đỏ"}).json()["data"]
    free = c.post(f"/api/attributes/{a.id}/options", json={"label": "Xanh"}).json()["data"]
    _value(fk_db, a, 1, value_option_id=used["id"])
    res = c.delete(f"/api/attributes/{a.id}/options/{used['id']}")
    assert res.status_code == 400 and "1 mã" in res.json()["error"]["message"]
    assert c.delete(f"/api/attributes/{a.id}/options/{free['id']}").status_code == 200
    assert c.delete(f"/api/attributes/{a.id}/options/{free['id']}").status_code == 404
    other = _attr(fk_db, "Khác", code="khac")
    assert c.delete(f"/api/attributes/{other.id}/options/{used['id']}").status_code == 404   # lựa chọn của thuộc tính khác


# ── Quyền (C19) ────────────────────────────────────────────────────────────────
def test_write_only_can_add_option_but_not_manage_dictionary(fk_db, world, client_as):  # noqa: F811
    a = _attr(fk_db, "Màu", code="mau")
    opt = AttributeOption(attribute_id=a.id, code="do", label="Đỏ", label_key="do")
    fk_db.add(opt)
    fk_db.commit()
    c = _client(world, client_as, ("read", "write"))
    assert c.post(f"/api/attributes/{a.id}/options", json={"label": "Xanh"}).status_code == 201
    assert _create(c, "Mới").status_code == 403
    assert c.patch(f"/api/attributes/{a.id}", json={"name": "Màu mới"}).status_code == 403
    assert c.delete(f"/api/attributes/{a.id}").status_code == 403
    assert c.patch(f"/api/attributes/{a.id}/options/{opt.id}", json={"is_active": False}).status_code == 403
    assert c.delete(f"/api/attributes/{a.id}/options/{opt.id}").status_code == 403
    assert c.put("/api/item-groups/1/attributes", json={"attribute_ids": []}).status_code == 403
    assert c.post("/api/item-groups/1/attributes/copy-from/2").status_code == 403
    assert c.get("/api/attributes").status_code == 200


def test_without_read_everything_is_403(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, ("write", "approve"))
    assert c.get("/api/attributes").status_code == 403
    assert c.get("/api/item-groups/1/attributes").status_code == 403


def test_read_only_user_can_list_but_not_write(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, ("read",))
    assert c.get("/api/attributes").status_code == 200
    assert _create(c).status_code == 403
    assert c.post("/api/attributes/1/options", json={"label": "A"}).status_code == 403


# ── Danh sách: lọc, số truy vấn cố định ───────────────────────────────────────
def test_list_filters_and_fixed_query_count(fk_db, world, client_as):  # noqa: F811
    units = _units(fk_db)
    c = _client(world, client_as)
    group = add_group(fk_db, "Nắp")
    made = []
    for i in range(3):
        a = _attr(fk_db, f"Thuộc tính {i}", 4, code=f"tc{i}", sort_order=i, is_active=i != 1)
        fk_db.add(AttributeOption(attribute_id=a.id, code="x", label="X", label_key="x"))
        made.append(a)
    fk_db.commit()
    c.put(f"/api/item-groups/{group.id}/attributes", json={"attribute_ids": [made[2].id, made[0].id]})
    items = c.get("/api/attributes").json()["data"]["items"]
    assert [i["code"] for i in items] == ["tc0", "tc1", "tc2"] and all(len(i["options"]) == 1 for i in items)
    assert [i["code"] for i in c.get("/api/attributes?is_active=true").json()["data"]["items"]] == ["tc0", "tc2"]
    by_group = c.get(f"/api/attributes?item_group_id={group.id}").json()["data"]["items"]
    assert [i["code"] for i in by_group] == ["tc2", "tc0"]                                  # theo thứ tự bộ ô

    def count_queries():
        assert c.get("/api/attributes").status_code == 200       # lượt khởi động: nạp lại người dùng / hồ sơ quyền đã hết hạn sau commit
        n = []
        engine = fk_db.get_bind()
        hook = lambda *a, **k: n.append(1)  # noqa: E731
        event.listen(engine, "before_cursor_execute", hook)
        try:
            assert c.get("/api/attributes").status_code == 200
        finally:
            event.remove(engine, "before_cursor_execute", hook)
        return len(n)

    fk_db.add(Attribute(code="co_don_vi", name="Có đơn vị", name_key="co don vi", data_type=2, unit_id=units["ML"].id))
    fk_db.commit()
    before = count_queries()
    for i in range(3, 33):
        a = _attr(fk_db, f"Thuộc tính {i}", 2, code=f"tc{i}", unit_id=units["ML"].id)
        fk_db.add(AttributeOption(attribute_id=a.id, code="y", label="Y", label_key="y"))
    fk_db.commit()
    assert count_queries() == before                                                       # không tăng theo số thuộc tính


# ── Bộ ô theo phân loại (C19) ─────────────────────────────────────────────────
def test_group_set_replace_reorder_copy(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    a, b, d = (_attr(fk_db, n, 1, code=n.lower()) for n in ("Aa", "Bb", "Dd"))
    g1, g2 = add_group(fk_db, "Chai Pet"), add_group(fk_db, "Chai Hdpe")
    url = f"/api/item-groups/{g1.id}/attributes"
    res = c.put(url, json={"attribute_ids": [b.id, a.id]})
    assert res.status_code == 200 and [r["attribute_id"] for r in res.json()["data"]] == [b.id, a.id]
    assert [r["code"] for r in c.get(url).json()["data"]] == ["bb", "aa"]
    res = c.put(url, json={"attribute_ids": [a.id, d.id]})                                   # thay cả bộ: bỏ b, giữ a, thêm d, đổi thứ tự
    assert [r["attribute_id"] for r in res.json()["data"]] == [a.id, d.id]
    assert fk_db.query(ItemGroupAttribute).count() == 2
    assert c.put(url, json={"attribute_ids": []}).json()["data"] == []                        # bỏ hết cũng được (không bắt buộc ô gán sẵn)
    c.put(url, json={"attribute_ids": [d.id, b.id]})
    copied = c.post(f"/api/item-groups/{g2.id}/attributes/copy-from/{g1.id}")
    assert copied.status_code == 200 and [r["attribute_id"] for r in copied.json()["data"]] == [d.id, b.id]
    assert c.post(f"/api/item-groups/{g2.id}/attributes/copy-from/{g2.id}").status_code == 400
    assert c.post(f"/api/item-groups/{g2.id}/attributes/copy-from/999999").status_code == 404
    assert c.put("/api/item-groups/999999/attributes", json={"attribute_ids": []}).status_code == 404
    logs = fk_db.query(AuditLog).filter_by(entity="item_group", action="attribute_change").count()
    c.put(url, json={"attribute_ids": [d.id, b.id]})                                         # không đổi gì: không ghi nhật ký
    assert fk_db.query(AuditLog).filter_by(entity="item_group", action="attribute_change").count() == logs


def test_group_set_rejects_duplicates_unknown_and_stopped(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    a = _attr(fk_db, "Aa", 1, code="aa")
    stopped = _attr(fk_db, "Bb", 1, code="bb", is_active=False)
    g = add_group(fk_db, "Nắp")
    url = f"/api/item-groups/{g.id}/attributes"
    assert c.put(url, json={"attribute_ids": [a.id, a.id]}).status_code == 400
    assert c.put(url, json={"attribute_ids": [a.id, 999999]}).status_code == 400
    assert c.put(url, json={"attribute_ids": [stopped.id]}).status_code == 400               # gán MỚI thuộc tính đã ngưng
    assert c.put(url, json={"attribute_ids": list(range(1, 102))}).status_code == 422        # quá 100
    assert c.put(url, json={"attribute_ids": [a.id]}).status_code == 200
    a.is_active = False                                                                      # ngưng SAU khi đã gán: lưu lại bộ cũ vẫn được
    fk_db.commit()
    assert c.put(url, json={"attribute_ids": [a.id]}).status_code == 200
    g2 = add_group(fk_db, "Nhãn")
    c.put(f"/api/item-groups/{g2.id}/attributes", json={"attribute_ids": []})
    fk_db.add(ItemGroupAttribute(item_group_id=g2.id, attribute_id=stopped.id))
    fk_db.commit()
    res = c.post(f"/api/item-groups/{g.id}/attributes/copy-from/{g2.id}")                    # nguồn có thuộc tính ngưng: bị bỏ qua
    assert res.status_code == 200 and res.json()["data"] == []


# ── Sổ chặn xóa đơn vị / phân loại (B2, Q2) ───────────────────────────────────
def test_unit_used_by_attribute_cannot_be_deleted_or_have_factor_changed(fk_db, world, client_as):  # noqa: F811
    units = _units(fk_db)
    ml, lit = units["ML"], units["Lít"]
    _attr(fk_db, "Dung tích", 2, code="dung_tich", unit_id=ml.id, is_system=True)
    refs = dict(reference_guard.count_references(fk_db, "unit", ml))
    assert refs.get("thuộc tính") == 1
    world.grant("a1", "unit", "all", actions=("read", "write", "delete"))
    c = client_as(world.actor("a1"))
    res = c.delete(f"/api/units/{ml.id}")
    assert res.status_code == 400 and "đang được dùng" in res.json()["error"]["message"]
    # giá trị nhập bằng Lít: khóa hệ số, nhóm, cờ gốc của Lít
    tc = _attr(fk_db, "Dung tích 2", 2, code="dung_tich_2", unit_id=ml.id)
    _value(fk_db, tc, 1, value_num=1000, value_unit_id=lit.id)
    assert dict(reference_guard.count_references(fk_db, "unit", lit)).get("giá trị thuộc tính") == 1
    for change in ({"factor_to_base": 999}, {"category": 2}):
        err = check_unit_change(fk_db, lit, merge_unit_values(lit, change))
        assert err and "đã được dùng" in err, change
    err = check_unit_change(fk_db, ml, merge_unit_values(ml, {"is_base": False}))        # bỏ cờ gốc của đơn vị đang là gốc của thuộc tính
    assert err and "đã được dùng" in err
    res = c.patch(f"/api/units/{lit.id}", json={"factor_to_base": 999})
    assert res.status_code == 400
    assert c.delete(f"/api/units/{lit.id}").status_code == 400


def test_group_with_attribute_set_cannot_be_deleted(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    a = _attr(fk_db, "Aa", 1, code="aa")
    g, free = add_group(fk_db, "Chai Pet"), add_group(fk_db, "Trống")
    c.put(f"/api/item-groups/{g.id}/attributes", json={"attribute_ids": [a.id]})
    assert dict(reference_guard.count_references(fk_db, "item_group", g)).get("bộ ô thuộc tính") == 1
    world.grant("a2", "item_group", "all", actions=("read", "delete"))
    c2 = client_as(world.actor("a2"))
    res = c2.delete(f"/api/item-groups/{g.id}")
    assert res.status_code == 400 and "đang được dùng" in res.json()["error"]["message"]
    assert fk_db.get(ItemGroup, g.id) is not None
    assert c2.delete(f"/api/item-groups/{free.id}").status_code == 200
    # bỏ hết bộ ô thì xóa được phân loại
    c.put(f"/api/item-groups/{g.id}/attributes", json={"attribute_ids": []})
    assert c2.delete(f"/api/item-groups/{g.id}").status_code == 200


# ── Nhật ký, tài liệu API ─────────────────────────────────────────────────────
def test_every_dictionary_change_writes_one_attribute_change_row(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    created = _create(c, "Màu").json()["data"]
    c.post(f"/api/attributes/{created['id']}/options", json={"label": "Đỏ"})
    c.patch(f"/api/attributes/{created['id']}", json={"is_active": False})
    rows = fk_db.query(AuditLog).filter_by(entity="attribute", entity_id=created["id"], action="attribute_change").all()
    assert len(rows) == 3 and "Tạo thuộc tính" in rows[0].message and "ngưng dùng" in rows[2].message
    c.delete(f"/api/attributes/{created['id']}")
    assert fk_db.query(AuditLog).filter_by(entity="attribute", action="attribute_change").count() == 4


def test_openapi_describes_attributes_in_vietnamese_with_one_wording(client_as):  # noqa: F811
    from app.main import app
    spec = app.openapi()
    paths = {p: v for p, v in spec["paths"].items() if p.startswith("/api/attributes") or p.endswith("/attributes")
             or "/attributes/" in p}
    assert len(paths) >= 5
    for path, ops in paths.items():
        for op in ops.values():
            assert op["tags"] == ["product-attribute"] and op.get("description"), path
            assert "tính chất" not in (op.get("description", "") + op.get("summary", "")).lower(), path


def test_no_module_writes_attribute_value_table_with_raw_sql():
    """Không tệp nào ghi `tab_attribute_value` bằng SQL thô ngoài migration và script soát (bộ theo dõi thay đổi cần đi qua ORM)."""
    import re
    from pathlib import Path
    write_sql = re.compile(r"(insert\s+into|update|delete\s+from)\s+tab_attribute_value", re.IGNORECASE)
    root = next(p for p in (Path(__file__).resolve().parents[2] / "backend", Path("/app")) if (p / "app").exists())
    offenders = []
    for path in (root / "app").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        if write_sql.search(text):
            offenders.append(path.relative_to(root).as_posix())
    assert offenders == [], offenders
