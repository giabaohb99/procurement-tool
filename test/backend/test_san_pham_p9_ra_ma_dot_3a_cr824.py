"""duoc-CR-824 đợt 3a: BE-1 (`include=bom,legal` + lọc `has_active_bom` của danh sách mã), BE-5 (xuất Excel danh sách định mức),
BE-6 (xuất Excel cặp mã nhà cung cấp), BE-7 (xuất Excel danh mục Sản phẩm theo bộ lọc) — (S) SQLite. Dữ liệu GIẢ."""
from io import BytesIO

from quyen_tab_san_pham_cr927 import grant_with_tabs
import pytest
from openpyxl import load_workbook

from app.core import legal_codes as lc
from app.modules.export_log.model import ExportLog
from san_pham_p3_factory_cr812 import make_checked_product
from san_pham_p4_api_cr814 import build_sample, client_as, data, fk_db  # noqa: F401
from san_pham_p5_factory_cr815 import add_pair, make_world


def _grant(world, client_as, **ents):  # noqa: F811
    grant_with_tabs(world, "a1", **ents)
    return client_as(world.actor("a1"))


def _sheet(res):
    assert res.status_code == 200, (res.status_code, res.text[:300])
    wb = load_workbook(BytesIO(res.content))
    return [[c.value for c in row] for row in wb.active.iter_rows()]


def _codes(res) -> set[str]:
    return {r["code"] for r in data(res)["items"]}


def _selects(db, fn):
    from sqlalchemy import event
    seen = []
    engine = db.get_bind()
    listener = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
    event.listen(engine, "before_cursor_execute", listener)
    try:
        out = fn()
    finally:
        event.remove(engine, "before_cursor_execute", listener)
    return out, len([s for s in seen if s.lstrip().upper().startswith("SELECT")])


# ---------------------------------------------------------------- BE-1
@pytest.fixture
def listing(fk_db):  # noqa: F811
    sample = build_sample(fk_db)
    legal = make_checked_product(fk_db, docs=[(2, 500)], code="P-LG", name="Tên pháp lý thử")
    return sample, legal


ROLES = {"item_role": "0,1,2,3,4,5", "page_size": 100}


def test_list_without_include_is_unchanged(listing, world, client_as):  # noqa: F811
    c = _grant(world, client_as, product=("read",))
    row = data(c.get("/api/products", params=ROLES))["items"][0]
    assert "has_active_bom" not in row and "legal_display" not in row


def test_include_bom_marks_only_products_with_an_active_bom(listing, world, client_as):  # noqa: F811
    sample, _ = listing
    c = _grant(world, client_as, product=("read",))
    rows = data(c.get("/api/products", params={**ROLES, "include": "bom"}))["items"]
    flagged = {r["code"] for r in rows if r["has_active_bom"]}
    assert flagged == {sample.p.hh.code, sample.p.btpr.code}
    assert all(isinstance(r["has_active_bom"], bool) for r in rows) and "legal_display" not in rows[0]


def test_has_active_bom_filter_true_false_and_none(listing, world, client_as):  # noqa: F811
    sample, legal = listing
    c = _grant(world, client_as, product=("read",))
    yes = _codes(c.get("/api/products", params={**ROLES, "has_active_bom": True}))
    no = _codes(c.get("/api/products", params={**ROLES, "has_active_bom": False}))
    every = _codes(c.get("/api/products", params=ROLES))
    assert yes == {sample.p.hh.code, sample.p.btpr.code} and yes.isdisjoint(no) and yes | no == every and legal.code in no


def test_draft_or_retired_bom_does_not_count_as_active(fk_db, world, client_as):  # noqa: F811
    from san_pham_p4_api_cr814 import RAW, add_units, line, make_bom
    from san_pham_p1_factory_cr809 import add_product
    u = add_units(fk_db)
    comp = add_product(fk_db, "NL-X", stock_unit_id=u.kg.id, unit="Kg", item_role=1)
    fin = add_product(fk_db, "TP-X", stock_unit_id=u.chai.id, unit="Chai", item_role=4)
    make_bom(fk_db, fin, [line(comp, "1", u.kg, RAW)], base_unit=u.chai, activate=False)
    c = _grant(world, client_as, product=("read",))
    assert "TP-X" not in _codes(c.get("/api/products", params={**ROLES, "has_active_bom": True}))
    assert "TP-X" in _codes(c.get("/api/products", params={**ROLES, "has_active_bom": False}))


def test_include_legal_needs_legal_name_read_and_never_leaks(listing, world, client_as):  # noqa: F811
    _, legal = listing
    no_perm = _grant(world, client_as, product=("read",))
    rows = {r["code"]: r for r in data(no_perm.get("/api/products", params={**ROLES, "include": "legal"}))["items"]}
    assert rows[legal.code]["legal_display"] is None and rows[legal.code]["legal_display_label"] is None
    world.grant("a1", "legal_name", "all", actions=("read",))
    from app.core.auth import perm_cache_clear
    perm_cache_clear(None)
    rows = {r["code"]: r for r in data(no_perm.get("/api/products", params={**ROLES, "include": "legal"}))["items"]}
    shown = rows[legal.code]
    assert shown["legal_display"] is not None
    assert shown["legal_display_label"] == lc.PRODUCT_LEGAL_DISPLAY_SET.label_of(str(shown["legal_display"]))


def test_include_rejects_unknown_key(listing, world, client_as):  # noqa: F811
    c = _grant(world, client_as, product=("read",))
    assert c.get("/api/products", params={"include": "bom,xyz"}).status_code == 422
    assert c.get("/api/products", params={"include": "x" * 40}).status_code == 422


def test_include_query_count_does_not_grow_with_page_size(fk_db, world, client_as):  # noqa: F811
    from san_pham_p1_factory_cr809 import add_product
    for i in range(30):
        add_product(fk_db, f"CNT{i:02d}", item_role=1)
    world.grant("a1", "legal_name", "all", actions=("read",))
    c = _grant(world, client_as, product=("read",))
    params = {"include": "bom,legal", "search": "CNT"}
    c.get("/api/products", params={**params, "page_size": 1})        # làm ấm bộ đệm quyền, cấu hình
    _, small = _selects(fk_db, lambda: c.get("/api/products", params={**params, "page_size": 3}))
    _, large = _selects(fk_db, lambda: c.get("/api/products", params={**params, "page_size": 30}))
    assert small == large


# ---------------------------------------------------------------- BE-5
def test_bom_export_follows_list_filter_and_logs(listing, fk_db, world, client_as):  # noqa: F811
    sample, _ = listing
    c = _grant(world, client_as, bom=("read", "export"))
    rows = _sheet(c.get("/api/boms/export"))
    assert rows[0][0] == "Mã định mức" and {r[0] for r in rows[1:]} == {sample.hh.code, sample.btpr.code}
    only = _sheet(c.get("/api/boms/export", params={"item_role": 4}))
    assert [r[0] for r in only[1:]] == [sample.hh.code]
    ordered = _sheet(c.get("/api/boms/export", params={"sort_by": "code", "sort_dir": "desc"}))
    assert [r[0] for r in ordered[1:]] == sorted([sample.hh.code, sample.btpr.code], reverse=True)
    logs = fk_db.query(ExportLog).filter_by(entity="bom").order_by(ExportLog.id).all()
    assert [log.row_count for log in logs] == [2, 1, 2] and all(log.fmt == "xlsx" and log.file_id == 0 for log in logs)
    assert "item_role=4" in logs[1].filter_summary and "sort_by=code" in logs[2].filter_summary


def test_bom_export_needs_read_and_export_and_validates_sort(listing, world, client_as):  # noqa: F811
    assert _grant(world, client_as, bom=("read",)).get("/api/boms/export").status_code == 403
    c = _grant(world, client_as, bom=("read", "export"))
    assert c.get("/api/boms/export", params={"sort_by": "zzz"}).status_code == 422
    assert c.get("/api/boms/export", params={"item_role": 9}).status_code == 422


def test_bom_export_without_read_is_403(listing, world, client_as):  # noqa: F811
    assert _grant(world, client_as, bom=("export",)).get("/api/boms/export").status_code == 403


def test_bom_export_over_row_limit_is_400(listing, world, client_as, monkeypatch):  # noqa: F811
    import app.core.export_xlsx as xl
    monkeypatch.setattr(xl, "MAX_ROWS", 1)
    assert _grant(world, client_as, bom=("read", "export")).get("/api/boms/export").status_code == 400


# ---------------------------------------------------------------- BE-6
@pytest.fixture
def pairs(fk_db):  # noqa: F811
    w = make_world(fk_db)
    approved = add_pair(fk_db, w.p.cht, w.s.a, "A-001", approve=True)
    pending = add_pair(fk_db, w.p.nap, w.s.b, "B-002")
    return w, approved, pending


def test_pair_export_follows_list_filter_and_logs(pairs, fk_db, world, client_as):  # noqa: F811
    _, approved, pending = pairs
    c = _grant(world, client_as, supplier=("read", "export"))
    rows = _sheet(c.get("/api/product-supplier-codes/export"))
    assert rows[0][2] == "Mã bên họ" and {r[2] for r in rows[1:]} == {"A-001", "B-002"}
    only = _sheet(c.get("/api/product-supplier-codes/export", params={"status": 1}))
    assert [r[2] for r in only[1:]] == ["B-002"]
    assert fk_db.query(ExportLog).filter_by(entity="product_supplier_code").count() == 2


def test_pair_export_accepts_bom_export_and_needs_a_read_key(pairs, world, client_as):  # noqa: F811
    assert _grant(world, client_as, bom=("read", "export")).get("/api/product-supplier-codes/export").status_code == 200


def test_pair_export_denied_without_export_or_read(pairs, world, client_as):  # noqa: F811
    assert _grant(world, client_as, supplier=("read",)).get("/api/product-supplier-codes/export").status_code == 403
    world.grant("a2", "supplier", "all", actions=("export",))
    assert client_as(world.actor("a2")).get("/api/product-supplier-codes/export").status_code == 403


def test_pair_export_validates_sort_and_row_limit(pairs, world, client_as, monkeypatch):  # noqa: F811
    c = _grant(world, client_as, supplier=("read", "export"))
    assert c.get("/api/product-supplier-codes/export", params={"sort_by": "zzz"}).status_code == 422
    import app.core.export_xlsx as xl
    monkeypatch.setattr(xl, "MAX_ROWS", 1)
    assert c.get("/api/product-supplier-codes/export").status_code == 400


# ---------------------------------------------------------------- BE-7
def test_product_export_takes_item_role_and_default_stays_purchasing_only(listing, world, client_as):  # noqa: F811
    sample, _ = listing
    c = _grant(world, client_as, product=("read", "export"))
    default = {r[0] for r in _sheet(c.get("/api/products/export"))[1:]}
    assert sample.p.hh.code not in default and sample.p.cht.code in default                 # loại 4 bị ẩn như danh sách
    wide = {r[0] for r in _sheet(c.get("/api/products/export", params={"item_role": "0,1,2,3,4,5"}))[1:]}
    assert sample.p.hh.code in wide and default <= wide
    only4 = {r[0] for r in _sheet(c.get("/api/products/export", params={"item_role": 4}))[1:]}
    assert only4 == {sample.p.hh.code}


def test_product_export_filters_by_has_active_bom_and_search(listing, world, client_as):  # noqa: F811
    sample, _ = listing
    c = _grant(world, client_as, product=("read", "export"))
    yes = {r[0] for r in _sheet(c.get("/api/products/export", params={**ROLES, "has_active_bom": True}))[1:]}
    assert yes == {sample.p.hh.code, sample.p.btpr.code}
    found = {r[0] for r in _sheet(c.get("/api/products/export", params={**ROLES, "search": "NLT9001"}))[1:]}
    assert found == {"NLT9001"}


def test_product_export_legal_column_only_with_legal_name_read(listing, fk_db, world, client_as):  # noqa: F811
    c = _grant(world, client_as, product=("read", "export"))
    head = _sheet(c.get("/api/products/export", params=ROLES))[0]
    assert "Có định mức" in head and "Pháp lý (tính từ giấy tờ)" not in head
    world.grant("a2", "product", "all", actions=("read", "export"))
    world.grant("a2", "legal_name", "all", actions=("read",))
    rows = _sheet(client_as(world.actor("a2")).get("/api/products/export", params=ROLES))
    col = rows[0].index("Pháp lý (tính từ giấy tờ)")
    assert any(r[col] for r in rows[1:])
    assert fk_db.query(ExportLog).filter_by(entity="product").count() == 2


def test_product_export_needs_export_permission_and_row_limit(listing, world, client_as, monkeypatch):  # noqa: F811
    assert _grant(world, client_as, product=("read",)).get("/api/products/export").status_code == 403
    c = _grant(world, client_as, product=("read", "export"))
    assert c.get("/api/products/export", params={"item_role": "x"}).status_code == 422
    monkeypatch.setattr("app.modules.product.export_service.MAX_PRODUCT_ROWS", 1)   # trần riêng của sản phẩm (duoc-CR-907)
    assert c.get("/api/products/export", params=ROLES).status_code == 400
