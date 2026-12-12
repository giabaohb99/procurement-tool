"""duoc-CR-816 P6-03: đường lịch sử theo bản ghi `GET /api/product-history` — quy dòng con về ĐÚNG cha, che theo người xem, phân trang,
trần dòng thay đổi, số truy vấn cố định — (S) SQLite. Dữ liệu GIẢ (mã số 9)."""
import uuid

import pytest
from sqlalchemy import event

from app.core.logging_codes import CHANGE_OP_ADD, CHANGE_OP_DELETE, CHANGE_OP_UPDATE
from app.modules.audit.model import AuditLog
from app.modules.change_log.model import ChangeLog
from san_pham_p3_factory_cr812 import add_name, add_record, add_supplier  # noqa: F401
from san_pham_p4_api_cr814 import RAW, add_units, client_as, fk_db, line, make_bom, make_products  # noqa: F401
from san_pham_p1_factory_cr809 import add_product

URL = "/api/product-history"


def _rid() -> bytes:
    return uuid.uuid4().bytes


def _audit(db, entity, entity_id, action="update", message="", rid=None, user=1):
    row = AuditLog(entity=entity, entity_id=entity_id, action=action, message=message, request_id=rid, created_by=user)
    db.add(row)
    db.flush()
    return row


def _chg(db, rid, table, row_id, op, field="", before=None, after=None, snap=None, masked=False):
    db.add(ChangeLog(request_id=rid, table_name=table, row_id=row_id, op=op, field=field, before_value=before, after_value=after,
                     snapshot_json=snap, is_masked=masked, created_by=1))
    db.flush()


def _get(c, **params):
    res = c.get(URL, params=params)
    assert res.status_code == 200, (res.status_code, res.text[:300])
    return res.json()["data"]


def _tables(data):
    return sorted((ch["table_name"], ch["row_id"]) for it in data["items"] for ch in it["changes"])


@pytest.fixture
def bom_world(fk_db, world):  # noqa: F811
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    bom = make_bom(fk_db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_qty=100, base_unit=u.kg, activate=False)
    other = make_bom(fk_db, p.hh, [line(p.nlt2, "2", u.kg, RAW)], base_qty=1, base_unit=u.chai, activate=False)
    return fk_db, world, bom, other


def _grant(world, key, **ents):
    for ent, acts in ents.items():
        world.grant(key, ent, "all", actions=acts)


# ── Bản định mức ────────────────────────────────────────────────────────────────
def test_bom_history_keeps_own_header_and_lines_and_drops_other_boms(bom_world, client_as):  # noqa: F811
    db, world, bom, other = bom_world
    _grant(world, "a1", bom=("read",))
    rid = _rid()
    _audit(db, "bom", bom.id, "bom_change", "Sửa dòng", rid)
    _chg(db, rid, "tab_bom", bom.id, CHANGE_OP_UPDATE, "note", "a", "b")
    _chg(db, rid, "tab_bom", other.id, CHANGE_OP_UPDATE, "note", "x", "y")                               # bản khác, cùng lượt gọi
    _chg(db, rid, "tab_bom_line", 501, CHANGE_OP_ADD, snap={"id": "501", "bom_id": str(bom.id), "qty": "3", "line_role": "9"})
    _chg(db, rid, "tab_bom_line", 502, CHANGE_OP_ADD, snap={"id": "502", "bom_id": str(other.id), "qty": "9", "line_role": "9"})
    db.commit()
    data = _get(client_as(world.actor("a1")), object="bom", id=bom.id)
    assert _tables(data) == [("tab_bom", bom.id), ("tab_bom_line", 501)]
    assert data["truncated"] is False and data["next_before_id"] is None
    keys = set(data["items"][0]["changes"][0])
    assert {"table_name", "row_id", "op", "op_label", "field", "before_value", "after_value", "snapshot_json", "is_masked",
            "mask_reason"} <= keys


def test_bom_update_row_resolved_through_current_lines_and_through_ids_learned_in_the_batch(bom_world, client_as):  # noqa: F811
    from app.modules.bom.model import BomLine
    db, world, bom, other = bom_world
    _grant(world, "a1", bom=("read",))
    mine = db.query(BomLine).filter_by(bom_id=bom.id).one()
    theirs = db.query(BomLine).filter_by(bom_id=other.id).one()
    rid = _rid()
    _audit(db, "bom", bom.id, "bom_change", "Sửa", rid)
    _chg(db, rid, "tab_bom_line", mine.id, CHANGE_OP_UPDATE, "qty", "1", "2")
    _chg(db, rid, "tab_bom_line", theirs.id, CHANGE_OP_UPDATE, "qty", "7", "8")
    #  Dòng đã thêm rồi bị xóa trong cùng lô: sửa giữa chừng (op 2) quy được nhờ id học từ op 1.
    _chg(db, rid, "tab_bom_line", 900, CHANGE_OP_ADD, snap={"bom_id": str(bom.id), "qty": "1"})
    _chg(db, rid, "tab_bom_line", 900, CHANGE_OP_UPDATE, "qty", "1", "5")
    _chg(db, rid, "tab_bom_line", 900, CHANGE_OP_DELETE, snap={"bom_id": str(bom.id), "qty": "5"})
    _chg(db, rid, "tab_bom_line", 901, CHANGE_OP_UPDATE, "qty", "1", "5")                               # id lạ, không quy được: bỏ
    db.commit()
    data = _get(client_as(world.actor("a1")), object="bom", id=bom.id)
    assert _tables(data) == [("tab_bom_line", mine.id)] + [("tab_bom_line", 900)] * 3


def test_replacement_bom_history_does_not_show_the_new_version(bom_world, client_as):  # noqa: F811
    db, world, bom, other = bom_world
    _grant(world, "a1", bom=("read",))
    rid = _rid()
    _audit(db, "bom", other.id, "bom_change", "Lập bản thay", rid)
    _chg(db, rid, "tab_bom", other.id, CHANGE_OP_ADD, snap={"id": str(other.id)})
    db.commit()
    items = _get(client_as(world.actor("a1")), object="bom", id=bom.id)["items"]                      # chỉ dòng hành động của chính bản
    assert all("Lập bản thay" not in i["message"] and i["changes"] == [] for i in items)


def test_formula_values_hidden_without_bom_read_but_history_route_needs_it(bom_world, client_as):  # noqa: F811
    db, world, bom, _other = bom_world
    _grant(world, "a1", bom=("read",))
    _grant(world, "a2", product=("read",))
    rid = _rid()
    _audit(db, "bom", bom.id, "bom_change", "Sửa", rid)
    _chg(db, rid, "tab_bom_line", 501, CHANGE_OP_ADD, snap={"bom_id": str(bom.id), "qty": "3", "line_role": "9"})
    _chg(db, rid, "tab_bom_line", 501, CHANGE_OP_UPDATE, "qty", "3", "4")
    db.commit()
    ch = _get(client_as(world.actor("a1")), object="bom", id=bom.id)["items"][0]["changes"]
    assert {c["after_value"] for c in ch if c["op"] == CHANGE_OP_UPDATE} == {"4"}
    assert client_as(world.actor("a2")).get(URL, params={"object": "bom", "id": bom.id}).status_code == 403
    world.grant("a2", "bom", "all", actions=("read",))
    assert client_as(world.actor("a2")).get(URL, params={"object": "bom", "id": bom.id}).status_code == 200


# ── Mã sản phẩm: nhiều cha một lượt ─────────────────────────────────────────────
def test_product_history_with_one_request_touching_three_products_shows_only_own_rows(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    ps = [add_product(db, f"HH90{36 + i}") for i in range(3)]
    _grant(world, "a1", product=("read",), supplier=("read",))
    rid = _rid()
    for p in ps:
        _audit(db, "product", p.id, "product_legal_name", "Gắn tên", rid)
        _chg(db, rid, "tab_product", p.id, CHANGE_OP_UPDATE, "legal_name_id", None, "7")
        _chg(db, rid, "tab_attribute_value", 600 + p.id, CHANGE_OP_ADD, snap={"source_type": "1", "source_id": str(p.id), "value_text": "x"})
        _chg(db, rid, "tab_product_supplier_code", 700 + p.id, CHANGE_OP_ADD, snap={"product_id": str(p.id), "supplier_item_code": "A-001"})
    db.commit()
    data = _get(client_as(world.actor("a1")), object="product", id=ps[0].id)
    assert len(data["items"]) == 1 and _tables(data) == sorted([("tab_product", ps[0].id), ("tab_attribute_value", 600 + ps[0].id),
                                                                ("tab_product_supplier_code", 700 + ps[0].id)])


def test_attribute_value_of_another_source_type_is_not_mine(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    p = add_product(db, "HH9036")
    _grant(world, "a1", product=("read",))
    rid = _rid()
    _audit(db, "product", p.id, "product_attribute", "Lưu", rid)
    _chg(db, rid, "tab_attribute_value", 1, CHANGE_OP_ADD, snap={"source_type": "2", "source_id": str(p.id)})     # thương hiệu trùng số
    _chg(db, rid, "tab_attribute_value", 2, CHANGE_OP_ADD, snap={"source_type": "1", "source_id": str(p.id)})
    db.commit()
    assert _tables(_get(client_as(world.actor("a1")), object="product", id=p.id)) == [("tab_attribute_value", 2)]


def test_supplier_code_rows_and_message_hidden_from_viewer_without_bom_or_supplier_read(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    p = add_product(db, "HH9036")
    _grant(world, "a1", product=("read",))
    _grant(world, "a2", product=("read",), bom=("read",))
    _grant(world, "a3", product=("read",), supplier=("read",))
    rid = _rid()
    _audit(db, "product", p.id, "product_supplier_code", "Đổi mã A-001 của NGC9001", rid)
    _chg(db, rid, "tab_product_supplier_code", 5, CHANGE_OP_ADD, snap={"product_id": str(p.id), "supplier_item_code": "A-001"})
    db.commit()
    u0 = _get(client_as(world.actor("a1")), object="product", id=p.id)["items"][0]
    assert "A-001" not in u0["message"] and u0["changes"] == []
    for key in ("a2", "a3"):
        row = _get(client_as(world.actor(key)), object="product", id=p.id)["items"][0]
        assert "A-001" in row["message"] and len(row["changes"]) == 1


# ── Tên pháp lý: hai tầng ───────────────────────────────────────────────────────
def test_legal_name_history_resolves_records_and_their_children(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    n1, n2 = add_name(db, "Tên pháp lý giả 01"), add_name(db, "Tên pháp lý giả 02")
    r1, r2 = add_record(db, n1.id, 1), add_record(db, n2.id, 1)
    _grant(world, "a1", legal_name=("read",))
    rid = _rid()
    _audit(db, "legal_name", n1.id, "legal_change", "Sửa hồ sơ", rid)
    _chg(db, rid, "tab_legal_name", n1.id, CHANGE_OP_UPDATE, "name", "a", "b")
    _chg(db, rid, "tab_legal_name", n2.id, CHANGE_OP_UPDATE, "name", "c", "d")
    _chg(db, rid, "tab_legal_record", r1.id, CHANGE_OP_UPDATE, "record_no", "1", "2")
    _chg(db, rid, "tab_legal_record", r2.id, CHANGE_OP_UPDATE, "record_no", "1", "2")
    _chg(db, rid, "tab_legal_document", 31, CHANGE_OP_ADD, snap={"legal_record_id": str(r1.id), "doc_type": "2"})
    _chg(db, rid, "tab_legal_document", 32, CHANGE_OP_ADD, snap={"legal_record_id": str(r2.id), "doc_type": "2"})
    _chg(db, rid, "tab_legal_record_party", 41, CHANGE_OP_ADD, snap={"legal_record_id": str(r1.id)})
    _chg(db, rid, "tab_legal_record_scope", 51, CHANGE_OP_ADD, snap={"legal_record_id": str(r2.id)})
    db.commit()
    data = _get(client_as(world.actor("a1")), object="legal_name", id=n1.id)
    assert _tables(data) == sorted([("tab_legal_name", n1.id), ("tab_legal_record", r1.id), ("tab_legal_document", 31),
                                    ("tab_legal_record_party", 41)])


def test_grandchild_update_resolves_through_current_children_of_my_records(fk_db, world, client_as):  # noqa: F811
    from app.modules.legal_name.model import LegalDocument
    from san_pham_p3_factory_cr812 import add_doc
    db = fk_db
    n1, n2 = add_name(db, "Tên pháp lý giả 01"), add_name(db, "Tên pháp lý giả 02")
    d1 = add_doc(db, add_record(db, n1.id, 1).id)
    d2 = add_doc(db, add_record(db, n2.id, 1).id)
    _grant(world, "a1", legal_name=("read",))
    rid = _rid()
    _audit(db, "legal_name", n1.id, "legal_change", "Sửa giấy", rid)
    _chg(db, rid, "tab_legal_document", d1.id, CHANGE_OP_UPDATE, "is_renewing", "0", "1")
    _chg(db, rid, "tab_legal_document", d2.id, CHANGE_OP_UPDATE, "is_renewing", "0", "1")
    db.commit()
    assert db.query(LegalDocument).count() == 2
    assert _tables(_get(client_as(world.actor("a1")), object="legal_name", id=n1.id)) == [("tab_legal_document", d1.id)]


# ── Đường: tham số, phân trang, lọc, trần, số truy vấn ──────────────────────────
def test_route_validates_object_id_and_permission_per_object(fk_db, world, client_as):  # noqa: F811
    p = add_product(fk_db, "HH9036")
    _grant(world, "a1", product=("read",))
    c = client_as(world.actor("a1"))
    assert c.get(URL, params={"object": "supplier", "id": 1}).status_code == 422
    assert c.get(URL, params={"object": "product", "id": 0}).status_code == 422
    assert c.get(URL, params={"object": "product", "id": p.id, "limit": 201}).status_code == 422
    assert c.get(URL, params={"object": "product", "id": p.id, "views": "x"}).status_code == 422
    assert c.get(URL, params={"object": "product", "id": 999999}).status_code == 404
    assert c.get(URL, params={"object": "bom", "id": 1}).status_code == 403
    assert c.get(URL, params={"object": "legal_name", "id": 1}).status_code == 403
    assert client_as(world.actor("a2")).get(URL, params={"object": "product", "id": p.id}).status_code == 403   # không khóa nào


def test_pagination_views_filter_and_empty_request_id(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    p = add_product(db, "HH9036")
    _grant(world, "a1", product=("read",))
    for i in range(5):
        _audit(db, "product", p.id, "update", f"sửa {i}", None)                                       # request_id rỗng: có mặt, changes rỗng
    _audit(db, "product", p.id, "formula_view", "xem", None)
    _audit(db, "bom", p.id, "update", "đối tượng khác cùng id", None)
    db.commit()
    c = client_as(world.actor("a1"))
    page1 = _get(c, object="product", id=p.id, limit=4)
    assert len(page1["items"]) == 4 and page1["next_before_id"] == page1["items"][-1]["id"]
    ids = [i["id"] for i in page1["items"]]
    assert ids == sorted(ids, reverse=True) and all(i["changes"] == [] for i in page1["items"])
    page2 = _get(c, object="product", id=p.id, limit=4, before_id=page1["next_before_id"])
    assert len(page2["items"]) == 2 and page2["next_before_id"] is None
    assert [i["action"] for i in _get(c, object="product", id=p.id, views="only")["items"]] == ["formula_view"]
    none = _get(c, object="product", id=p.id, views="none")["items"]
    assert len(none) == 5 and all(i["action"] != "formula_view" for i in none)


def test_change_cap_sets_truncated(bom_world, client_as, monkeypatch):  # noqa: F811
    from app.modules.product_history import service
    db, world, bom, _o = bom_world
    _grant(world, "a1", bom=("read",))
    monkeypatch.setattr(service, "MAX_CHANGES", 5)
    rid = _rid()
    _audit(db, "bom", bom.id, "bom_change", "Sửa nhiều", rid)
    for i in range(8):
        _chg(db, rid, "tab_bom", bom.id, CHANGE_OP_UPDATE, "note", str(i), str(i + 1))
    db.commit()
    data = _get(client_as(world.actor("a1")), object="bom", id=bom.id)
    assert data["truncated"] is True and len(data["items"][0]["changes"]) == 5


def _count_queries(db, fn):
    hits = []
    hook = lambda *a, **k: hits.append(1)    # noqa: E731
    event.listen(db.get_bind(), "before_cursor_execute", hook)
    try:
        fn()
    finally:
        event.remove(db.get_bind(), "before_cursor_execute", hook)
    return len(hits)


def test_query_count_is_constant_between_a_small_and_a_large_page(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    p = add_product(db, "HH9036")
    _grant(world, "a1", product=("read",), supplier=("read",))
    for i in range(50):
        rid = _rid()
        _audit(db, "product", p.id, "product_supplier_code", f"Đổi {i}", rid)
        _chg(db, rid, "tab_product", p.id, CHANGE_OP_UPDATE, "name", str(i), str(i + 1))
        _chg(db, rid, "tab_attribute_value", 1000 + i, CHANGE_OP_UPDATE, "value_text", "a", "b")
        _chg(db, rid, "tab_product_supplier_code", 2000 + i, CHANGE_OP_ADD, snap={"product_id": str(p.id)})
    db.commit()
    c = client_as(world.actor("a1"))
    c.get(URL, params={"object": "product", "id": p.id, "limit": 3})                                      # làm nóng bộ đệm quyền
    few = _count_queries(db, lambda: c.get(URL, params={"object": "product", "id": p.id, "limit": 3}))
    many = _count_queries(db, lambda: c.get(URL, params={"object": "product", "id": p.id, "limit": 50}))
    assert few == many
