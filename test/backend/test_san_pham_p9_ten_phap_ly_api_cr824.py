"""duoc-CR-824 đợt 1a, BE-9: API pháp lý trả thêm tên thương hiệu, công ty, nơi gia công, mã; số truy vấn cố định; khóa cũ còn đủ."""
import pytest
from sqlalchemy import event

from san_pham_p1_factory_cr809 import add_brand, add_product
from san_pham_p3_factory_cr812 import (add_doc, add_name, add_record, add_supplier, client_as, fk_db, legal_client)  # noqa: F401

OLD_SCOPE = {"id", "brand_id", "company_id", "supplier_id", "product_id", "relation_type", "relation_type_label", "note"}
OLD_PARTY = {"id", "party_role", "party_role_label", "party_name", "company_id", "supplier_id", "note"}
OLD_DOC = {"id", "legal_record_id", "doc_type", "doc_type_label", "doc_no", "issued_date", "valid_from", "valid_to", "is_perpetual",
           "is_renewing", "renewal_note", "supplier_id", "note", "is_active", "state", "state_label"}


def _ok(res, code=200):
    assert res.status_code == code, res.text
    return res.json()["data"]


def _build(db, world, c, n_extra=0):
    n = add_name(db, f"Tên thử L90{n_extra:02d}", code=f"L90{n_extra:02d}")
    r = add_record(db, n.id)
    brand = add_brand(db, f"B{n_extra}", "Hiệu thử")
    prod = add_product(db, f"P{n_extra:02d}", name="Mã thử")
    factory = add_supplier(db, f"S{n_extra}", "Xưởng thử", is_processor=True)
    doc = add_doc(db, r.id, supplier_id=factory.id)
    _ok(c.put(f"/api/legal-records/{r.id}/scopes", json={"items": [
        {"brand_id": brand.id}, {"product_id": prod.id}, {"supplier_id": factory.id, "relation_type": 3}, {"company_id": world.co["A"]}]}))
    _ok(c.put(f"/api/legal-records/{r.id}/parties", json={"items": [
        {"party_role": 1, "supplier_id": factory.id}, {"party_role": 2, "company_id": world.co["A"]}]}))
    return n, r, doc


def test_names_in_record_name_detail_and_document_and_old_keys_remain(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n, r, doc = _build(fk_db, world, c)
    detail = _ok(c.get(f"/api/legal-names/{n.id}"))
    rec = detail["records"][0]
    by = {k: next(s for s in rec["scopes"] if s[k]) for k in ("brand_id", "product_id", "supplier_id", "company_id")}
    assert by["brand_id"]["brand_name"] == "Hiệu thử" and by["product_id"]["product_code"] == "P00"
    assert by["product_id"]["product_name"] == "Mã thử" and by["supplier_id"]["supplier_name"] == "Xưởng thử"
    assert by["company_id"]["company_name"]
    assert by["brand_id"]["supplier_name"] == "" and by["brand_id"]["product_code"] == ""
    assert any(p["supplier_name"] == "Xưởng thử" for p in rec["parties"]) and any(p["company_name"] for p in rec["parties"])
    assert rec["documents"][0]["supplier_name"] == "Xưởng thử"
    assert OLD_SCOPE <= set(rec["scopes"][0]) and OLD_PARTY <= set(rec["parties"][0]) and OLD_DOC <= set(rec["documents"][0])
    saved = _ok(c.put(f"/api/legal-records/{r.id}/scopes", json={"items": rec["scopes"]}))      # gửi lại cả tên: không phải cột lạ
    assert saved["scopes"][0]["id"]
    one = _ok(c.patch(f"/api/legal-documents/{doc.id}", json={"note": "x"}))
    assert one["supplier_name"] == "Xưởng thử" and one["state"] is not None


def test_detail_query_count_fixed_when_scopes_and_documents_grow(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n, r, _ = _build(fk_db, world, c)
    n2, r2, _ = _build(fk_db, world, c, 1)
    for i in range(12):
        sup = add_supplier(fk_db, f"X{i}", f"Xưởng {i}", is_processor=True)
        add_doc(fk_db, r2.id, supplier_id=sup.id)
    items = [{"brand_id": add_brand(fk_db, f"BB{i}", f"Hiệu {i}").id} for i in range(10)]
    items += [{"product_id": add_product(fk_db, f"PP{i}").id} for i in range(10)] + [{"company_id": world.co["A"]}]
    items += [{"supplier_id": add_supplier(fk_db, f"SS{i}", is_processor=True).id, "relation_type": 3} for i in range(10)]
    _ok(c.put(f"/api/legal-records/{r2.id}/scopes", json={"items": items}))

    def selects(name_id):
        seen = []
        eng = fk_db.get_bind()
        fn = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
        event.listen(eng, "before_cursor_execute", fn)
        try:
            c.get(f"/api/legal-names/{name_id}")
        finally:
            event.remove(eng, "before_cursor_execute", fn)
        return len([s for s in seen if s.lstrip().upper().startswith("SELECT")])

    total = lambda nid: min(selects(nid) for _ in range(3))     # noqa: E731
    assert total(n2.id) == total(n.id), (total(n.id), total(n2.id))
