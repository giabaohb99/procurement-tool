"""duoc-CR-812 P3 đợt B: hàm `check_product_legal` (C5, C25), ngưỡng, `POST /api/legal-checks`, số truy vấn — (S) SQLite bật khóa ngoài.

Mọi ca truyền `today` và `warn_days` THẲNG vào hàm (không đụng đồng hồ máy, không đụng bộ nhớ đệm cấu hình). Dữ liệu GIẢ.
"""
import inspect
from datetime import date, timedelta

import pytest
from sqlalchemy import event

from app.core import app_settings
from app.core.legal_codes import LegalExpiryState
from app.modules.legal_name import legal_check, legal_state
from app.modules.legal_name.legal_check import check_product_legal
from app.modules.legal_name.model import LegalDocument
from san_pham_p3_factory_cr812 import (TODAY, add_brand, add_doc, add_name, add_product, add_record, add_supplier, client_as,  # noqa: F401
                                       fk_db, legal_client, make_checked_product)

PERP = {"is_perpetual": True}
RENEW = {"is_renewing": True}


def display(db, pid, **kw):
    kw.setdefault("warn_days", 180)
    return check_product_legal(db, [pid], today=TODAY, **kw)[pid].display


# ── Bước 1: tình trạng từng giấy (biên, tham số) ────────────────────────────────
@pytest.mark.parametrize("doc,warn,expected", [
    ((2, 181), 180, 3),               # còn 181 ngày: còn hạn
    ((2, 180), 180, 4),               # đúng 180 ngày: sắp hết hạn
    ((2, 0), 180, 4),                 # hết hạn hôm nay vẫn là sắp hết hạn
    ((2, -1), 180, 7),                # hôm qua: hết hạn
    ((2, -1, RENEW), 180, 6),         # hôm qua, đang gia hạn
    ((2, None, PERP), 180, 3),        # vô hạn không ngày
    ((3, None), 180, 3),              # chứng nhận hợp quy không valid_to: còn hạn
    ((4, None), 180, 3),              # công bố hợp quy không valid_to: còn hạn
    ((5, None), 180, 5),              # thông báo tiếp nhận hợp quy không ngày: thiếu ngày
    ((5, -3), 180, 7),                # loại 5 CÓ xét hạn: đã qua là hết hạn
    ((2, None), 180, 5),              # loại khác không ngày: thiếu ngày
    ((2, 100), 90, 3),                # ngưỡng đổi bằng THAM SỐ: còn 100 ngày với ngưỡng 90 là còn hạn
    ((2, 100), 180, 4),
])
def test_single_document_state(fk_db, doc, warn, expected):  # noqa: F811
    p = make_checked_product(fk_db, [doc])
    assert display(fk_db, p.id, warn_days=warn) == expected


def test_inactive_document_does_not_count(fk_db):  # noqa: F811
    p = make_checked_product(fk_db, [(2, -10, {"is_active": False})], legal_status=1)
    assert display(fk_db, p.id) == 1                        # chỉ còn giấy ngưng: coi như hồ sơ không giấy, rơi về legal_status


def test_renewal_sequence_new_document_replaces_old(fk_db):  # noqa: F811
    p = make_checked_product(fk_db, [(2, -10, {"is_active": False}), (2, 400)])
    assert display(fk_db, p.id) == 3


# ── Bước 2 đến 4: hồ sơ, phạm vi, chín giá trị ──────────────────────────────────
def test_worst_document_of_record_wins(fk_db):  # noqa: F811
    p = make_checked_product(fk_db, [(2, 400), (3, -5)])
    assert display(fk_db, p.id) == 7


def test_record_without_documents_is_not_missing_date(fk_db):  # noqa: F811
    """Bẫy LEFT JOIN: hồ sơ không giấy ra tình trạng 0, không thành *thiếu ngày* (5, nên hiện 5)."""
    p = make_checked_product(fk_db, [], legal_status=2)
    assert display(fk_db, p.id) == 2                         # hồ sơ áp dụng nhưng không giấy: rơi về legal_status


def test_mixed_records_without_docs_do_not_hide_expired_one(fk_db):  # noqa: F811
    p = make_checked_product(fk_db, records=[[], [(2, -30)]], legal_status=2)
    assert display(fk_db, p.id) == 7                         # KHÔNG ra legal_status (2): hồ sơ không giấy không lấn hồ sơ hết hạn


def test_two_records_without_docs_fall_back_to_manual_status(fk_db):  # noqa: F811
    p = make_checked_product(fk_db, records=[[], []], legal_status=1)
    assert display(fk_db, p.id) == 1


def test_best_record_wins_expired_plus_valid_is_valid(fk_db):  # noqa: F811
    p = make_checked_product(fk_db, records=[[(2, -30)], [(2, 400)]])
    assert display(fk_db, p.id) == 3


def test_inactive_record_ignored_but_stopped_business_record_counts(fk_db):  # noqa: F811
    off = make_checked_product(fk_db, [(2, 400)], code="OFF", name="Tên thử L9002", record_over={"is_active": False}, legal_status=1)
    stopped = make_checked_product(fk_db, [(2, 400)], code="STOP", name="Tên thử L9003", record_over={"biz_status": 3})
    assert display(fk_db, off.id) == 1                       # hồ sơ ngưng dùng bị loại: tên không còn hồ sơ nào
    assert display(fk_db, stopped.id) == 3                   # ngưng kinh doanh vẫn tính


def test_unlinked_product_and_name_without_records_use_manual_status(fk_db):  # noqa: F811
    for status in (0, 1, 2):
        assert display(fk_db, add_product(fk_db, f"F{status}", legal_status=status).id) == status
    n = add_name(fk_db, "Tên thử L9004")
    p = add_product(fk_db, "NOREC", legal_name_id=n.id, legal_status=1)
    assert display(fk_db, p.id) == 1


def test_scope_brand_company_processor_dimensions(fk_db):  # noqa: F811
    a, b = add_brand(fk_db, "A", "Hiệu A"), add_brand(fk_db, "B", "Hiệu B")
    p_b = make_checked_product(fk_db, [(2, 400)], code="PB", name="Tên thử L9005", brand_id=b.id, scopes={1: [("brand_id", a.id)]})
    assert display(fk_db, p_b.id) == 8                       # hồ sơ chỉ của thương hiệu A, mã thương hiệu B
    p_none = make_checked_product(fk_db, [(2, 400)], code="PN", name="Tên thử L9006", scopes={1: [("brand_id", a.id)]})
    assert display(fk_db, p_none.id) == 3                    # mã chưa có thương hiệu: không loại (bước 3b)
    from app.modules.company.model import Company
    ca, cb = (Company(code=c, name=f"Công ty {c}", is_active=True) for c in ("CA", "CB"))
    fk_db.add_all([ca, cb])
    fk_db.commit()
    p_co = make_checked_product(fk_db, [(2, 400)], code="PC", name="Tên thử L9007", scopes={1: [("company_id", ca.id)]})
    assert display(fk_db, p_co.id) == 3                      # không truyền công ty: bỏ qua chiều
    assert display(fk_db, p_co.id, company_id=ca.id) == 3
    assert display(fk_db, p_co.id, company_id=cb.id) == 8
    hl, bs = add_supplier(fk_db, "HL", is_processor=True), add_supplier(fk_db, "BS", is_processor=True)
    p_pr = make_checked_product(fk_db, [(2, 400)], code="PP", name="Tên thử L9008", scopes={1: [("supplier_id", hl.id)]})
    assert display(fk_db, p_pr.id) == 3 and display(fk_db, p_pr.id, processor_id=hl.id) == 3
    result = check_product_legal(fk_db, [p_pr.id], processor_id=bs.id, today=TODAY)[p_pr.id]
    assert result.display == 8 and "nơi gia công" in result.warning
    p_prod = make_checked_product(fk_db, [(2, 400)], code="PM", name="Tên thử L9009", scopes={1: [("product_id", p_pr.id)]})
    assert display(fk_db, p_prod.id) == 8                    # hồ sơ chỉ của mã khác


def test_all_nine_display_values_are_reachable(fk_db):  # noqa: F811
    seen = {display(fk_db, add_product(fk_db, f"S{s}", legal_status=s).id) for s in (0, 1, 2)}
    cases = {3: [(2, 400)], 4: [(2, 90)], 5: [(2, None)], 6: [(2, -3, RENEW)], 7: [(2, -3)]}
    for value, docs in cases.items():
        seen.add(display(fk_db, make_checked_product(fk_db, docs, code=f"V{value}", name=f"Tên thử V{value}").id))
    other = add_brand(fk_db, "OT", "Hiệu khác")
    seen.add(display(fk_db, make_checked_product(fk_db, [(2, 400)], code="V8", name="Tên thử V8",
                                                 scopes={1: [("brand_id", other.id)]}, brand_id=add_brand(fk_db, "X", "X").id).id))
    assert seen == set(range(9))


def test_check_never_writes_legal_status(fk_db):  # noqa: F811
    p = make_checked_product(fk_db, [(2, -3)], legal_status=2)
    assert display(fk_db, p.id) == 7
    fk_db.refresh(p)
    assert p.legal_status == 2                               # G9: nhãn hết hạn, cột chuyển tay giữ nguyên


# ── C25 đối chiếu: các tình huống của `03-truy-xuat.py` ─────────────────────────
def test_cases_from_the_runnable_prototype(fk_db):  # noqa: F811
    aba, ida = add_brand(fk_db, "ABA", "ABA"), add_brand(fk_db, "IDA", "IDA")
    hl, basel = add_supplier(fk_db, "HL", is_processor=True), add_supplier(fk_db, "BASEL", is_processor=True)
    rows = [("L9001", [(2, 400)], None, 3), ("L9002", [(2, 90)], None, 4), ("L9003", [(2, -30, RENEW)], None, 6),
            ("L9004", [(2, -30)], None, 7)]
    for code, docs, scopes, want in rows:
        assert display(fk_db, make_checked_product(fk_db, docs, code=code, name=f"Tên thử {code}", brand_id=ida.id).id) == want, code
    assert display(fk_db, make_checked_product(fk_db, records=[[(2, -30)], [(2, 400)]], code="L9005", name="Tên thử L9005").id) == 3
    assert display(fk_db, make_checked_product(fk_db, [(2, 400)], code="L9006", name="Tên thử L9006", brand_id=ida.id,
                                               scopes={1: [("brand_id", aba.id)]}).id) == 8
    assert display(fk_db, make_checked_product(fk_db, [], code="L9007", name="Tên thử L9007", legal_status=1).id) == 1
    p8 = make_checked_product(fk_db, [(2, 400)], code="L9008", name="Tên thử L9008", scopes={1: [("supplier_id", hl.id)]})
    assert display(fk_db, p8.id) == 3 and display(fk_db, p8.id, processor_id=hl.id) == 3
    assert display(fk_db, p8.id, processor_id=basel.id) == 8
    assert display(fk_db, add_product(fk_db, "HH9036", legal_status=2).id) == 2


# ── Câu cảnh báo, chi tiết ──────────────────────────────────────────────────────
def test_warning_names_the_worst_document_of_best_record(fk_db):  # noqa: F811
    p = make_checked_product(fk_db, [(5, -3, {"doc_no": "GIẢ-77"})])
    chk = check_product_legal(fk_db, [p.id], today=TODAY)[p.id]
    assert chk.display == 7 and chk.label == "Hết hạn"
    for part in ("Thông báo tiếp nhận hợp quy", "GIẢ-77", (TODAY - timedelta(days=3)).strftime("%d/%m/%Y"), "pháp lý Tên thử L9001"):
        assert part in chk.warning, (part, chk.warning)
    soon = check_product_legal(fk_db, [make_checked_product(fk_db, [(2, 10)], code="S", name="Tên thử S").id], today=TODAY)
    assert "sắp hết hạn" in next(iter(soon.values())).warning
    ok = make_checked_product(fk_db, [(2, 400)], code="OK", name="Tên thử OK")
    assert check_product_legal(fk_db, [ok.id], today=TODAY)[ok.id].warning == ""


def test_detail_lists_records_documents_and_exclusions(fk_db):  # noqa: F811
    brand = add_brand(fk_db, "A", "Hiệu A")
    p = make_checked_product(fk_db, records=[[(2, -3), (3, 400)], [(2, 90)]], scopes={2: [("brand_id", brand.id)]}, brand_id=None)
    chk = check_product_legal(fk_db, [p.id], today=TODAY, detail=True)[p.id]
    assert [r["legal_name"] for r in chk.records] == ["Tên thử L9001"] * 2 and chk.records[0]["legal_name_id"] != chk.records[1]["legal_name_id"] and chk.records[0]["state"] == 5 + 0 and len(chk.records[0]["documents"]) == 2
    assert chk.records[0]["applies"] is True and chk.records[0]["documents"][0]["state_label"]
    assert chk.to_dict()["records"] and "records" not in check_product_legal(fk_db, [p.id], today=TODAY)[p.id].to_dict()
    only_a = add_brand(fk_db, "B", "Hiệu B")
    q = make_checked_product(fk_db, [(2, 400)], code="Q", name="Tên thử Q", scopes={1: [("brand_id", brand.id)]}, brand_id=only_a.id)
    det = check_product_legal(fk_db, [q.id], today=TODAY, detail=True)[q.id]
    assert det.records[0]["excluded_by"] == ["brand"] and det.records[0]["applies"] is False
    assert det.to_dict()["decided_record_id"] is None


def test_detail_names_the_deciding_record_cr896(fk_db):  # noqa: F811
    """Hồ sơ 1 hết hạn, 2 và 3 còn hạn: kết luận theo hồ sơ 2 (tốt nhất, số nhỏ hơn). Không `detail` thì không có khóa này."""
    p = make_checked_product(fk_db, records=[[(2, -3)], [(2, 400)], [(2, 500)]])
    out = check_product_legal(fk_db, [p.id], today=TODAY, detail=True)[p.id].to_dict()
    assert out["decided_record_id"] == out["records"][1]["id"]
    assert "decided_record_id" not in check_product_legal(fk_db, [p.id], today=TODAY)[p.id].to_dict()
    empty = make_checked_product(fk_db, records=[[]], code="E", name="Tên thử E")
    assert check_product_legal(fk_db, [empty.id], today=TODAY, detail=True)[empty.id].to_dict()["decided_record_id"] is None


def test_missing_products_are_absent_and_empty_input_is_empty(fk_db):  # noqa: F811
    assert check_product_legal(fk_db, [], today=TODAY) == {}
    assert check_product_legal(fk_db, [987654], today=TODAY) == {}


def test_default_today_is_vietnam_today(fk_db, monkeypatch):  # noqa: F811
    p = make_checked_product(fk_db, [(2, 0)])               # hết hạn đúng TODAY
    monkeypatch.setattr(legal_state, "vn_today", lambda: TODAY + timedelta(days=1))
    assert check_product_legal(fk_db, [p.id], warn_days=180)[p.id].display == 7      # ngày VN đã sang hôm sau
    monkeypatch.setattr(legal_state, "vn_today", lambda: TODAY)
    assert check_product_legal(fk_db, [p.id], warn_days=180)[p.id].display == 4


def test_check_modules_never_raise_http_errors():
    """Kiểm pháp lý chỉ cảnh báo: không đường nào của nó ném lỗi chặn."""
    for module in (legal_check, legal_state):
        assert "HTTPException" not in inspect.getsource(module)


# ── Hai dạng tình trạng giấy khớp nhau ──────────────────────────────────────────
def test_sql_and_python_state_agree(fk_db):  # noqa: F811
    from sqlalchemy import select
    rec = add_record(fk_db, add_name(fk_db).id)
    specs = [(2, 181, {}), (2, 180, {}), (2, 0, {}), (2, -1, {}), (2, -1, RENEW), (2, None, PERP), (3, None, {}), (4, None, {}),
             (5, None, {}), (5, -3, {}), (2, None, {}), (2, 400, PERP)]
    docs = [add_doc(fk_db, rec.id, t, valid_to=None if d is None else TODAY + timedelta(days=d), **kw) for t, d, kw in specs]
    warn_until = TODAY + timedelta(days=180)
    rows = dict(fk_db.execute(select(LegalDocument.id, legal_state.doc_state_expr(TODAY, warn_until))).all())
    for doc in docs:
        assert rows[doc.id] == legal_state.doc_state_value(doc, TODAY, warn_until), (doc.doc_type, doc.valid_to)


# ── Số truy vấn cố định ─────────────────────────────────────────────────────────
def _count_selects(db, fn):
    seen = []
    engine = db.get_bind()

    def watch(conn, cursor, statement, *a):
        seen.append(statement)

    event.listen(engine, "before_cursor_execute", watch)
    try:
        fn()
    finally:
        event.remove(engine, "before_cursor_execute", watch)
    return len(seen)


def test_check_uses_one_query_for_one_or_two_hundred_products(fk_db):  # noqa: F811
    first = make_checked_product(fk_db, records=[[(2, -3)], [(2, 90)]], code="Q0")
    ids = [first.id] + [add_product(fk_db, f"Q{i}", legal_name_id=first.legal_name_id).id for i in range(1, 200)]
    for detail in (False, True):
        one = _count_selects(fk_db, lambda: check_product_legal(fk_db, ids[:1], today=TODAY, detail=detail))
        many = _count_selects(fk_db, lambda: check_product_legal(fk_db, ids, today=TODAY, detail=detail))
        assert one == many == 1, (detail, one, many)
    assert len(check_product_legal(fk_db, ids, today=TODAY)) == 200


# ── Ngưỡng ──────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("raw,expected", [(0, 180), (-5, 180), (5000, 3650), ("abc", 180), (None, 180), (90, 90), (3650, 3650), (1, 1)])
def test_read_legal_warn_days_clamps(monkeypatch, raw, expected):
    monkeypatch.setattr(app_settings, "get", lambda key: raw if key == "legal_expiry_warn_days" else None)
    assert legal_state.read_legal_warn_days() == expected


def test_setting_field_saves_validates_and_drives_the_api(fk_db, world, client_as, monkeypatch):  # noqa: F811
    import time

    from fastapi import HTTPException

    from app.modules.setting import service as setting_service
    from app.modules.setting.model import Setting

    def load_from_test_db():           # `app_settings._load` thật mở MySQL thật; bài kiểm đọc DB của chính nó
        app_settings._cache = {row.skey: row.svalue for row in fk_db.query(Setting).all()}
        app_settings._exp = time.time() + app_settings._TTL

    monkeypatch.setattr(app_settings, "_load", load_from_test_db)
    app_settings.refresh()
    uid = world.user_id("a1")
    assert legal_state.read_legal_warn_days() == 180
    for bad in (0, 3651, "x"):
        with pytest.raises(HTTPException):
            setting_service.save(fk_db, {"legal_expiry_warn_days": bad}, user_id=uid)
    setting_service.save(fk_db, {"legal_expiry_warn_days": ""}, user_id=uid)         # ô trống được nhận
    assert legal_state.read_legal_warn_days() == 180
    c = legal_client(world, client_as)
    p = make_checked_product(fk_db, [(2, 100)])
    # `POST /api/legal-checks` tính theo ngày VN hôm nay thật, nên dựng giấy theo ngày thật.
    real = date.today()
    for doc in fk_db.query(LegalDocument).all():
        doc.valid_to = real + timedelta(days=100)
    fk_db.commit()
    body = {"product_ids": [p.id]}
    assert c.post("/api/legal-checks", json=body).json()["data"][str(p.id)]["display"] == 4
    setting_service.save(fk_db, {"legal_expiry_warn_days": 90}, user_id=uid)
    assert c.post("/api/legal-checks", json=body).json()["data"][str(p.id)]["display"] == 3
    setting_service.save(fk_db, {"legal_expiry_warn_days": ""}, user_id=uid)
    app_settings.refresh()


# ── Đường API: chỉ cảnh báo, không chặn (C5) ────────────────────────────────────
def test_legal_checks_endpoint_and_nothing_is_blocked(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as, actions=("read", "create", "write", "delete"))
    world.grant("a1", "product", "all", actions=("read", "write"))
    real = date.today()
    expired = make_checked_product(fk_db, [(2, -3, {"doc_no": "GIẢ-9"})])
    for doc in fk_db.query(LegalDocument).all():
        doc.valid_to = real - timedelta(days=3)
    fk_db.commit()
    plain = add_product(fk_db, "PLAIN", legal_status=1)
    out = c.post("/api/legal-checks", json={"product_ids": [expired.id, plain.id, 99999], "detail": True})
    assert out.status_code == 200, out.text
    data = out.json()["data"]
    assert set(data) == {str(expired.id), str(plain.id)}
    chk = data[str(expired.id)]
    assert chk["display"] == 7 and "GIẢ-9" in chk["warning"] and "pháp lý Tên thử" in chk["warning"] and chk["records"][0]["documents"]
    assert data[str(plain.id)]["display"] == 1
    # mọi thao tác trên mã có giấy hết hạn đều thành công
    assert c.patch(f"/api/products/{expired.id}", json={"name": "Đổi tên"}).status_code == 200
    assert c.post(f"/api/products/{expired.id}/status", json={"legal_status": 2}).status_code == 200
    n = fk_db.get(type(fk_db.query(LegalDocument).first().record), fk_db.query(LegalDocument).first().legal_record_id)
    rid, nid = n.id, n.legal_name_id
    assert c.put("/api/products/legal-name", json={"product_ids": [plain.id], "legal_name_id": nid}).status_code == 200
    assert c.patch(f"/api/legal-records/{rid}", json={"note": "sửa"}).status_code == 200
    assert c.put(f"/api/legal-records/{rid}/parties", json={"items": [{"party_name": "Bên (giả)"}]}).status_code == 200
    assert c.put(f"/api/legal-records/{rid}/scopes", json={"items": [{"product_id": plain.id}]}).status_code == 200
    assert c.post(f"/api/legal-records/{rid}/documents", json={"doc_type": 2, "valid_to": "2020-01-01"}).status_code == 201
    fk_db.expire_all()
    assert fk_db.get(type(expired), expired.id).legal_status == 2       # G9: cột chuyển tay giữ giá trị người đặt


def test_legal_checks_validation_and_permission(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    assert c.post("/api/legal-checks", json={"product_ids": list(range(1, 202))}).status_code == 422
    assert c.post("/api/legal-checks", json={"product_ids": []}).status_code == 422
    world.grant("a2", "product", "all", actions=("read",))
    assert client_as(world.actor("a2")).post("/api/legal-checks", json={"product_ids": [1]}).status_code == 403


# ── Sửa theo rà mã (N4, G1, G2) ─────────────────────────────────────────────────
def test_warning_does_not_repeat_giay_prefix():
    """N4: nhãn loại giấy 2 đã mở đầu bằng "Giấy" nên câu không được lặp "Giấy Giấy"."""
    def sentence(doc_type):
        rec = {"legal_name": "Tên thử", "documents": [{"state": int(LegalExpiryState.EXPIRING_SOON), "doc_type": doc_type, "doc_no": "GIẢ-1", "valid_to": TODAY}]}
        return legal_check._worst_document_sentence(rec)
    assert sentence(2).startswith("Giấy đăng ký, lưu hành GIẢ-1 sắp hết hạn")
    assert "Giấy Giấy" not in sentence(2)
    assert sentence(5).startswith("Giấy Thông báo tiếp nhận hợp quy GIẢ-1")


def test_non_positive_company_and_processor_are_treated_as_blank(fk_db, world, client_as):  # noqa: F811
    """G1: `company_id` / `processor_id` bằng 0 hay âm là trống, không loại hồ sơ có phạm vi riêng công ty / nơi gia công."""
    c = legal_client(world, client_as)
    comp = world.co["A"]
    sup = add_supplier(fk_db, "SG1", is_processor=True)
    p = make_checked_product(fk_db, [(2, 400)], scopes={1: [("company_id", comp)]})
    q = make_checked_product(fk_db, [(2, 400)], code="Q", name="Tên thử Q", scopes={1: [("supplier_id", sup.id)]})
    for bad in (0, -1):
        out = c.post("/api/legal-checks", json={"product_ids": [p.id, q.id], "company_id": bad, "processor_id": bad}).json()["data"]
        assert out[str(p.id)]["display"] == 3 and out[str(q.id)]["display"] == 3, (bad, out)


def test_warn_days_is_clamped_in_today_and_warn_until():
    """G2: ngưỡng ngoài [1, 3650] được kẹp, không tràn `date`."""
    assert legal_state.today_and_warn_until(10 ** 9, TODAY) == (TODAY, TODAY + timedelta(days=3650))
    assert legal_state.today_and_warn_until(-5, TODAY) == (TODAY, TODAY + timedelta(days=1))
    assert legal_state.today_and_warn_until(180, TODAY)[1] == TODAY + timedelta(days=180)
