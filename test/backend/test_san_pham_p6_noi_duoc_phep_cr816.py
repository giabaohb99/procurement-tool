"""duoc-CR-816 P6-06 (hàm lõi): `list_allowed_processors` — nơi gia công được phép theo hồ sơ pháp lý đang áp cho mã — (S) SQLite."""
from sqlalchemy import event

from quyen_tab_san_pham_cr927 import grant_with_tabs
from app.modules.allowed_processor.service import list_allowed_processors
from app.modules.legal_name.legal_check import check_product_legal
from san_pham_p1_factory_cr809 import add_brand, add_product, fk_db  # noqa: F401
from san_pham_p3_factory_cr812 import TODAY, add_supplier, make_checked_product


def _proc(db, code):
    return add_supplier(db, code, f"Nơi gia công {code} (giả)", is_processor=True)


def test_record_with_processor_scope_and_record_without_it_means_unrestricted(fk_db):  # noqa: F811
    db = fk_db
    a = _proc(db, "NGC9001")
    p = make_checked_product(db, records=[[(2, 400)], [(2, 400)]], code="HH9036", scopes={1: [("supplier_id", a.id)]})
    out = list_allowed_processors(db, [p.id])[p.id]
    assert out.has_records and out.unrestricted                                            # hồ sơ 2 không giới hạn nơi làm
    assert [x["code"] for x in out.processors] == ["NGC9001"] and out.processors[0]["record_no"] == 1


def test_only_scoped_records_means_restricted_to_the_union(fk_db):  # noqa: F811
    db = fk_db
    a, b = _proc(db, "NGC9001"), _proc(db, "NGC9002")
    p = make_checked_product(db, records=[[(2, 400)], [(2, 400)]], code="HH9036",
                             scopes={1: [("supplier_id", a.id)], 2: [("supplier_id", b.id)]})
    out = list_allowed_processors(db, [p.id])[p.id]
    assert out.has_records and not out.unrestricted
    assert {x["code"] for x in out.processors} == {"NGC9001", "NGC9002"}
    assert set(out.processors[0]) == {"supplier_id", "code", "name", "legal_record_id", "record_no", "legal_name", "relation_type",
                                      "relation_label", "expiry_state", "is_renewing"}


def test_product_without_legal_name_has_no_records_and_is_unrestricted(fk_db):  # noqa: F811
    p = add_product(fk_db, "HH9037")
    out = list_allowed_processors(fk_db, [p.id])[p.id]
    assert (out.has_records, out.unrestricted, out.processors) == (False, True, [])
    assert list_allowed_processors(fk_db, [999999]) == {} and list_allowed_processors(fk_db, []) == {}


def test_record_limited_to_another_brand_does_not_apply(fk_db):  # noqa: F811
    db = fk_db
    ida, other = add_brand(db, "IDA"), add_brand(db, "XYZ", "XYZ")
    p = make_checked_product(db, docs=[(2, 400)], code="HH9036", brand_id=ida.id, scopes={1: [("brand_id", other.id)]})
    out = list_allowed_processors(db, [p.id])[p.id]
    assert (out.has_records, out.unrestricted, out.processors) == (False, True, [])


def test_company_dimension_filters_records_and_empty_company_does_not(fk_db):  # noqa: F811
    from app.modules.company.model import Company
    db = fk_db
    c1, c2 = Company(code="C1", name="Công ty một (giả)"), Company(code="C2", name="Công ty hai (giả)")
    db.add_all([c1, c2])
    db.commit()
    p = make_checked_product(db, docs=[(2, 400)], code="HH9036", scopes={1: [("company_id", c1.id)]})
    assert list_allowed_processors(db, [p.id], company_id=c1.id)[p.id].has_records
    assert not list_allowed_processors(db, [p.id], company_id=c2.id)[p.id].has_records
    assert list_allowed_processors(db, [p.id])[p.id].has_records                            # công ty trống: không loại


def test_expiry_state_matches_check_product_legal_and_query_count_is_constant(fk_db):  # noqa: F811
    db = fk_db
    a = _proc(db, "NGC9001")
    ps = [make_checked_product(db, docs=[(2, -3 if i else 400)], code=f"HH90{i:02d}", name=f"Tên thử L90{i:02d}",
                               scopes={1: [("supplier_id", a.id)]}) for i in range(1, 4)]
    out = list_allowed_processors(db, [p.id for p in ps])
    chk = check_product_legal(db, [p.id for p in ps], today=TODAY, detail=True)
    for p in ps:
        rec_states = {r["id"]: r["state"] for r in chk[p.id].records}
        assert out[p.id].processors
        assert [x["expiry_state"] for x in out[p.id].processors] == [rec_states[x["legal_record_id"]] for x in out[p.id].processors]

    def count(ids):
        hits = []
        hook = lambda *a, **k: hits.append(1)    # noqa: E731
        event.listen(db.get_bind(), "before_cursor_execute", hook)
        try:
            list_allowed_processors(db, ids)
        finally:
            event.remove(db.get_bind(), "before_cursor_execute", hook)
        return len(hits)

    extra = [add_product(db, f"X{i}").id for i in range(20)]
    assert count([ps[0].id, ps[1].id]) == count([p.id for p in ps] + extra) == 2


# ── Đường API: ô chọn nơi gia công (F5) và ma trận B12 (F4) ─────────────────────
import pytest  # noqa: E402

from san_pham_p3_factory_cr812 import add_doc, add_name, add_record  # noqa: E402
from hdld_factory import client_as  # noqa: F401,E402
from app.modules.legal_name.model import LegalRecordScope  # noqa: E402


def _login(world, client_as, key, **ents):  # noqa: F811
    grant_with_tabs(world, key, **ents)
    return client_as(world.actor(key))


@pytest.fixture
def matrix(fk_db):  # noqa: F811
    """Hai nơi gia công, hai tên pháp lý: tên 1 có hồ sơ giới hạn nơi A và hồ sơ không giới hạn; tên 2 giới hạn nơi B."""
    db = fk_db
    a, b = _proc(db, "NGC9001"), _proc(db, "NGC9002")
    add_supplier(db, "NCC9003", "Nhà cung cấp thường (giả)")                        # không phải nơi gia công
    add_supplier(db, "NGC9004", "Nơi gia công ngưng (giả)", is_processor=True, is_active=False)
    n1, n2 = add_name(db, "Tên pháp lý giả 01"), add_name(db, "Tên pháp lý giả 02")
    r1, r2, r3 = add_record(db, n1.id, 1), add_record(db, n1.id, 2), add_record(db, n2.id, 1)
    add_doc(db, r1.id, 2)
    db.add_all([LegalRecordScope(legal_record_id=r1.id, supplier_id=a.id, relation_type=1, note="ghi chú A"),
                LegalRecordScope(legal_record_id=r3.id, supplier_id=b.id, relation_type=2)])
    db.commit()
    return db, a, b, n1, n2, r1, r2, r3


def test_processor_options_gate_shape_filter_and_limits(matrix, world, client_as):  # noqa: F811
    db, a, b, *_ = matrix
    for key, ents in (("a1", {"product": ("read",)}), ("a2", {"product": ("read",), "supplier": ("read",)})):
        assert _login(world, client_as, key, **ents).get("/api/processors/options").status_code == 403
    for key, ent in (("a3", "bom"), ("b1", "legal_name")):
        c = _login(world, client_as, key, **{ent: ("read",)})
        rows = c.get("/api/processors/options").json()["data"]
        assert [r["code"] for r in rows] == ["NGC9001", "NGC9002"] and set(rows[0]) == {"id", "code", "name"}
    c = _login(world, client_as, "a3", bom=("read",))
    assert [r["code"] for r in c.get("/api/processors/options", params={"q": "9002"}).json()["data"]] == ["NGC9002"]
    assert [r["code"] for r in c.get("/api/processors/options", params={"q": "NGC9001 (g"}).json()["data"]] == ["NGC9001"]
    assert c.get("/api/processors/options", params={"q": "%"}).json()["data"] == []            # ký tự đại diện không khớp tất cả
    assert c.get("/api/processors/options", params={"q": "x" * 101}).status_code == 422
    assert c.get("/api/processors/options", params={"limit": 51}).status_code == 422


def test_allowed_matrix_is_403_for_plain_readers_and_lists_scope_rows_for_bom_or_legal_readers(matrix, world, client_as):  # noqa: F811
    for key, ents in (("a1", {"product": ("read",)}), ("a2", {"supplier": ("read",)})):
        assert _login(world, client_as, key, **ents).get("/api/allowed-processors").status_code == 403
    for key, ent in (("a3", "bom"), ("b1", "legal_name")):
        body = _login(world, client_as, key, **{ent: ("read",)}).get("/api/allowed-processors").json()["data"]
        assert body["total"] == 2 and "unrestricted_records" not in body
        row = [i for i in body["items"] if i["processor_code"] == "NGC9001"][0]
        assert row["record_no"] == 1 and row["relation_label"] and row["note"] == "ghi chú A"
        assert row["expiry_state"] in (0, 1, 2, 3, 4, 5) and "expiry_label" in row
        assert row["biz_status"] and row["biz_status_label"]


def test_allowed_matrix_filters_and_unrestricted_group(matrix, world, client_as):  # noqa: F811
    db, a, b, n1, n2, r1, r2, r3 = matrix
    c = _login(world, client_as, "a1", bom=("read",))
    get = lambda **p: c.get("/api/allowed-processors", params=p).json()["data"]    # noqa: E731
    assert [i["processor_id"] for i in get(processor_id=b.id)["items"]] == [b.id]
    assert get(legal_name_id=n1.id)["total"] == 1
    assert get(legal_name_id=n1.id)["unrestricted_records"] == []
    assert get(legal_name_id=r2.legal_name_id)["unrestricted_records"] == [{"record_id": r2.id, "record_no": 1}]
    assert get(legal_name_id=n2.id)["unrestricted_records"] == []
    assert get(relation_type=2)["total"] == 1 and get(name_type=99)["total"] == 0 and get(biz_status=99)["total"] == 0


def test_allowed_matrix_keyword_search(matrix, world, client_as):  # noqa: F811
    """duoc-CR-910: ô tìm khớp mã, tên nơi gia công, tên pháp lý, ghi chú; ký tự đại diện là chữ thường; cộng dồn với ô lọc."""
    db, a, b, n1, n2, *_ = matrix
    c = _login(world, client_as, "a1", bom=("read",))
    get = lambda **p: c.get("/api/allowed-processors", params=p).json()["data"]    # noqa: E731
    found = lambda **p: [i["processor_code"] for i in get(**p)["items"]]           # noqa: E731
    assert found(q="9002") == ["NGC9002"] and found(q=b.name) and found(q="  pháp lý giả 01 ") == ["NGC9001"]
    assert found(q=n2.code) == ["NGC9002"] and found(q="ghi chú A") == ["NGC9001"]
    assert get(q="   ")["total"] == 2 and get(q="%")["total"] == 0 and get(q="_")["total"] == 0
    assert get(q="pháp lý giả", processor_id=b.id)["total"] == 1 and get(q="9001", processor_id=b.id)["total"] == 0
    assert c.get("/api/allowed-processors", params={"q": "x" * 101}).status_code == 422


def test_search_without_d_stroke_finds_vietnamese_names(matrix, world, client_as):  # noqa: F811
    """duoc-CR-917: gõ *d* phải ra tên có *đ* và ngược lại, ở cả ma trận lẫn ô chọn nơi gia công."""
    db, a, *_ = matrix
    a.name = "Nơi gia công Đại giả"
    db.commit()
    c = _login(world, client_as, "a1", bom=("read",))
    for key in ("Dại giả", "Đại giả"):
        assert [i["processor_code"] for i in c.get("/api/allowed-processors", params={"q": key}).json()["data"]["items"]] == ["NGC9001"]
        assert [i["code"] for i in c.get("/api/processors/options", params={"q": key}).json()["data"]] == ["NGC9001"]


def test_allowed_matrix_sort_keys_both_directions_and_validation(matrix, world, client_as):  # noqa: F811
    c = _login(world, client_as, "a1", bom=("read",))
    for key, field in (("processor_name", "processor_name"), ("legal_name", "legal_name"), ("record_no", "record_no")):
        up = [i[field] for i in c.get("/api/allowed-processors", params={"sort_by": key, "sort_dir": "asc"}).json()["data"]["items"]]
        down = [i[field] for i in c.get("/api/allowed-processors", params={"sort_by": key, "sort_dir": "desc"}).json()["data"]["items"]]
        assert up == sorted(up) and down == sorted(down, reverse=True)
    assert c.get("/api/allowed-processors", params={"sort_by": "id"}).status_code == 422
    assert c.get("/api/allowed-processors", params={"sort_dir": "up"}).status_code == 422
    assert c.get("/api/allowed-processors", params={"page_size": 201}).status_code == 422
    assert c.get("/api/allowed-processors", params={"page": 2, "page_size": 1}).json()["data"]["items"][0]["processor_code"] == "NGC9002"


def test_matrix_query_count_is_constant(matrix, world, client_as):  # noqa: F811
    db = matrix[0]
    c = _login(world, client_as, "a1", bom=("read",))

    def count():
        hits = []
        hook = lambda *a, **k: hits.append(1)    # noqa: E731
        event.listen(db.get_bind(), "before_cursor_execute", hook)
        try:
            c.get("/api/allowed-processors")
        finally:
            event.remove(db.get_bind(), "before_cursor_execute", hook)
        return len(hits)

    count()
    before = count()
    n = add_name(db, "Tên pháp lý giả 09")
    for i in range(1, 6):
        rec = add_record(db, n.id, i)
        add_doc(db, rec.id, 2)
        db.add(LegalRecordScope(legal_record_id=rec.id, supplier_id=matrix[1].id, relation_type=1))
    db.commit()
    count()                                                                  # làm nóng lại bộ đệm quyền sau lần commit
    assert count() == before
