"""duoc-CR-812 P3 đợt A: chặn xóa năm bảng cha, hoàn tác lô, gộp công ty (E8 phần pháp lý) — (S) SQLite bật khóa ngoài.

Phần tệp đính kèm (F11: `legal_document`, `product_artwork`, `product_certificate`, dọn dây khi xóa giấy / hồ sơ / tên / mã)
thuộc đợt B, thêm vào tệp này khi làm.
"""
from quyen_tab_san_pham_cr927 import grant_with_tabs
from types import SimpleNamespace

import pytest

from app.core import reference_guard
from app.modules.company.model import Company
from app.modules.company.merge_service import merge_companies
from app.modules.import_tool.product_import_hooks import reference_revert_blockers, supplier_revert_blockers
from app.modules.legal_name.model import LegalDocument, LegalName, LegalRecord, LegalRecordParty, LegalRecordScope
from app.modules.product import service as product_service
from app.modules.product.model import Product, ProductBrand
from san_pham_p3_factory_cr812 import add_brand, add_doc, add_name, add_product, add_record, add_supplier, client_as, fk_db  # noqa: F401


def _ok(res, code=200):
    assert res.status_code == code, res.text
    return res.json()["data"]


def _err(res, code=400):
    assert res.status_code == code, res.text
    return res.json()["error"]["message"]


@pytest.fixture
def full(world, client_as):  # noqa: F811
    for entity in ("product", "supplier", "company", "legal_name"):
        grant_with_tabs(world, "a1", **{entity: ("read", "create", "write", "delete")})
    return client_as(world.actor("a1"))


def _scope(db, record_id, **kw):
    row = LegalRecordScope(legal_record_id=record_id, **kw)
    db.add(row)
    db.commit()
    return row


# ── Mã sản phẩm ─────────────────────────────────────────────────────────────────
def test_product_in_scope_cannot_be_deleted_by_button_or_bulk(fk_db, full):  # noqa: F811
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    p = add_product(fk_db, "P1")
    _scope(fk_db, r.id, product_id=p.id)
    msg = _err(full.delete(f"/api/products/{p.id}"))
    assert "phạm vi hồ sơ pháp lý" in msg
    assert "phạm vi hồ sơ pháp lý" in _err(full.delete("/api/products", params={"ids": str(p.id)}))
    assert fk_db.get(Product, p.id) is not None
    assert [label for label, _ in product_service.count_references(fk_db, "P1")] == ["phạm vi hồ sơ pháp lý"]


def test_product_with_legal_name_but_no_scope_is_deletable_and_name_survives(fk_db, full):  # noqa: F811
    n = add_name(fk_db)
    p = add_product(fk_db, "P1", legal_name_id=n.id)
    _ok(full.delete(f"/api/products/{p.id}"))
    assert fk_db.query(Product).count() == 0 and fk_db.get(LegalName, n.id) is not None


def test_foreign_key_slipping_past_counter_is_400_not_500(fk_db, full, monkeypatch):  # noqa: F811
    """Chạy đua: bộ đếm không thấy dòng phạm vi vừa thêm; khóa ngoài của DB là chốt cuối và phải ra 400."""
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    p = add_product(fk_db, "P1")
    _scope(fk_db, r.id, product_id=p.id)
    monkeypatch.setattr(product_service, "count_references", lambda db, code: [])
    assert "hồ sơ pháp lý" in _err(full.delete(f"/api/products/{p.id}"))
    fk_db.rollback()
    assert "hồ sơ pháp lý" in _err(full.delete("/api/products", params={"ids": str(p.id)}))


# ── Nhà cung cấp ────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("where", ["party", "document", "scope"])
def test_supplier_used_in_legal_record_cannot_be_deleted(fk_db, full, where):  # noqa: F811
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    s = add_supplier(fk_db, "S1", is_processor=True)
    if where == "party":
        fk_db.add(LegalRecordParty(legal_record_id=r.id, party_name="Bên nhận A (giả)", supplier_id=s.id))
        fk_db.commit()
    elif where == "document":
        add_doc(fk_db, r.id, supplier_id=s.id)
    else:
        _scope(fk_db, r.id, supplier_id=s.id)
    expected = {"party": "bên của hồ sơ pháp lý", "document": "giấy tờ pháp lý", "scope": "phạm vi hồ sơ pháp lý"}[where]
    assert expected in _err(full.delete(f"/api/suppliers/{s.id}"))
    assert expected in _err(full.delete("/api/suppliers", params={"ids": str(s.id)}))
    assert fk_db.query(type(s)).filter_by(id=s.id).count() == 1


def test_supplier_revert_blocker_rejects_batch_created_supplier_in_use(fk_db):  # noqa: F811
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    s = add_supplier(fk_db, "S1", is_processor=True)
    free = add_supplier(fk_db, "S2")
    _scope(fk_db, r.id, supplier_id=s.id)
    changes = [SimpleNamespace(was_new=1, survey_id=s.id), SimpleNamespace(was_new=1, survey_id=free.id),
               SimpleNamespace(was_new=0, survey_id=s.id)]
    problems = supplier_revert_blockers(fk_db, changes, 1, None)
    assert len(problems) == 1 and problems[0].startswith("S1:") and "phạm vi hồ sơ pháp lý" in problems[0]


# ── Công ty, thương hiệu hàng hóa, tên pháp lý ──────────────────────────────────
def test_company_in_party_scope_or_invoice_is_guarded(fk_db, world):  # noqa: F811
    n = add_name(fk_db)
    comp_ids = {k: world.co[k] for k in ("A", "B")}
    r = add_record(fk_db, n.id, invoice_in_company_id=comp_ids["A"])
    fk_db.add(LegalRecordParty(legal_record_id=r.id, party_name="Bên (giả)", company_id=comp_ids["B"]))
    fk_db.commit()
    _scope(fk_db, r.id, company_id=comp_ids["B"])
    import app.modules.legal_name.references  # noqa: F401
    labels_a = [label for label, _ in reference_guard.count_references(fk_db, "company", fk_db.get(Company, comp_ids["A"]))]
    labels_b = [label for label, _ in reference_guard.count_references(fk_db, "company", fk_db.get(Company, comp_ids["B"]))]
    assert "hồ sơ pháp lý (công ty nhận hóa đơn)" in labels_a
    assert {"bên của hồ sơ pháp lý", "phạm vi hồ sơ pháp lý"} <= set(labels_b)
    with pytest.raises(Exception):
        reference_guard.ensure_deletable(fk_db, "company", fk_db.get(Company, comp_ids["A"]))
    # hoàn tác lô Công ty đi qua cùng sổ
    problems = reference_revert_blockers("company", Company)(
        fk_db, [SimpleNamespace(was_new=1, survey_id=comp_ids["B"])], 1, None)
    assert len(problems) == 1


def test_brand_in_scope_cannot_be_deleted(fk_db, full):  # noqa: F811
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    b = add_brand(fk_db, "B1", "Hiệu thử")
    _scope(fk_db, r.id, brand_id=b.id)
    assert "phạm vi hồ sơ pháp lý" in _err(full.delete(f"/api/product-brands/{b.id}"))
    assert fk_db.get(ProductBrand, b.id) is not None


def test_scope_row_pointing_at_deleted_parent_is_rejected_by_database(fk_db):  # noqa: F811
    from sqlalchemy.exc import IntegrityError
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    p = add_product(fk_db, "P1")
    _scope(fk_db, r.id, product_id=p.id)
    fk_db.delete(p)
    with pytest.raises(IntegrityError):
        fk_db.commit()
    fk_db.rollback()


# ── Gộp công ty (G7) ────────────────────────────────────────────────────────────
def test_merge_companies_drops_duplicate_party_and_scope_rows(fk_db):  # noqa: F811
    keep = Company(code="CT-A", name="Công ty thử A", tax_code="9999000001", is_active=True)
    dup = Company(code="CT-A2", name="Công ty thử A (trùng)", tax_code="9999000001", is_active=True)
    fk_db.add_all([keep, dup])
    fk_db.commit()
    n = add_name(fk_db)
    both, only_dup = add_record(fk_db, n.id, 1, invoice_in_company_id=dup.id), add_record(fk_db, n.id, 2)
    for company in (keep, dup):
        fk_db.add(LegalRecordParty(legal_record_id=both.id, party_role=2, party_name="Bên (giả)", company_id=company.id))
        _scope(fk_db, both.id, company_id=company.id)
    fk_db.add(LegalRecordParty(legal_record_id=only_dup.id, party_role=2, party_name="Bên (giả)", company_id=dup.id))
    fk_db.add(LegalRecordParty(legal_record_id=both.id, party_role=1, party_name="Bên khác vai (giả)", company_id=dup.id))
    fk_db.commit()
    _scope(fk_db, only_dup.id, company_id=dup.id)
    keep_id, dup_id, both_id, only_id = keep.id, dup.id, both.id, only_dup.id

    report = merge_companies(fk_db, keep_id, dup_id)
    fk_db.commit()

    assert fk_db.get(Company, dup_id) is None
    scopes = fk_db.query(LegalRecordScope).order_by(LegalRecordScope.id).all()
    assert sorted((s.legal_record_id, s.company_id) for s in scopes) == [(both_id, keep_id), (only_id, keep_id)]
    parties = sorted((p.legal_record_id, p.party_role, p.company_id) for p in fk_db.query(LegalRecordParty).all())
    assert parties == [(both_id, 1, keep_id), (both_id, 2, keep_id), (only_id, 2, keep_id)]   # khác vai thì giữ
    assert fk_db.get(LegalRecord, both_id).invoice_in_company_id == keep_id
    assert any("bỏ" in key for key in report)


# ── Xóa đi theo (ORM, không query.delete) ───────────────────────────────────────
def test_deleting_name_removes_every_child_row(fk_db, full):  # noqa: F811
    n = add_name(fk_db)
    r = add_record(fk_db, n.id)
    add_doc(fk_db, r.id)
    s = add_supplier(fk_db, "S1", is_processor=True)
    fk_db.add(LegalRecordParty(legal_record_id=r.id, party_name="Bên (giả)", supplier_id=s.id))
    fk_db.commit()
    _scope(fk_db, r.id, supplier_id=s.id)
    _ok(full.delete(f"/api/legal-names/{n.id}"))
    assert [fk_db.query(m).count() for m in (LegalName, LegalRecord, LegalDocument, LegalRecordParty, LegalRecordScope)] == [0] * 5


# ══ Đợt B: năm đường xóa mã chặn khi mã nằm trong phạm vi hồ sơ pháp lý + dây tệp ba loại đi theo mã ═════════
from app.core import file_registry as fr  # noqa: E402
from app.core.attachment_scope import ensure_in_scope, parent_records  # noqa: E402
from app.modules.attachment.model import FileLink  # noqa: E402
from app.modules.import_tool import service as import_service  # noqa: E402
from app.modules.import_tool.model import ImportStatus  # noqa: E402
from test_san_pham_p1_xoa_va_trang_thai_cr809 import _csv, _run, _wb  # noqa: E402

PRODUCT_LINKS = ("product", "product_artwork", "product_certificate")


def _link(db, entity, entity_id, n=1):
    for i in range(n):
        db.add(FileLink(file_id=1000 + i, entity=entity, entity_id=entity_id, created_by=0, updated_by=0))
    db.commit()


def _links(db, entity, entity_id):
    return db.query(FileLink).filter_by(entity=entity, entity_id=entity_id).count()


def _scoped_product(db, code):
    n = add_name(db, f"Tên thử {code}")
    r = add_record(db, n.id)
    p = add_product(db, code)
    _scope(db, r.id, product_id=p.id)
    return p


def test_excel_delete_row_blocked_by_legal_scope_keeps_all_links(fk_db):  # noqa: F811
    p = _scoped_product(fk_db, "XSCOPE")
    for entity in PRODUCT_LINKS:
        _link(fk_db, entity, p.id)
    b, logs = _run(fk_db, _wb([{"code": "XSCOPE"}], delete=True))
    blocked = [lg for lg in logs if lg.category == "delete_blocked"]
    assert len(blocked) == 1 and "phạm vi hồ sơ pháp lý" in blocked[0].message
    assert fk_db.query(Product).filter_by(code="XSCOPE").count() == 1
    assert [_links(fk_db, e, p.id) for e in PRODUCT_LINKS] == [1, 1, 1]


def test_csv_delete_row_with_legal_scope_demotes_instead_of_deleting(fk_db, world, client_as):  # noqa: F811
    grant_with_tabs(world, "a1", product=("read", "create", "write", "delete", "import"))
    c = client_as(world.actor("a1"))
    p = _scoped_product(fk_db, "CSCOPE")
    pid = p.id
    _link(fk_db, "product_artwork", pid)
    assert _csv(c, "Mã VTBB/NL,Tên VTBB/NL,Hành động\nCSCOPE,Có phạm vi,xóa\n").status_code == 200
    kept = fk_db.query(Product).filter_by(code="CSCOPE").one()
    assert kept.is_active is False and kept.biz_status == 3 and _links(fk_db, "product_artwork", pid) == 1


def test_revert_batch_refused_when_created_code_is_in_legal_scope(fk_db):  # noqa: F811
    b, _ = _run(fk_db, _wb([{"code": "RSCOPE", "name": "Mã do lô"}, {"code": "RFREE", "name": "Mã tự do"}]))
    created = fk_db.query(Product).filter_by(code="RSCOPE").one()
    r = add_record(fk_db, add_name(fk_db, "Tên thử R").id)
    _scope(fk_db, r.id, product_id=created.id)
    res = import_service.revert_batch(fk_db, b, 1)
    assert res["ok"] is False and any(p.startswith("RSCOPE:") and "phạm vi hồ sơ pháp lý" in p for p in res["problems"])
    assert fk_db.query(Product).filter(Product.code.in_(["RSCOPE", "RFREE"])).count() == 2      # từ chối CẢ LƯỢT


def test_revert_batch_removes_three_kinds_of_links(fk_db):  # noqa: F811
    b, _ = _run(fk_db, _wb([{"code": "RLINK", "name": "Mã do lô"}]))
    created = fk_db.query(Product).filter_by(code="RLINK").one()
    for entity in PRODUCT_LINKS:
        _link(fk_db, entity, created.id)
    res = import_service.revert_batch(fk_db, b, 1)
    assert res["ok"] is True, res
    assert [_links(fk_db, e, created.id) for e in PRODUCT_LINKS] == [0, 0, 0]
    assert fk_db.get(type(b), b.id).status != ImportStatus.QUEUED


def test_button_and_bulk_delete_remove_all_three_link_kinds_but_not_other_products(fk_db, full):  # noqa: F811
    a, b, other = add_product(fk_db, "LA"), add_product(fk_db, "LB"), add_product(fk_db, "LOTHER")
    for p in (a, b, other):
        for entity in PRODUCT_LINKS:
            _link(fk_db, entity, p.id)
    a_id, b_id, other_id = a.id, b.id, other.id
    _ok(full.delete(f"/api/products/{a_id}"))
    assert [_links(fk_db, e, a_id) for e in PRODUCT_LINKS] == [0, 0, 0]
    _ok(full.delete("/api/products", params={"ids": str(b_id)}))
    assert [_links(fk_db, e, b_id) for e in PRODUCT_LINKS] == [0, 0, 0]
    assert [_links(fk_db, e, other_id) for e in PRODUCT_LINKS] == [1, 1, 1]


def test_product_thumbnail_reads_only_the_image_kind(fk_db, full):  # noqa: F811
    from app.modules.attachment.model import StoredFile
    p = add_product(fk_db, "THUMB")
    pdf = StoredFile(filename="thiet-ke.pdf", file_key="k1", url="https://x/design.pdf", created_by=0, updated_by=0)
    img = StoredFile(filename="anh.png", file_key="k2", url="https://x/photo.png", created_by=0, updated_by=0)
    fk_db.add_all([pdf, img])
    fk_db.commit()
    fk_db.add_all([FileLink(file_id=pdf.id, entity="product_artwork", entity_id=p.id, created_by=0, updated_by=0),
                   FileLink(file_id=img.id, entity="product", entity_id=p.id, created_by=0, updated_by=0)])
    fk_db.commit()
    item = next(i for i in _ok(full.get("/api/products", params={"search": "THUMB"}))["items"] if i["code"] == "THUMB")
    assert item["thumbnail_url"] == "https://x/photo.png"
    assert fk_db.get(FileLink, item["thumbnail_link_id"]).file_id == img.id


# ── Dây tệp bản quét giấy pháp lý đi theo giấy / hồ sơ / tên ─────────────────────
def _doc_with_links(db, n=2):
    rec = add_record(db, add_name(db, f"Tên thử D{db.query(LegalName).count()}").id)
    d = add_doc(db, rec.id)
    _link(db, "legal_document", d.id, n)
    return rec, d


def test_deleting_document_record_or_name_removes_scan_links(fk_db, full):  # noqa: F811
    rec1, d1 = _doc_with_links(fk_db)
    rec2, d2 = _doc_with_links(fk_db)
    rec3, d3 = _doc_with_links(fk_db)
    survivor = add_doc(fk_db, rec1.id)
    _link(fk_db, "legal_document", survivor.id)
    ids = (d1.id, d2.id, d3.id, survivor.id)
    name3 = rec3.legal_name_id
    d1_id, rec2_id = d1.id, rec2.id
    _ok(full.delete(f"/api/legal-documents/{d1_id}"))
    assert _links(fk_db, "legal_document", ids[0]) == 0 and _links(fk_db, "legal_document", ids[3]) == 1   # chỉ giấy bị xóa
    _ok(full.delete(f"/api/legal-records/{rec2_id}"))
    assert _links(fk_db, "legal_document", ids[1]) == 0 and _links(fk_db, "legal_document", ids[2]) == 2
    _ok(full.delete(f"/api/legal-names/{name3}"))
    assert _links(fk_db, "legal_document", ids[2]) == 0 and _links(fk_db, "legal_document", ids[3]) == 1
    orphans = [lk for lk in fk_db.query(FileLink).filter_by(entity="legal_document").all()
               if fk_db.get(LegalDocument, lk.entity_id) is None]
    assert orphans == []                                                    # bài canh: không còn dây mồ côi


# ── F11: loại tệp, tìm chứng từ cha, đối tượng riêng tư ─────────────────────────
def test_file_policy_for_the_three_new_kinds():
    for entity, parent in (("product_artwork", "product_file"), ("product_certificate", "product_file"), ("legal_document", "legal_name")):
        got_parent, exts, max_mb = fr.policy(entity)
        assert (got_parent, max_mb) == (parent, 50)
        assert {"pdf", "png", "jpg", "docx"} <= exts, entity
    assert fr.policy("product") == ("product", fr._IMG, 5)                    # ảnh đại diện giữ nguyên: chỉ ảnh, 5MB
    assert fr.read_parent("legal_document") == "legal_name"


def test_only_legal_document_is_private():
    assert fr.is_private("legal_document") is True
    assert fr.is_private("product_artwork") is False and fr.is_private("product_certificate") is False
    assert fr.is_private("product") is False


def test_parent_records_for_new_kinds(fk_db):  # noqa: F811
    p = add_product(fk_db, "PARENT")
    for entity in ("product_artwork", "product_certificate"):
        model, ids = parent_records(fk_db, entity, p.id)
        assert model is Product and ids == [p.id]
    rec, d = _doc_with_links(fk_db)
    model, ids = parent_records(fk_db, "legal_document", d.id)
    assert model is LegalDocument and ids == [d.id]
    assert parent_records(fk_db, "legal_document", 987654) == (LegalDocument, [])          # giấy không tồn tại: rỗng


def test_scope_check_returns_404_for_deleted_document_and_passes_for_live_one(fk_db, world):  # noqa: F811
    from fastapi import HTTPException
    world.grant("a1", "legal_name", "all", actions=("read", "write", "create"))
    user = world.actor("a1").user
    rec, d = _doc_with_links(fk_db)
    ensure_in_scope(fk_db, user, "legal_document", d.id, "read")
    ensure_in_scope(fk_db, user, "legal_document", d.id, "manage")
    with pytest.raises(HTTPException) as exc:
        ensure_in_scope(fk_db, user, "legal_document", 987654, "read")
    assert exc.value.status_code == 404


def test_attachment_permissions_follow_legal_name_and_product_keys(fk_db, world):  # noqa: F811
    from fastapi import HTTPException

    from app.modules.attachment import controller as ac
    rec, d = _doc_with_links(fk_db)
    p = add_product(fk_db, "ATT")
    world.grant("a1", "legal_name", "all", actions=("read",))
    world.grant("a2", "legal_name", "all", actions=("read", "write"))
    grant_with_tabs(world, "a3", product=("read",))
    ac._check(fk_db, world.actor("a1").user, "legal_document", "read", d.id)
    with pytest.raises(HTTPException) as exc:                                               # chỉ đọc: không gắn / gỡ tệp
        ac._check(fk_db, world.actor("a1").user, "legal_document", "manage", d.id)
    assert exc.value.status_code == 403
    assert ac._check(fk_db, world.actor("a2").user, "legal_document", "manage", d.id)[1] == 50
    with pytest.raises(HTTPException):                                                      # chỉ có product.read: không đọc bản quét giấy
        ac._check(fk_db, world.actor("a3").user, "legal_document", "read", d.id)
    for entity in ("product_artwork", "product_certificate"):
        assert ac._check(fk_db, world.actor("a3").user, entity, "read", p.id)[1] == 50
        with pytest.raises(HTTPException):
            ac._check(fk_db, world.actor("a3").user, entity, "manage", p.id)
