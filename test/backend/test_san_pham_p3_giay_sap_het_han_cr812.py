"""duoc-CR-812 P3 đợt B: T7 danh sách giấy pháp lý sắp hết hạn (D8) và `state` của giấy trong chi tiết tên — (S) SQLite bật khóa ngoài.

Đo thời gian trên dữ liệu tổng hợp đúng quy mô và ca MySQL nằm ở `scripts/kiem_san_pham_p3_mysql.py`. Ca HTTP dùng ngày thật
(`date.today()`) và khoảng cách lớn (-30, +10, +100 ngày) nên không lệch vì múi giờ.
"""
from datetime import date, timedelta

import pytest
from sqlalchemy import event

from app.modules.legal_name.legal_check import check_product_legal
from app.modules.legal_name.model import LegalDocument, LegalNameProduct, LegalRecord, LegalRecordScope
from app.modules.product.model import Product
from san_pham_p3_factory_cr812 import (add_brand, add_doc, add_name, add_product, add_record, client_as, fk_db, legal_client)  # noqa: F401

REAL = date.today()


def doc(db, rec, days, doc_type=2, **kw):
    return add_doc(db, rec.id, doc_type, valid_to=None if days is None else REAL + timedelta(days=days), **kw)


def get(c, **params):
    res = c.get("/api/legal-documents/expiring", params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def test_default_listing_states_and_exclusions(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    live, stopped, off = add_record(fk_db, n.id, 1), add_record(fk_db, n.id, 2, biz_status=3), add_record(fk_db, n.id, 3, is_active=False)
    soon = doc(fk_db, live, 10, doc_no="SOON")
    expired = doc(fk_db, live, -30, doc_no="EXP")
    renewing = doc(fk_db, live, -5, doc_no="REN", is_renewing=True)
    doc(fk_db, live, 400, doc_no="VALID")
    doc(fk_db, live, None, is_perpetual=True, doc_no="PERP")
    doc(fk_db, live, -9, is_active=False, doc_no="OFF")
    doc(fk_db, live, None, doc_no="NODATE")
    doc(fk_db, stopped, -30, doc_no="STOPPED")
    doc(fk_db, off, -30, doc_no="DEADREC")
    data = get(c)
    assert [i["doc_no"] for i in data["items"]] == ["EXP", "REN", "SOON"]           # valid_to tăng dần
    assert data["total"] == 3 and {i["state"] for i in data["items"]} == {2, 4, 5}
    assert all(i["legal_name"] == n.name and i["record_no"] == 1 for i in data["items"])
    assert soon.id and expired.id and renewing.id
    everything = {i["doc_no"] for i in get(c, only_in_business="false")["items"]}
    assert "STOPPED" in everything                                                  # bỏ lọc thì hồ sơ ngưng kinh doanh hiện
    assert "DEADREC" not in everything                                              # hồ sơ ngưng dùng luôn bị loại


def test_filters_and_threshold(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    rec = add_record(fk_db, add_name(fk_db).id)
    doc(fk_db, rec, 100, doc_no="D100")
    doc(fk_db, rec, -30, doc_no="EXP", doc_type=5)
    doc(fk_db, rec, None, doc_no="NODATE")
    assert {i["doc_no"] for i in get(c, within_days=180)["items"]} == {"D100", "EXP"}
    assert {i["doc_no"] for i in get(c, within_days=90)["items"]} == {"EXP"}           # còn 100 ngày so với ngưỡng 90: còn hạn
    assert [i["doc_no"] for i in get(c, state="missing_date")["items"]] == ["NODATE"]
    assert [i["doc_no"] for i in get(c, state="expired")["items"]] == ["EXP"]
    assert {i["doc_no"] for i in get(c, state=["soon", "expired"])["items"]} == {"D100", "EXP"}
    assert [i["doc_no"] for i in get(c, doc_type=5)["items"]] == ["EXP"]
    mixed = [i["doc_no"] for i in get(c, state=["expired", "missing_date", "soon"])["items"]]
    assert mixed == ["EXP", "D100", "NODATE"]                                          # ô trống (không ngày) xuống cuối
    page = get(c, page=2, size=1)
    assert page["total"] == 2 and len(page["items"]) == 1 and page["page"] == 2


@pytest.mark.parametrize("params", [{"within_days": 0}, {"within_days": 3651}, {"size": 201}, {"size": 0}, {"page": 0},
                                    {"state": "bogus"}])
def test_bad_parameters_are_422(fk_db, world, client_as, params):  # noqa: F811
    c = legal_client(world, client_as)
    assert c.get("/api/legal-documents/expiring", params=params).status_code == 422


def test_requires_legal_name_read(fk_db, world, client_as):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read",))
    assert client_as(world.actor("a1")).get("/api/legal-documents/expiring").status_code == 403


def test_affected_products_skip_products_with_another_valid_record(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    only = add_name(fk_db, "Tên thử L9001")
    rec_only = add_record(fk_db, only.id, 1)
    doc(fk_db, rec_only, -30, doc_no="ONLY")
    [add_product(fk_db, f"A{i}", legal_name_id=only.id) for i in range(3)]
    covered = add_name(fk_db, "Tên thử L9002")
    r1, r2 = add_record(fk_db, covered.id, 1), add_record(fk_db, covered.id, 2)
    doc(fk_db, r1, -30, doc_no="COVERED")
    doc(fk_db, r2, 400)
    fk_db.add_all([LegalNameProduct(product_id=add_product(fk_db, f"B{i}", legal_name_id=covered.id).id, legal_name_id=r2.legal_name_id) for i in range(2)])
    fk_db.commit()
    brand_a, brand_b = add_brand(fk_db, "A", "Hiệu A"), add_brand(fk_db, "B", "Hiệu B")
    scoped = add_name(fk_db, "Tên thử L9003")
    rs = add_record(fk_db, scoped.id, 1)
    doc(fk_db, rs, -30, doc_no="SCOPED")
    fk_db.add(LegalRecordScope(legal_record_id=rs.id, brand_id=brand_a.id))
    fk_db.commit()
    add_product(fk_db, "C1", legal_name_id=scoped.id, brand_id=brand_a.id)
    add_product(fk_db, "C2", legal_name_id=scoped.id, brand_id=brand_b.id)       # hồ sơ không áp cho thương hiệu B
    add_product(fk_db, "C3", legal_name_id=scoped.id)                            # chưa có thương hiệu: không loại
    got = {i["doc_no"]: i["affected_products"] for i in get(c)["items"]}
    assert got == {"ONLY": 3, "COVERED": 0, "SCOPED": 2}
    # đối chiếu với `check_product_legal`: mã bị ảnh hưởng = mã có nhãn xấu hơn còn hạn mà hồ sơ này áp cho
    ids = [p.id for p in fk_db.query(Product).all()]
    bad = {pid for pid, chk in check_product_legal(fk_db, ids, warn_days=180).items() if 4 <= chk.display <= 7}
    assert len(bad) == sum(got.values())


def test_query_count_is_fixed_regardless_of_documents(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    first = add_record(fk_db, n.id, 1)
    for i in range(2):
        doc(fk_db, first, -10 - i)
    get(c)                                                                         # làm nóng bộ nhớ đệm quyền
    counts = []
    for extra in (0, 20):
        rec = add_record(fk_db, n.id, 10 + extra)
        for i in range(extra):
            doc(fk_db, rec, -20 - i)
        seen = []
        engine = fk_db.get_bind()

        def watch(conn, cursor, statement, *a):
            seen.append(statement)

        event.listen(engine, "before_cursor_execute", watch)
        try:
            get(c, size=200)
        finally:
            event.remove(engine, "before_cursor_execute", watch)
        counts.append(sum(1 for s in seen if "tab_legal" in s))
    assert counts[0] == counts[1] == 6, counts                                      # trang, tổng số, bốn truy vấn mã bị ảnh hưởng


def test_detail_returns_state_for_every_document(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    rec = add_record(fk_db, n.id)
    doc(fk_db, rec, 400, doc_no="V")
    doc(fk_db, rec, -30, doc_no="E")
    doc(fk_db, rec, -9, doc_no="OFF", is_active=False)
    data = c.get(f"/api/legal-names/{n.id}").json()["data"]
    record = data["records"][0]
    states = {d["doc_no"]: d["state"] for d in record["documents"]}
    assert states == {"V": 1, "E": 5, "OFF": 5}                                     # giấy ngưng vẫn có state, nhưng hồ sơ chỉ tính giấy đang dùng
    assert record["state"] == 5 and record["documents"][0]["state_label"] == "Còn hạn"
    empty = add_record(fk_db, n.id, 2)
    assert next(r for r in c.get(f"/api/legal-names/{empty.legal_name_id}").json()["data"]["records"] if r["id"] == empty.id)["state"] == 0


def test_documents_and_records_models_unaffected_by_listing(fk_db):  # noqa: F811
    assert fk_db.query(LegalDocument).count() == 0 and fk_db.query(LegalRecord).count() == 0
