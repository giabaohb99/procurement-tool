"""duoc-CR-812 P3 đợt A: ghi tên pháp lý, hồ sơ, bên, phạm vi, giấy tờ (C21 phần ghi) — (S) SQLite bật khóa ngoài.

Ca đọc khóa dưới hai luồng song song (B1) chạy trên MySQL ở `scripts/kiem_san_pham_p3_mysql.py`; ở đây chỉ kiểm soi mã
(`with_for_update` có mặt ở đúng câu đọc) và kết quả nghiệp vụ.
"""
import inspect
from datetime import date

import pytest
from pydantic import ValidationError
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError

from app.modules.audit.model import AuditLog
from app.modules.legal_name import record_party_scope_service, record_service
from app.modules.legal_name.model import (LegalDocument, LegalName, LegalRecord, LegalRecordParty, LegalRecordScope)
from app.modules.legal_name.schema import LegalNameCreate
from app.modules.legal_name.schema_record import (LegalDocumentCreate, LegalRecordCreate, PartiesSet, ScopesSet)
from san_pham_p3_factory_cr812 import (add_brand, add_doc, add_name, add_product, add_record, add_supplier, client_as,  # noqa: F401
                                       fk_db, legal_client)


def _ok(res, code=200):
    assert res.status_code == code, res.text
    return res.json()["data"]


def _err(res, code=400):
    assert res.status_code == code, res.text
    return res.json()["error"]["message"]


def _count(db, model):
    return db.query(model).count()


# ── Tên pháp lý ─────────────────────────────────────────────────────────────────
def test_create_name_generates_code_and_search_text(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    data = _ok(c.post("/api/legal-names", json={"name": "Tên thử L9001", "active_ingredient": "Hoạt chất thử 5%"}), 201)
    assert data["code"] == "TEN-THU-L9001" and data["category"] == 9 and data["category_label"] == "Khác"
    row = fk_db.get(LegalName, data["id"])
    assert "ten thu l9001" in row.search_text and "hoat chat thu 5%" in row.search_text
    assert _ok(c.post("/api/legal-names", json={"name": "TEN THU L9001!"}), 201)["code"] == "TEN-THU-L9001-2"
    assert _ok(c.post("/api/legal-names", json={"name": "***"}), 201)["code"] == "LN"
    assert _ok(c.post("/api/legal-names", json={"name": "Tên thử L9002", "code": "MA-TAY"}), 201)["code"] == "MA-TAY"
    assert "Mã" in _err(c.post("/api/legal-names", json={"name": "Tên thử L9003", "code": "ma-tay"}))   # trùng so fold


def test_duplicate_name_after_fold_is_rejected(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    _ok(c.post("/api/legal-names", json={"name": "Tên thử L9001"}), 201)
    for dup in ("Ten thu l9001", "  TÊN  THỬ  L9001 "):
        assert "trùng" in _err(c.post("/api/legal-names", json={"name": dup}))
    other = _ok(c.post("/api/legal-names", json={"name": "Tên thử L9002"}), 201)
    assert "trùng" in _err(c.patch(f"/api/legal-names/{other['id']}", json={"name": "ten thu l9001"}))
    assert "không hợp lệ" in _err(c.post("/api/legal-names", json={"name": "Tên thử L9004", "category": 77}))


def test_update_name_rebuilds_search_text_and_ignores_null(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    nid = _ok(c.post("/api/legal-names", json={"name": "Tên thử L9001"}), 201)["id"]
    data = _ok(c.patch(f"/api/legal-names/{nid}", json={"name": "Tên thử L9009", "active_ingredient": "Chất B", "note": None}))
    assert data["name"] == "Tên thử L9009" and data["code"] == "TEN-THU-L9001"      # mã không đổi
    assert "l9009" in fk_db.get(LegalName, nid).search_text and "chat b" in fk_db.get(LegalName, nid).search_text
    assert _ok(c.patch(f"/api/legal-names/{nid}", json={"is_active": False}))["is_active"] is False


def test_search_text_is_built_even_with_bare_session(db):
    """Đường script (P7) ghi bằng phiên trần cũng được dựng search_text (sự kiện mapper, quyết 12)."""
    row = LegalName(code="X", name="Tên thử L9001", active_ingredient="Đạm")
    db.add(row)
    db.commit()
    assert row.search_text == "ten thu l9001 dam"
    row.name = "Tên thử L9002"
    db.commit()
    assert row.search_text.startswith("ten thu l9002")


def test_list_and_detail(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    a = add_name(fk_db, "Tên thử L9001", category=1)
    add_name(fk_db, "Tên thử L9002", category=2)
    add_record(fk_db, a.id)
    add_product(fk_db, "P1", legal_name_id=a.id)
    data = _ok(c.get("/api/legal-names", params={"q": "l9001"}))
    assert data["total"] == 1 and data["items"][0]["record_count"] == 1 and data["items"][0]["product_count"] == 1
    assert _ok(c.get("/api/legal-names", params={"category": 2}))["total"] == 1
    assert _ok(c.get("/api/legal-names", params={"q": "x"}))["total"] == 2          # dưới 2 ký tự bỏ qua
    assert _ok(c.get("/api/legal-names", params={"sort_by": "name", "sort_dir": "desc"}))["items"][0]["name"].endswith("L9002")
    assert _err(c.get("/api/legal-names/99999"), 404)


def test_detail_query_count_is_fixed(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    fk_db.commit()
    counts = []
    for docs in (2, 20):
        r = add_record(fk_db, n.id, no=docs)
        for _ in range(docs):
            add_doc(fk_db, r.id)
        seen = []
        engine = fk_db.get_bind()

        def _count_sql(conn, cursor, statement, *a):
            seen.append(statement)

        event.listen(engine, "before_cursor_execute", _count_sql)
        try:
            c.get(f"/api/legal-names/{n.id}")
        finally:
            event.remove(engine, "before_cursor_execute", _count_sql)
        counts.append(sum(1 for s in seen if s.lstrip().upper().startswith("SELECT") and "tab_legal" in s))
    assert counts[0] == counts[1], counts


def test_delete_name_blocked_when_product_linked(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    add_product(fk_db, "P1", legal_name_id=n.id)
    msg = _err(c.delete(f"/api/legal-names/{n.id}"))
    assert "1 mã sản phẩm" in msg and "ngưng dùng" in msg
    assert fk_db.get(LegalName, n.id) is not None


def test_delete_name_cascades_children_and_logs_each(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    add_doc(fk_db, r.id)
    sup = add_supplier(fk_db, "S1", is_processor=True)
    fk_db.add_all([LegalRecordParty(legal_record_id=r.id, party_name="Bên nhận A (giả)", supplier_id=sup.id),
                   LegalRecordScope(legal_record_id=r.id, supplier_id=sup.id)])
    fk_db.commit()
    _ok(c.delete(f"/api/legal-names/{n.id}"))
    for model in (LegalName, LegalRecord, LegalDocument, LegalRecordParty, LegalRecordScope):
        assert _count(fk_db, model) == 0


# ── Hồ sơ ───────────────────────────────────────────────────────────────────────
def test_one_record_per_name_and_logs(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    first = _ok(c.post(f"/api/legal-names/{n.id}/records", json={"note": "Hồ sơ giả"}), 201)
    assert "đã có hồ sơ" in _err(c.post(f"/api/legal-names/{n.id}/records", json={}))       # duoc-CR-919: mỗi pháp lý một hồ sơ
    assert first["record_no"] == 1
    assert first["biz_status_label"] == "Đang kinh doanh"
    logs = fk_db.query(AuditLog).filter_by(entity="legal_name", entity_id=n.id, action="legal_change").all()
    assert len(logs) == 1
    assert _err(c.post("/api/legal-names/99999/records", json={}), 404)


def test_record_code_and_company_validation(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    assert "Tình trạng" in _err(c.post(f"/api/legal-names/{n.id}/records", json={"biz_status": 9}))
    assert "Không có công ty" in _err(c.post(f"/api/legal-names/{n.id}/records", json={"invoice_in_company_id": 99999}))
    from app.modules.company.model import Company
    comp = fk_db.get(Company, world.co["A"])
    comp.is_active = False
    fk_db.commit()
    assert "ngưng dùng" in _err(c.post(f"/api/legal-names/{n.id}/records", json={"invoice_in_company_id": comp.id}))
    comp.is_active = True
    fk_db.commit()
    rec = _ok(c.post(f"/api/legal-names/{n.id}/records", json={"invoice_in_company_id": comp.id}), 201)
    # Gửi lại nguyên giá trị cũ khi công ty đã ngưng: không 400 (chỉ kiểm khi đặt mới)
    comp.is_active = False
    fk_db.commit()
    assert _ok(c.patch(f"/api/legal-records/{rec['id']}", json={"invoice_in_company_id": comp.id, "note": "x"}))["note"] == "x"


def test_two_records_may_share_party_and_one_record_two_parties(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    sup = add_supplier(fk_db, "S1")
    r1, r2 = add_record(fk_db, n.id, 1), add_record(fk_db, n.id, 2)
    for rid in (r1.id, r2.id):
        _ok(c.put(f"/api/legal-records/{rid}/parties", json={"items": [
            {"party_role": 2, "supplier_id": sup.id}, {"party_role": 1, "party_name": "Bên cho thuê (giả)"}]}))
    assert _count(fk_db, LegalRecordParty) == 4
    assert fk_db.query(LegalRecordParty).filter_by(supplier_id=sup.id).first().party_name == sup.name   # chép tên từ danh mục


def test_delete_record_logs_and_removes_children(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    add_doc(fk_db, r.id)
    _ok(c.delete(f"/api/legal-records/{r.id}"))
    assert _count(fk_db, LegalRecord) == 0 and _count(fk_db, LegalDocument) == 0
    assert _err(c.delete(f"/api/legal-records/{r.id}"), 404)


# ── Bên: phần chênh ─────────────────────────────────────────────────────────────
def _party_logs(db, name_id):
    return db.query(AuditLog).filter_by(entity="legal_name", entity_id=name_id, action="legal_change").count()


def test_parties_diff_resend_unchanged_writes_nothing(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    data = _ok(c.put(f"/api/legal-records/{r.id}/parties", json={"items": [
        {"party_role": 1, "party_name": "Bên A (giả)"}, {"party_role": 2, "party_name": "Bên B (giả)"}]}))
    parties = data["parties"]
    assert len(parties) == 2 and _party_logs(fk_db, n.id) == 1
    before = {p["id"] for p in parties}
    # gửi lại nguyên: không ghi, không nhật ký
    _ok(c.put(f"/api/legal-records/{r.id}/parties", json={"items": parties}))
    assert _party_logs(fk_db, n.id) == 1
    # sửa một dòng, bỏ dòng kia, thêm dòng mới
    items = [{**parties[0], "party_name": "Bên A đổi (giả)"}, {"party_role": 3, "party_name": "Bên C (giả)"}]
    after = _ok(c.put(f"/api/legal-records/{r.id}/parties", json={"items": items}))["parties"]
    assert [p["party_name"] for p in after] == ["Bên A đổi (giả)", "Bên C (giả)"]
    assert after[0]["id"] in before and after[1]["id"] not in before
    assert _party_logs(fk_db, n.id) == 2
    assert fk_db.query(AuditLog).filter_by(entity="legal_name", entity_id=n.id).order_by(AuditLog.id.desc()).first().message \
        .endswith("thêm 1, sửa 1, xóa 1")


def test_parties_validation(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    r, other = add_record(fk_db, n.id, 1), add_record(fk_db, n.id, 2)
    sup = add_supplier(fk_db, "S1")
    foreign = LegalRecordParty(legal_record_id=other.id, party_name="Bên khác (giả)")
    fk_db.add(foreign)
    fk_db.commit()
    url = f"/api/legal-records/{r.id}/parties"
    assert "không thuộc hồ sơ này" in _err(c.put(url, json={"items": [{"id": foreign.id, "party_name": "x"}]}))
    assert "Mỗi bên phải có tên" in _err(c.put(url, json={"items": [{"party_role": 1}]}))
    assert "Vai" in _err(c.put(url, json={"items": [{"party_role": 5, "party_name": "x"}]}))
    assert "Không có nhà cung cấp" in _err(c.put(url, json={"items": [{"supplier_id": 9999}]}))
    assert "hai dòng trùng id" in _err(c.put(url, json={"items": [{"id": 1, "party_name": "x"}, {"id": 1, "party_name": "y"}]}))
    # nhà cung cấp ngưng: đặt mới 400, dòng cũ gửi lại nguyên 200
    ok = _ok(c.put(url, json={"items": [{"supplier_id": sup.id}]}))["parties"]
    sup.is_active = False
    fk_db.commit()
    assert "ngưng dùng" in _err(c.put(url, json={"items": [*ok, {"supplier_id": sup.id}]}))
    _ok(c.put(url, json={"items": ok}))
    assert _err(c.put("/api/legal-records/99999/parties", json={"items": []}), 404)


def test_party_and_scope_list_limits(fk_db, world, client_as):  # noqa: F811
    with pytest.raises(ValidationError):
        PartiesSet(items=[{"party_name": "x"}] * 51)
    PartiesSet(items=[{"party_name": "x"}] * 50)
    with pytest.raises(ValidationError):
        ScopesSet(items=[{"brand_id": 1}] * 201)


# ── Phạm vi ─────────────────────────────────────────────────────────────────────
def test_scope_one_target_and_service_rules(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    brand = add_brand(fk_db, "B1", "Hiệu thử")
    prod = add_product(fk_db, "P1")
    plain, factory = add_supplier(fk_db, "S1"), add_supplier(fk_db, "S2", is_processor=True)
    url = f"/api/legal-records/{r.id}/scopes"
    assert "đúng một" in _err(c.put(url, json={"items": [{"brand_id": brand.id, "product_id": prod.id}]}))
    assert "đúng một" in _err(c.put(url, json={"items": [{"note": "trống"}]}))
    assert "trùng nhau" in _err(c.put(url, json={"items": [{"brand_id": brand.id}, {"brand_id": brand.id, "note": "lặp"}]}))
    assert "nơi gia công" in _err(c.put(url, json={"items": [{"supplier_id": plain.id}]}))
    assert "Quan hệ chỉ dùng" in _err(c.put(url, json={"items": [{"brand_id": brand.id, "relation_type": 1}]}))
    assert "Quan hệ không hợp lệ" in _err(c.put(url, json={"items": [{"supplier_id": factory.id, "relation_type": 8}]}))
    assert "Không có thương hiệu" in _err(c.put(url, json={"items": [{"brand_id": 9999}]}))
    data = _ok(c.put(url, json={"items": [{"brand_id": brand.id}, {"product_id": prod.id},
                                          {"supplier_id": factory.id, "relation_type": 3}, {"company_id": world.co["A"]}]}))
    assert len(data["scopes"]) == 4
    # gửi lại nguyên: không ghi
    logs = _party_logs(fk_db, n.id)
    _ok(c.put(url, json={"items": data["scopes"]}))
    assert _party_logs(fk_db, n.id) == logs
    # nơi gia công cũ bị tắt cờ rồi gửi lại nguyên: vẫn 200 (chỉ kiểm khi đặt mới)
    factory.is_processor = False
    fk_db.commit()
    _ok(c.put(url, json={"items": data["scopes"]}))


def test_scope_check_constraint_rejects_direct_sql(fk_db):
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    brand = add_brand(fk_db, "B1", "Hiệu thử")
    prod = add_product(fk_db, "P1")
    for kw in ({}, {"brand_id": brand.id, "product_id": prod.id}):
        fk_db.add(LegalRecordScope(legal_record_id=r.id, **kw))
        with pytest.raises(IntegrityError):
            fk_db.commit()
        fk_db.rollback()
    fk_db.add(LegalRecordScope(legal_record_id=r.id, brand_id=brand.id))
    fk_db.commit()


def test_scope_query_count_does_not_grow_with_rows(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    product_ids = [add_product(fk_db, f"P{i}").id for i in range(30)]
    warm = add_record(fk_db, n.id, no=99)
    _ok(c.put(f"/api/legal-records/{warm.id}/scopes", json={"items": [{"product_id": product_ids[0]}]}))   # làm nóng bộ nhớ đệm quyền
    counts = []
    for size in (2, 30):
        r = add_record(fk_db, n.id, no=size)
        seen = []
        engine = fk_db.get_bind()

        def _count_sql(conn, cursor, statement, *a):
            seen.append(statement)

        event.listen(engine, "before_cursor_execute", _count_sql)
        try:
            _ok(c.put(f"/api/legal-records/{r.id}/scopes", json={"items": [{"product_id": pid} for pid in product_ids[:size]]}))
        finally:
            event.remove(engine, "before_cursor_execute", _count_sql)
        counts.append(sum(1 for s in seen if s.lstrip().upper().startswith("SELECT")))
    assert counts[0] == counts[1], counts


# ── Giấy tờ ─────────────────────────────────────────────────────────────────────
def test_document_date_rules(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    url = f"/api/legal-records/{r.id}/documents"
    assert "trước ngày" in _err(c.post(url, json={"doc_type": 2, "valid_from": "2026-05-01", "valid_to": "2026-04-01"}))
    # duoc-CR-914 (L8): hết hạn trước ngày cấp cũng 400, đúng ngày cấp thì được
    assert "trước ngày cấp" in _err(c.post(url, json={"doc_type": 2, "issued_date": "2026-05-01", "valid_to": "2026-04-30"}))
    same = _ok(c.post(url, json={"doc_type": 2, "issued_date": "2026-05-01", "valid_to": "2026-05-01"}), 201)
    assert "trước ngày cấp" in _err(c.patch(f"/api/legal-documents/{same['id']}", json={"issued_date": "2026-06-01"}))
    perpetual = _ok(c.post(url, json={"doc_type": 2, "is_perpetual": True}), 201)
    assert perpetual["valid_to"] is None and perpetual["is_perpetual"] is True
    assert _err(c.post(url, json={"doc_type": 2, "valid_to": "2026-13-01"}), 422)
    assert _err(c.post(url, json={"doc_type": 2, "valid_to": "9999-01-01"}), 422)
    assert "Loại giấy tờ" in _err(c.post(url, json={"doc_type": 99}))
    assert "Không có nhà cung cấp" in _err(c.post(url, json={"doc_type": 2, "supplier_id": 999}))
    doc = _ok(c.post(url, json={"doc_type": 5, "doc_no": "GIẢ-001", "valid_to": "2027-01-01"}), 201)
    assert doc["doc_type_label"] == "Thông báo tiếp nhận hợp quy"
    # sửa: ngày hết hạn trước ngày bắt đầu 400; xóa ngày bằng null
    assert "trước ngày" in _err(c.patch(f"/api/legal-documents/{doc['id']}", json={"valid_from": "2028-01-01"}))
    assert _ok(c.patch(f"/api/legal-documents/{doc['id']}", json={"valid_to": None}))["valid_to"] is None
    assert _ok(c.patch(f"/api/legal-documents/{doc['id']}", json={"is_renewing": True, "renewal_note": "Đang ký"}))["is_renewing"]


def test_old_document_with_wrong_dates_can_still_edit_other_fields(fk_db, world, client_as):  # noqa: F811
    from datetime import date
    c = legal_client(world, client_as)
    rec = add_record(fk_db, add_name(fk_db).id)
    old = add_doc(fk_db, rec.id, 2, issued_date=date(2026, 5, 1), valid_to=date(2026, 4, 1))
    assert _ok(c.patch(f"/api/legal-documents/{old.id}", json={"note": "xin lại bản gốc"}))["note"] == "xin lại bản gốc"
    assert "trước ngày cấp" in _err(c.patch(f"/api/legal-documents/{old.id}", json={"valid_to": "2026-04-02"}))


def test_document_renewal_deactivates_old_in_same_transaction(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    r, other = add_record(fk_db, n.id, 1), add_record(fk_db, n.id, 2)
    old = add_doc(fk_db, r.id)
    foreign = add_doc(fk_db, other.id)
    url = f"/api/legal-records/{r.id}/documents"
    assert "không thuộc hồ sơ này" in _err(c.post(url, json={"doc_type": 2, "replaces_id": foreign.id}))
    new = _ok(c.post(url, json={"doc_type": 2, "valid_to": "2035-01-01", "replaces_id": old.id}), 201)
    fk_db.expire_all()
    assert fk_db.get(LegalDocument, old.id).is_active is False and new["is_active"] is True
    assert "đã ngưng" in _err(c.post(url, json={"doc_type": 2, "replaces_id": old.id}))
    assert fk_db.get(LegalDocument, foreign.id).is_active is True
    _ok(c.delete(f"/api/legal-documents/{new['id']}"))
    assert _err(c.delete(f"/api/legal-documents/{new['id']}"), 404)


def test_string_limits_and_url(fk_db):
    with pytest.raises(ValidationError):
        LegalNameCreate(name="x" * 256)
    LegalNameCreate(name="x" * 255)
    with pytest.raises(ValidationError):
        LegalDocumentCreate(doc_type=2, doc_no="x" * 101)
    with pytest.raises(ValidationError):
        LegalRecordCreate(note="x" * 501)
    with pytest.raises(ValidationError):
        LegalRecordCreate(document_url="javascript:alert(1)")
    assert LegalRecordCreate(document_url="https://thu-muc.example/ho-so").document_url.startswith("https://")
    assert LegalRecordCreate(document_url="").document_url == ""


def test_party_name_limit_over_http(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    assert _err(c.put(f"/api/legal-records/{r.id}/parties", json={"items": [{"party_name": "x" * 256}]}), 422)


def test_reads_inside_write_paths_use_for_update():
    """B1: câu đọc dùng để tính ghi phải là đọc khóa (soi mã; ca hai luồng ở MySQL)."""
    assert "with_for_update" in inspect.getsource(record_service.create_record)
    assert "lock_row" in inspect.getsource(record_service.create_record)
    for fn in (record_party_scope_service.set_parties, record_party_scope_service.set_scopes):
        src = inspect.getsource(fn)
        assert "lock_rows(" in src and "lock_row(" in src, fn.__name__
    from app.modules.legal_name import locking
    assert inspect.getsource(locking.lock_rows).count("with_for_update") == 1
    assert "populate_existing" in inspect.getsource(locking.lock_row)


def test_no_bulk_delete_on_legal_tables():
    """Xóa luôn qua ORM để bộ theo dõi ghi từng dòng con: cấm `query.delete()` trên năm bảng."""
    import pathlib, re
    root = pathlib.Path(inspect.getsourcefile(record_service)).parent
    bad = [p.name for p in root.glob("*.py") if re.search(r"query\(Legal\w+\)[^\n]*\.delete\(", p.read_text())]
    assert bad == []


# ── Sửa theo rà mã (N1, N2, N3, G3) ─────────────────────────────────────────────
def test_link_products_locks_name_row_before_copying_text():
    """N1: đường gắn tên khóa dòng tên (cùng chỗ `update_name` khóa) trước khi chép chữ; ca chạy đua thật ở MySQL (script kiem_san_pham_p3_mysql_ca)."""
    from app.modules.legal_name import product_link_service
    src = inspect.getsource(product_link_service)
    assert src.index("_lock_name(db, legal_name_id) if") < src.index("_lock_products(db, products)\n") and "lock_row(db, LegalName" in src and "db.get(LegalName" not in src


def test_link_products_unknown_name_is_still_400(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    p = add_product(fk_db, "PN1")
    assert "id 9999" in _err(c.put("/api/products/legal-name", json={"product_ids": [p.id], "legal_name_id": 9999}))


@pytest.mark.parametrize("model,columns", [
    (LegalDocument, ("doc_no", "note", "renewal_note")), (LegalRecord, ("document_url", "source_ref", "note")),
    (LegalRecordParty, ("party_name", "note")), (LegalName, ("note",)), (LegalRecordScope, ("note",))])
def test_change_log_masks_free_text_columns_of_legal_tables(model, columns):
    """N2: nhật ký hệ thống không chép chữ của bảng pháp lý (khóa quyền `legal_name`); cột có thật ở model, cột khác vẫn ghi."""
    from app.core.change_tracker import _is_allowed
    real = {c.name for c in model.__table__.columns}
    for col in columns:
        assert col in real, col
        assert _is_allowed(model.__tablename__, col) is False, col
    assert _is_allowed(model.__tablename__, "is_active") is True


def test_blank_source_ref_is_stored_as_null_so_two_records_coexist(fk_db, world, client_as):  # noqa: F811
    """N3: `source_ref` rỗng hay toàn khoảng trắng thành NULL; hai hồ sơ cùng gửi rỗng không đập ràng buộc duy nhất."""
    c = legal_client(world, client_as)
    n, m, k = (add_name(fk_db, f"Tên thử L90{i}") for i in (1, 2, 3))
    a = _ok(c.post(f"/api/legal-names/{n.id}/records", json={"source_ref": ""}), 201)
    b = _ok(c.post(f"/api/legal-names/{m.id}/records", json={"source_ref": "   "}), 201)
    assert LegalRecordCreate(source_ref="  ").source_ref is None
    assert [fk_db.get(LegalRecord, r["id"]).source_ref for r in (a, b)] == [None, None]
    third = _ok(c.post(f"/api/legal-names/{k.id}/records", json={"source_ref": " GIẢ-1 "}), 201)
    assert fk_db.get(LegalRecord, third["id"]).source_ref == "GIẢ-1"


def test_delete_name_log_records_cascade_counts(fk_db, world, client_as):  # noqa: F811
    """G3: nhật ký xóa tên ghi số hồ sơ, giấy, dây tệp bị xóa kèm."""
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    r1 = add_record(fk_db, n.id)
    for doc_type in (2, 3, 4):
        add_doc(fk_db, r1.id, doc_type)
    _ok(c.delete(f"/api/legal-names/{n.id}"))
    log = fk_db.query(AuditLog).filter_by(entity="legal_name", entity_id=n.id, action="delete").one()
    assert "1 hồ sơ" in log.message and "3 giấy tờ" in log.message and "0 dây tệp" in log.message
