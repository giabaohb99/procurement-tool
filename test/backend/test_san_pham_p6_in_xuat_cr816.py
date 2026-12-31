"""duoc-CR-816 P6-05 (F6): in một bản định mức, xuất Excel một bản, xuất Excel danh sách tên pháp lý — (S) SQLite. Dữ liệu GIẢ."""
from io import BytesIO

from quyen_tab_san_pham_cr927 import grant_with_tabs
import pytest
from openpyxl import load_workbook

from app.modules.audit.model import AuditLog
from app.modules.export_log.model import ExportLog
from app.modules.legal_name.model import LegalName
from san_pham_p3_factory_cr812 import add_name, add_record
from san_pham_p4_api_cr814 import build_sample, client_as, data, fk_db  # noqa: F401


@pytest.fixture
def sample(fk_db):  # noqa: F811
    return build_sample(fk_db)


def _client(world, client_as, **ents):  # noqa: F811
    grant_with_tabs(world, "a1", **ents)
    return client_as(world.actor("a1"))


def _sheet(res):
    wb = load_workbook(BytesIO(res.content))
    return [[c.value for c in row] for row in wb.active.iter_rows()]


def test_print_one_level_returns_lines_and_writes_print_and_formula_view(sample, fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, bom=("read", "print"))
    body = data(c.get(f"/api/boms/{sample.btpr.id}/print"))
    assert body["mode"] == "levels_1" and body["bom"]["code"] == sample.btpr.code and len(body["lines"]) == 3
    assert fk_db.query(AuditLog).filter_by(entity="bom", entity_id=sample.btpr.id, action="print").count() == 1
    assert fk_db.query(AuditLog).filter_by(entity="bom", entity_id=sample.btpr.id, action="formula_view").count() == 1


def test_print_all_levels_explodes_by_qty_and_logs_each_bom_with_formula_lines(sample, fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, bom=("read", "print"))
    body = data(c.get(f"/api/boms/{sample.hh.id}/print", params={"levels": "all", "qty": 100}))
    assert body["mode"] == "all" and float(body["qty"]) == 100 and {ln["level"] for ln in body["lines"]} == {1, 2}
    assert fk_db.query(AuditLog).filter_by(entity_id=sample.btpr.id, action="formula_view").count() == 1     # bản ruột có nguyên liệu
    assert fk_db.query(AuditLog).filter_by(entity_id=sample.hh.id, action="formula_view").count() == 1       # bản có ruột (duoc-CR-947)


def test_all_levels_carry_component_names_in_print_and_excel(sample, world, client_as):  # noqa: F811
    """Phiếu và Excel mọi tầng phải có TÊN thành phần, không chỉ mã (duoc-CR-917)."""
    c = _client(world, client_as, bom=("read", "print", "export"))
    params = {"levels": "all", "qty": 10}
    coded = [ln for ln in data(c.get(f"/api/boms/{sample.hh.id}/print", params=params))["lines"] if ln["component_code"]]
    assert coded and all(ln["component_name"] for ln in coded)
    rows = _sheet(c.get(f"/api/boms/{sample.hh.id}/export", params=params))[1:]
    assert {r[2]: r[3] for r in rows if r[2]} == {ln["component_code"]: ln["component_name"] for ln in coded}


def test_print_validates_levels_and_qty(sample, world, client_as):  # noqa: F811
    c = _client(world, client_as, bom=("read", "print"))
    url = f"/api/boms/{sample.btpr.id}/print"
    assert c.get(url, params={"levels": "2"}).status_code == 422
    assert c.get(url, params={"levels": "all", "qty": 0}).status_code == 422
    assert c.get(url, params={"levels": "all", "qty": 10 ** 10}).status_code == 422
    assert c.get(f"/api/boms/999999/print").status_code == 404


def test_export_one_bom_makes_excel_with_the_raw_material_and_logs_it(sample, fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, bom=("read", "export"))
    res = c.get(f"/api/boms/{sample.btpr.id}/export")
    assert res.status_code == 200 and "spreadsheetml" in res.headers["content-type"]
    assert f"dinh-muc-{sample.btpr.code}" in res.headers["content-disposition"]
    rows = _sheet(res)
    assert rows[0][2] == "Mã thành phần" and any(r[2] == "NLT9001" for r in rows[1:])
    log = fk_db.query(ExportLog).filter_by(entity="bom").one()
    assert log.row_count == 3 and sample.btpr.code in log.filter_summary and log.file_id == 0 and log.fmt == "xlsx"
    assert fk_db.query(AuditLog).filter_by(entity_id=sample.btpr.id, action="formula_view").count() == 1


def test_export_all_levels_includes_child_bom_rows(sample, world, client_as):  # noqa: F811
    c = _client(world, client_as, bom=("read", "export"))
    rows = _sheet(c.get(f"/api/boms/{sample.hh.id}/export", params={"levels": "all", "qty": 10}))
    assert {r[0] for r in rows[1:]} == {1, 2}


# ── Danh sách tên pháp lý ───────────────────────────────────────────────────────
def test_legal_names_export_needs_export_permission_and_follows_the_list_filter(fk_db, world, client_as):  # noqa: F811
    for i in range(3):
        add_record(fk_db, add_name(fk_db, f"Tên pháp lý giả 0{i + 1}").id, 1)
    assert client_as(world.actor("a1")).get("/api/legal-names/export").status_code == 403
    c = _client(world, client_as, legal_name=("read",))
    assert c.get("/api/legal-names/export").status_code == 403                                  # có read, thiếu export
    c = _client(world, client_as, legal_name=("read", "export"))
    full = _sheet(c.get("/api/legal-names/export"))
    assert len(full) == 4 and [r[1] for r in full[1:]] == sorted(r[1] for r in full[1:])
    one = _sheet(c.get("/api/legal-names/export", params={"q": "giả 02"}))
    assert len(one) == 2 and one[1][1] == "Tên pháp lý giả 02"
    list_names = [i["name"] for i in data(c.get("/api/legal-names", params={"q": "giả 02"}))["items"]]
    assert list_names == [one[1][1]]
    logs = fk_db.query(ExportLog).filter_by(entity="legal_name").order_by(ExportLog.id).all()
    assert [x.row_count for x in logs] == [3, 1] and "q=giả 02" in logs[1].filter_summary


def test_legal_names_export_over_five_thousand_rows_is_400(fk_db, world, client_as, monkeypatch):  # noqa: F811
    import app.core.export_xlsx as xl
    monkeypatch.setattr(xl, "MAX_ROWS", 2)
    add_name(fk_db, "Tên pháp lý giả 01"), add_name(fk_db, "Tên pháp lý giả 02"), add_name(fk_db, "Tên pháp lý giả 03")
    c = _client(world, client_as, legal_name=("read", "export"))
    assert c.get("/api/legal-names/export").status_code == 400
    assert fk_db.query(LegalName).count() == 3 and fk_db.query(ExportLog).filter_by(entity="legal_name").count() == 0
