"""duoc-CR-915 (A7): danh sách theo HỒ SƠ `GET /api/legal-records` (B10), đường xuất, và ba bộ lọc mới của giấy sắp hết hạn (B11)."""
from datetime import date, timedelta
from io import BytesIO

import pytest
from openpyxl import load_workbook
from sqlalchemy import event

from app.modules.company.model import Company
from app.modules.export_log.model import ExportLog
from app.modules.legal_name.model import LegalNameProduct, LegalRecord, LegalRecordParty, LegalRecordScope
from san_pham_p3_factory_cr812 import (add_brand, add_doc, add_name, add_product, add_record, add_supplier, client_as,  # noqa: F401
                                       fk_db, legal_client)

REAL = date.today()
URL = "/api/legal-records"
SORT_KEYS = ("legal_name", "category", "biz_status", "state", "nearest_valid_to")


def put(db, *rows):
    db.add_all(rows)
    db.commit()


def doc(db, rec, days, **kw):
    return add_doc(db, rec.id, kw.pop("doc_type", 2), valid_to=None if days is None else REAL + timedelta(days=days), **kw)


def get(c, url=URL, **params):
    res = c.get(url, params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def ids(c, **params):
    return [i["id"] for i in get(c, **params)["items"]]


@pytest.fixture
def data(fk_db, world, client_as):  # noqa: F811
    """Ba hồ sơ: r1 giới hạn thương hiệu / công ty / nơi gia công, hết hạn; r2 không giới hạn, còn hạn; r3 tên khác, không giấy."""
    db = fk_db
    c = legal_client(world, client_as, actions=("read", "export"))
    company = Company(code="CT-THU", name="Công ty thử L1")
    put(db, company)
    brand, other = add_brand(db, "A", "Hiệu A"), add_brand(db, "B", "Hiệu B")
    maker = add_supplier(db, "NGC1", is_processor=True)
    a = add_name(db, "Alpha thử", category=1, active_ingredient="Hoạt chất Mờ")
    b = add_name(db, "Beta thử", category=2)
    r1 = add_record(db, a.id, 1, ownership_type=2, supply_mode=1, invoice_in_company_id=company.id)
    r2 = add_record(db, a.id, 2, biz_status=3)
    r3 = add_record(db, b.id, 1)
    doc(db, r1, -30)
    doc(db, r1, 400)
    doc(db, r1, -900, is_active=False)                 # giấy ngưng: không tính ngày gần nhất
    doc(db, r2, 500)
    doc(db, r2, 5, is_perpetual=True)                  # giấy vô hạn: ngày ghi trên giấy không tính
    put(db, LegalRecordScope(legal_record_id=r1.id, brand_id=brand.id), LegalRecordScope(legal_record_id=r1.id, company_id=company.id),
        LegalRecordScope(legal_record_id=r1.id, supplier_id=maker.id),
        LegalRecordParty(legal_record_id=r1.id, party_role=1, party_name="Bên giả Omega"),
        LegalRecordParty(legal_record_id=r1.id, party_role=2, company_id=company.id),
        LegalRecordParty(legal_record_id=r3.id, party_role=1, supplier_id=maker.id))
    for p in (add_product(db, "P1", legal_name_id=a.id, brand_id=brand.id), add_product(db, "P2", legal_name_id=a.id, brand_id=other.id)):
        put(db, LegalNameProduct(product_id=p.id, legal_name_id=r2.legal_name_id))        # r2 ở pháp lý cùng tên (duoc-CR-919)
    return {"c": c, "db": db, "company": company, "brand": brand, "other": other, "maker": maker, "r1": r1.id, "r2": r2.id, "r3": r3.id}


def test_one_row_per_record_with_derived_columns(data):
    items = get(data["c"])["items"]
    assert [i["id"] for i in items] == [data["r1"], data["r2"], data["r3"]]                # tên rồi id
    r1, r2, r3 = items
    assert (r1["state"], r1["nearest_valid_to"]) == (5, (REAL - timedelta(days=30)).isoformat())
    assert (r2["state"], r2["nearest_valid_to"]) == (1, (REAL + timedelta(days=500)).isoformat())
    assert (r3["state"], r3["state_label"], r3["nearest_valid_to"]) == (0, "Không có giấy tờ", None)
    assert [i["product_count"] for i in items] == [1, 2, 0]                                 # r1 chỉ áp cho mã của Hiệu A
    assert r1["invoice_company_name"] == "Công ty thử L1" and len(r1["parties"]) == 2 and len(r1["scopes"]) == 3
    assert r2["scopes"] == [] and r1["parties"][1]["company_name"] == "Công ty thử L1"


def test_every_filter_narrows_to_the_expected_records(data):
    c, r1, r2, r3 = data["c"], data["r1"], data["r2"], data["r3"]
    cases = [({"category": 2}, [r3]), ({"biz_status": 3}, [r2]), ({"ownership_type": 2}, [r1]), ({"ownership_type": 0}, [r2, r3]),
             ({"supply_mode": 1}, [r1]), ({"brand_id": data["brand"].id}, [r1]), ({"brand_id": data["other"].id}, []),
             ({"company_id": data["company"].id}, [r1]), ({"processor_id": data["maker"].id}, [r1]),
             ({"invoice_company_id": data["company"].id}, [r1]), ({"state": 0}, [r3]), ({"state": 1}, [r2]), ({"state": 5}, [r1]),
             ({"q": "alpha"}, [r1, r2]), ({"q": "hoat chat mo"}, [r1, r2]), ({"q": "Omega"}, [r1]), ({"q": "NGC1"}, [r3]),
             ({"q": "a"}, [r1, r2, r3]), ({"q": "%%"}, []), ({"party": "Omega", "party_role": 1}, [r1]),
             ({"party": "Omega", "party_role": 2}, []),                                     # vai và tên phải trên CÙNG một bên
             ({"party": "thử L1", "party_role": 2}, [r1]), ({"party_role": 1}, [r1, r3]), ({"q": "alpha", "state": 5}, [r1])]
    for params, expected in cases:
        got = get(c, **params)
        assert [i["id"] for i in got["items"]] == expected and got["total"] == len(expected), params


def test_sorting_keeps_blank_dates_last_and_ranks_state_by_severity(data):
    c, r1, r2, r3 = data["c"], data["r1"], data["r2"], data["r3"]
    assert ids(c, sort_by="nearest_valid_to") == [r1, r2, r3]
    assert ids(c, sort_by="nearest_valid_to", sort_dir="desc") == [r2, r1, r3]
    assert ids(c, sort_by="state", sort_dir="desc") == [r1, r2, r3]
    assert ids(c, sort_by="category") == [r3, r1, r2]                                       # nhãn: Phân bón trước Thuốc bảo vệ thực vật
    assert ids(c, sort_by="legal_name", sort_dir="desc") == [r3, r1, r2]
    assert ids(c, sort_by="biz_status", sort_dir="desc")[0] == r2


@pytest.mark.parametrize("key", SORT_KEYS)
def test_paging_never_repeats_or_loses_a_row(data, key):
    pages = [ids(data["c"], sort_by=key, page=p, page_size=1)[0] for p in (1, 2, 3)]
    assert sorted(pages) == sorted([data["r1"], data["r2"], data["r3"]])


@pytest.mark.parametrize("params", [{"sort_by": "note"}, {"sort_dir": "up"}, {"brand_id": 0}, {"processor_id": 2**63}, {"q": "x" * 101},
                                    {"party": "x" * 101}, {"state": "abc"}, {"page": 0}])
def test_bad_parameters_are_422(data, params):
    assert data["c"].get(URL, params=params).status_code == 422


def test_export_matches_list_and_is_logged(data):
    res = data["c"].get(f"{URL}/export", params={"q": "alpha", "sort_by": "state", "sort_dir": "desc"})
    assert res.status_code == 200, res.text
    rows = [r for r in load_workbook(BytesIO(res.content)).active.iter_rows(values_only=True) if r[0] == "Alpha thử"]
    assert len(rows) == 2 and rows[0][1] == "ALPHA-THỬ" and rows[1][1] != rows[0][1]       # trùng tên, khác mã pháp lý
    assert "Bên cho dùng tên: Bên giả Omega" in rows[0][2] and "Thương hiệu: Hiệu A" in rows[0][10] and rows[1][10] == "Mọi mã mang tên này"
    log = data["db"].query(ExportLog).one()
    assert log.row_count == 2 and "q=alpha" in log.filter_summary and "sort_by=state" in log.filter_summary
    assert data["c"].get(f"{URL}/export", params={"sort_by": "note"}).status_code == 422
    assert data["c"].get(f"{URL}/export", params={"q": "không có tên nào"}).status_code == 200


def test_permissions(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as, actions=("read",))
    assert c.get(URL).status_code == 200
    assert c.get(f"{URL}/export").status_code == 403
    world.grant("b1", "product", "all", actions=("read",))
    assert client_as(world.actor("b1")).get(URL).status_code == 403


def count_queries(db, call) -> int:
    seen, engine = [], db.get_bind()

    def watch(conn, cursor, statement, *a):
        seen.append(statement)

    event.listen(engine, "before_cursor_execute", watch)
    try:
        call()
    finally:
        event.remove(engine, "before_cursor_execute", watch)
    return len(seen)


def test_query_count_does_not_grow_with_records(data):
    c, db = data["c"], data["db"]
    get(c)                                                                                  # làm nóng bộ nhớ đệm quyền
    before = count_queries(db, lambda: get(c, page_size=200))
    for i in range(15):
        name = add_name(db, f"Tên thêm {i:02d}")
        rec = add_record(db, name.id)
        doc(db, rec, i)
        put(db, LegalRecordScope(legal_record_id=rec.id, brand_id=data["brand"].id),
            LegalRecordParty(legal_record_id=rec.id, party_role=1, party_name=f"Bên {i}"))
        add_product(db, f"Q{i}", legal_name_id=name.id)
    assert get(c, page_size=200)["total"] == 18
    assert count_queries(db, lambda: get(c, page_size=200)) == before


def test_expiring_filters_by_processor_brand_and_text(data):
    c, db, url = data["c"], data["db"], "/api/legal-documents/expiring"
    named = doc(db, db.get(LegalRecord, data["r3"]), 10, doc_no="SO-77", supplier_id=data["maker"].id)
    everyone = {i["legal_record_id"] for i in get(c, url)["items"]}
    assert everyone == {data["r1"], data["r3"]}
    by_maker = get(c, url, processor_id=data["maker"].id)
    assert by_maker["total"] == 2                                                           # r1 qua phạm vi, r3 qua nơi ghi trên giấy
    assert [i["legal_record_id"] for i in get(c, url, brand_id=data["brand"].id)["items"]] == [data["r1"]]
    assert get(c, url, brand_id=data["other"].id)["total"] == 0
    assert [i["id"] for i in get(c, url, q="so-77")["items"]] == [named.id]
    assert [i["legal_record_id"] for i in get(c, url, q="alpha")["items"]] == [data["r1"]]
    assert get(c, url, q="x")["total"] == 2                                                 # một ký tự: bỏ qua
    for bad in ({"processor_id": 0}, {"brand_id": "abc"}, {"q": "x" * 101}):
        assert c.get(url, params=bad).status_code == 422


def test_expiring_counts_and_excluded_doc_type(data):
    """duoc-CR-917: màn Hạn giấy tờ xin kèm số đếm; số đếm theo đúng bộ lọc nhưng không đổi theo ô tình trạng."""
    c, db, url = data["c"], data["db"], "/api/legal-documents/expiring"
    r1 = db.get(LegalRecord, data["r1"])
    doc(db, r1, 10)
    doc(db, r1, None)
    doc(db, r1, -5, doc_type=7)
    assert "counts" not in get(c, url)                                                      # không xin thì thân trả giữ nguyên
    every = {"state": ["soon", "expired", "renewing", "missing_date"], "with_counts": True, "within_days": 90}
    assert get(c, url, **every)["counts"] == {"soon": 1, "expired": 2, "renewing": 0, "missing_date": 1}
    got = get(c, url, **every, exclude_doc_type=7)
    assert got["counts"] == {"soon": 1, "expired": 1, "renewing": 0, "missing_date": 1}
    assert got["total"] == 3 and all(i["doc_type"] != 7 for i in got["items"])
    only = get(c, url, state="soon", with_counts=True, within_days=90, exclude_doc_type=7)
    assert only["total"] == 1 and only["counts"] == got["counts"]
    assert get(c, url, with_counts=True, processor_id=data["maker"].id + 999)["counts"] == {"soon": 0, "expired": 0, "renewing": 0, "missing_date": 0}
