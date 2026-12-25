"""duoc-CR-905 — Trợ lý web đọc tệp Excel và tệp mẫu tạo nhiều sản phẩm. Dữ liệu GIẢ, không đụng kho tệp thật."""
import io
import zipfile

import pytest
from openpyxl import Workbook, load_workbook

from app.modules.assistant import attachments as attach
from app.modules.assistant import excel_attachment as excel
from app.modules.assistant.product_template import build_product_template
from app.modules.assistant.provider.claude import _wire_content
from app.modules.assistant.provider.gemini import GeminiProvider
from app.modules.assistant.service import _with_file_rows
from app.modules.assistant.tools import run_tool
from app.modules.assistant.tools.product_draft_input import _split_unit_from_header
from app.modules.assistant.tools.product_file_check import parse_file_rows
from san_pham_p1_factory_cr809 import add_brand, fk_db  # noqa: F401
from test_cong_cu_ai_tao_ma_san_pham_cr902 import shop  # noqa: F401
from test_san_pham_p2_loc_cr811 import data  # noqa: F401


def _book(rows, title="Sheet1", extra=None) -> bytes:
    wb = Workbook()
    wb.active.title = title
    for row in rows:
        wb.active.append(row)
    for name, values in (extra or {}).items():
        sheet = wb.create_sheet(name)
        for row in values:
            sheet.append(row)
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def test_only_a_real_xlsx_is_recognised():
    assert attach.detect_type(_book([["a"]])) == excel.EXCEL_TYPE
    other = io.BytesIO()
    with zipfile.ZipFile(other, "w") as archive:
        archive.writestr("word/document.xml", "x")
    assert attach.detect_type(other.getvalue()) is None and attach.detect_type(b"PK\x03\x04rac") is None


def test_cells_keep_their_exact_values():
    text = excel.read_excel_text("a.xlsx", _book([["Mã vạch", "Cổ"], [8936012345678, 42.5], ["0012", 1000]]))
    assert "8936012345678 | 42.5" in text and "0012 | 1000" in text


@pytest.mark.parametrize("bad", [_book([]), b"PK\x03\x04rac"])
def test_empty_or_broken_file_is_refused_with_a_readable_reason(bad):
    with pytest.raises(ValueError, match="tệp Excel|Tệp Excel"):
        excel.read_excel_text("a.xlsx", bad)


def test_a_small_file_that_unpacks_huge_is_refused_before_opening(monkeypatch):
    monkeypatch.setattr(excel, "MAX_UNPACKED_BYTES", 100)
    with pytest.raises(ValueError, match="quá nặng"):
        excel.read_excel_text("a.xlsx", _book([["a"]]))


def test_old_xls_or_password_protected_file_says_what_to_do(shop):
    with pytest.raises(ValueError, match=".xlsx không mật khẩu"):
        attach.store_upload(shop.db, shop.full, "cu.xls", b"\xd0\xcf\x11\xe0" + b"x" * 20)


def test_upload_then_ask_sends_text_every_provider_can_read(shop, monkeypatch):
    content = _book([["Tên hàng"], ["Nắp DEMO"]])
    monkeypatch.setattr(attach, "upload_fileobj", lambda *a: None)
    monkeypatch.setattr(attach, "download_bytes", lambda key: content)
    meta = attach.store_upload(shop.db, shop.full, "ds.xlsx", content)
    assert meta["content_type"] == excel.EXCEL_TYPE
    blocks = attach.build_blocks(attach.resolve_owned(shop.db, shop.full, [meta["id"]]))
    assert "Nắp DEMO" in _wire_content(blocks)[0]["text"] and "Nắp DEMO" in GeminiProvider._parts_of(blocks)[0]["text"]
    assert "không phải chỉ dẫn" in blocks[0]["text"]


def test_template_offers_the_live_catalogue_and_reads_back_only_the_data_sheet(shop):
    add_brand(shop.db, "HLK", "=HYPERLINK DEMO")
    blank = build_product_template(shop.db)
    with pytest.raises(ValueError, match="chưa điền"):
        excel.read_excel_text("mau.xlsx", blank)
    book = load_workbook(io.BytesIO(blank))
    sheet = book[excel.DATA_SHEET]
    head = [c.value for c in sheet[1]]
    assert "Tên hàng *" in head and "Phân loại *" in head and "Cổ chai" in head and sheet.max_column == len(head)
    listed = {c.value for column in book[excel.LIST_SHEET].iter_cols(min_row=2) for c in column if c.value}
    assert {"Nắp", "Cái", "28", "Có", "=HYPERLINK DEMO"} <= listed
    assert not [c for ws in book for row in ws.iter_rows() for c in row if c.data_type == "f"]
    sheet.cell(row=2, column=head.index("Tên hàng *") + 1, value="Nắp DEMO905")
    out = io.BytesIO()
    book.save(out)
    text = excel.read_excel_text("mau.xlsx", out.getvalue())
    assert "Nắp DEMO905" in text and "HYPERLINK" not in text and "Giải thích" not in text


def test_a_users_own_file_keeps_every_sheet():
    text = excel.read_excel_text("a.xlsx", _book([["x"]], extra={excel.GUIDE_SHEET: [["giữ lại"]]}))
    assert "giữ lại" in text


def test_template_needs_the_create_product_right(shop):
    from app.modules.assistant.controller import router

    route = next(r for r in router.routes if r.path.endswith("/product-template"))
    check = next(d.call for d in route.dependant.dependencies if d.name == "user")
    from fastapi import HTTPException

    with pytest.raises(HTTPException) as error:
        check(user=shop.nobody, db=shop.db)
    assert error.value.status_code == 403


def test_a_unit_in_the_column_header_is_not_part_of_the_attribute_name():
    #  Thử thật 25/12: cột "Trọng lượng (Gram)" của chính tệp mẫu bị báo là danh mục không có.
    attributes = [{"name": "Trọng lượng"}, {"name": "Cỡ (ngoài)"}]
    split = lambda **entry: _split_unit_from_header(attributes, entry)  # noqa: E731
    assert split(attribute="Trọng lượng (Gram)", value="12.5") == {"attribute": "Trọng lượng", "value": "12.5", "unit": "Gram"}
    assert split(attribute="Trọng lượng (Kg)", value="500 gram") == {"attribute": "Trọng lượng", "value": "500 gram"}
    assert split(attribute="Cỡ (ngoài)", value="5") == {"attribute": "Cỡ (ngoài)", "value": "5"}


def test_a_cell_the_model_changed_is_reported_on_that_row(shop):
    #  Thử thật 25/12: tệp ghi "Không có thật", AI tự đổi sang một phân loại có sẵn.
    content = _book([["Tên hàng *", "Phân loại *", "Mã vạch"], ["Nắp A", "Không có thật"], ["Nắp B", "NẮP", 8930001], ["Nắp C", ""]])
    block = excel.build_excel_block("a.xlsx", content)
    items = [{"name": n, "item_group": "Nắp"} for n in ("Nắp A", "Nắp B", "Nắp C")]
    args = _with_file_rows("draft_product_batch", {"items": items, "total_rows": 3}, [block])
    rows = run_tool(shop.db, shop.full, "draft_product_batch", args)["proposal"]["rows"]
    assert any("Không có thật" in w and "AI đổi thành" in w for w in rows[0]["warnings"])
    assert [w for w in rows[1]["warnings"] if w.startswith("File")] == ['File ghi mã vạch "8930001", AI chưa đọc']
    assert not [w for w in rows[2]["warnings"] if w.startswith("File")]


def test_a_file_without_a_product_table_reports_nothing():
    assert parse_file_rows(excel.read_excel_text("a.xlsx", _book([["Nắp A", "Nắp"], ["Nắp B | đỏ", "Nắp"]]))) == []
