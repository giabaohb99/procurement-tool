"""duoc-CR-919: mỗi pháp lý đúng một hồ sơ; một mã gắn được nhiều pháp lý; hai pháp lý được trùng tên."""
import pytest
from sqlalchemy.exc import IntegrityError

from app.modules.allowed_processor.service import list_allowed_processors
from app.modules.assistant.tools.legal_name_draft import find_active_legal_name
from app.modules.assistant.tools.product_draft_input import DraftProblem
from app.modules.legal_name.legal_check import check_product_legal
from app.modules.legal_name.model import LegalNameProduct, LegalRecord, LegalRecordParty, LegalRecordScope
from app.modules.product.model import Product
from app.modules.product.service import delete_product
from san_pham_p3_factory_cr812 import (TODAY, add_doc, add_name, add_product, add_record, add_supplier, client_as,  # noqa: F401
                                       fk_db, legal_client)

URL = "/api/products/legal-name"


def _put(c, status=200, **body):
    out = c.put(URL, json=body)
    assert out.status_code == status, out.text
    return out.json()["data"] if status == 200 else out.json()["error"]["message"]


def _links(db, pid):
    db.expire_all()
    return [i for (i,) in db.query(LegalNameProduct.legal_name_id).filter_by(product_id=pid).order_by(LegalNameProduct.id)]


def test_product_keeps_every_attached_name(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    a, b, p = add_name(fk_db, "Tên A"), add_name(fk_db, "Tên B"), add_product(fk_db, "P1")
    assert _put(c, product_ids=[p.id], legal_name_id=a.id)["changed"] == 1
    assert _put(c, product_ids=[p.id], legal_name_id=b.id)["changed"] == 1
    assert _put(c, product_ids=[p.id], legal_name_id=b.id) == {"changed": 0, "unchanged": 1, "warning": ""}
    assert _links(fk_db, p.id) == [a.id, b.id]
    row = fk_db.get(Product, p.id)
    assert (row.legal_name_id, row.legal_name) == (a.id, "Tên A")            # gắn trước nhất là chính, chữ Thu mua không đổi
    names = c.get(f"/api/products/{p.id}/legal-names").json()["data"]
    assert [n["id"] for n in names] == [a.id, b.id] and names[0]["product_count"] == 1


def test_removing_primary_promotes_next_and_clear_keeps_text(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    a, b, p = add_name(fk_db, "Tên A"), add_name(fk_db, "Tên B"), add_product(fk_db, "P1")
    for n in (a, b):
        _put(c, product_ids=[p.id], legal_name_id=n.id)
    _put(c, product_ids=[p.id], legal_name_id=a.id, remove=True)
    assert _links(fk_db, p.id) == [b.id] and fk_db.get(Product, p.id).legal_name == "Tên B"
    assert _put(c, product_ids=[p.id], legal_name_id=a.id, remove=True)["changed"] == 0
    _put(c, product_ids=[p.id], legal_name_id=None)
    row = fk_db.get(Product, p.id)
    assert _links(fk_db, p.id) == [] and row.legal_name_id is None and row.legal_name == "Tên B"


def test_direct_write_of_primary_creates_link_and_delete_product_clears_it(fk_db, world, client_as):  # noqa: F811
    a = add_name(fk_db, "Tên A")
    p = add_product(fk_db, "P1", legal_name_id=a.id)
    assert _links(fk_db, p.id) == [a.id]
    c = legal_client(world, client_as)
    assert c.delete(f"/api/legal-names/{a.id}").status_code == 400            # còn mã gắn
    delete_product(fk_db, p.id, 1)
    assert fk_db.query(LegalNameProduct).count() == 0
    assert c.delete(f"/api/legal-names/{a.id}").status_code == 200


def test_link_requires_write_and_reading_other_product_is_404(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as, actions=("read",))
    p = add_product(fk_db, "P1")
    assert c.put(URL, json={"product_ids": [p.id], "legal_name_id": None}).status_code == 403
    assert c.get("/api/products/99999/legal-names").status_code == 404
    world.grant("a2", "product", "all", actions=("read",))
    assert client_as(world.actor("a2")).get(f"/api/products/{p.id}/legal-names").status_code == 403


def test_second_record_is_refused_by_api_and_database(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    first = c.post(f"/api/legal-names/{n.id}/records", json={}).json()["data"]
    again = c.post(f"/api/legal-names/{n.id}/records", json={})
    assert again.status_code == 400 and "chỉ một hồ sơ" in again.json()["error"]["message"]
    fk_db.add(LegalRecord(legal_name_id=n.id))
    with pytest.raises(IntegrityError):
        fk_db.commit()
    fk_db.rollback()
    assert c.delete(f"/api/legal-records/{first['id']}").status_code == 200
    assert c.post(f"/api/legal-names/{n.id}/records", json={}).status_code == 201      # xóa rồi thì thêm lại được


def test_same_name_allowed_once_existing_one_has_record(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db, "Tên A", code="TEN-A")
    assert c.post("/api/legal-names", json={"name": "ten a"}).status_code == 400
    rec = add_record(fk_db, n.id)
    fk_db.add(LegalRecordParty(legal_record_id=rec.id, party_role=2, party_name="Bên thuê (giả)"))
    fk_db.commit()
    twin = c.post("/api/legal-names", json={"name": "Tên A"})
    assert twin.status_code == 201 and twin.json()["data"]["code"] == "TEN-A-2"
    rows = {r["code"]: r["lessee_names"] for r in c.get("/api/legal-names?q=ten").json()["data"]["items"]}
    assert rows == {"TEN-A": "Bên thuê (giả)", "TEN-A-2": ""}
    with pytest.raises(DraftProblem, match="Bên thuê .giả., mã TEN-A.*mã TEN-A-2"):     # Trợ lý hỏi lại, nói rõ từng pháp lý
        find_active_legal_name(fk_db, "Tên A")


def test_best_document_across_names_and_allowed_processors(fk_db):  # noqa: F811
    a, b, p = add_name(fk_db, "Tên A"), add_name(fk_db, "Tên B"), add_product(fk_db, "P1")
    ra, rb = add_record(fk_db, a.id), add_record(fk_db, b.id)
    s1, s2 = add_supplier(fk_db, "S1"), add_supplier(fk_db, "S2")
    fk_db.add_all([LegalNameProduct(product_id=p.id, legal_name_id=n.id) for n in (a, b)]
                  + [LegalRecordScope(legal_record_id=r.id, supplier_id=s.id) for r, s in ((ra, s1), (rb, s2))])
    add_doc(fk_db, ra.id, valid_to=TODAY.replace(year=2025))
    add_doc(fk_db, rb.id, valid_to=TODAY.replace(year=2030))
    chk = check_product_legal(fk_db, [p.id], today=TODAY, detail=True)[p.id]
    assert chk.display == 3 and chk.decided_record_id == rb.id                 # một pháp lý còn hạn là đủ
    assert [r["legal_name"] for r in chk.records] == ["Tên A", "Tên B"]
    assert {x["supplier_id"] for x in list_allowed_processors(fk_db, [p.id])[p.id].processors} == {s1.id, s2.id}


def test_product_list_filter_matches_secondary_name(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    a, b = add_name(fk_db, "Tên A"), add_name(fk_db, "Tên B")
    p = add_product(fk_db, "P1", legal_name_id=a.id)
    add_product(fk_db, "P2")
    _put(c, product_ids=[p.id], legal_name_id=b.id)
    codes = lambda v: [i["code"] for i in c.get(f"/api/products?legal_name_id={v}").json()["data"]["items"]]  # noqa: E731
    assert codes(b.id) == ["P1"] and codes(f"{a.id},{b.id}") == ["P1"] and codes(-1) == ["P2"]
