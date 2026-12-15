"""P7a bộ đọc: chọn sheet, dò tiêu đề, nhận cột, ô lỗi công thức, tệp hỏng (duoc-CR-822). Chỉ dữ liệu giả."""
import pytest
from san_pham_p7_factory_cr822 import CATALOG_HEAD, bottle_sheet, make_workbook

from app.modules.production_data_loader.header_dictionary import ROLES
from app.modules.production_data_loader.sheet_reader import open_workbook, read_role
from app.modules.production_data_loader.source_rows import SourceError

ROW = [1, "Chai Pet", "CH001", "Chai giả", "Chai", "500ml", None, 24, "Trắng", "PET"]


def _read(tmp_path, sheets, role="bottle_catalog", **kw):
    wb = open_workbook(make_workbook(tmp_path / "a.xlsx", sheets, kw.pop("errors", ())))
    return read_role(wb, ROLES[role], **kw)


def test_reads_rows_without_max_row(tmp_path):
    res = _read(tmp_path, {"DM CHAI": bottle_sheet([ROW, ROW])})
    assert res.total_rows == 2 and res.header_row == 2
    assert res.rows[0].raw["code"] == "CH001" and res.rows[0].row_no == 3


def test_extra_inserted_column_is_found_by_name(tmp_path):
    head = CATALOG_HEAD[:3] + ["Cột chèn"] + CATALOG_HEAD[3:]
    row = ROW[:3] + ["x"] + ROW[3:]
    res = _read(tmp_path, {"DM CHAI": [[None] * 11, head, row]})
    assert res.rows[0].raw["name"] == "Chai giả"


def test_error_cell_is_missing_not_text(tmp_path):
    res = _read(tmp_path, {"DM CHAI": bottle_sheet([ROW])}, errors=(("DM CHAI", 3, 4, "#N/A"),))
    row = res.rows[0]
    assert "name" not in row.raw and row.errors["name"] == "#N/A"


def test_missing_required_column_stops(tmp_path):
    head = [h for h in CATALOG_HEAD if h != "Dung tích"]
    with pytest.raises(SourceError):
        _read(tmp_path, {"DM CHAI": [[None], head, ROW]})


def test_ambiguous_column_stops(tmp_path):
    head = CATALOG_HEAD + ["Mã VTBB"]
    with pytest.raises(SourceError, match="mơ hồ"):
        _read(tmp_path, {"DM CHAI": [[None], head, ROW]})


def test_two_similar_sheets_need_hint_or_choice(tmp_path):
    sheets = {"DM A": bottle_sheet([ROW]), "DM B": bottle_sheet([ROW])}
    with pytest.raises(SourceError, match="--sheet"):
        _read(tmp_path, sheets)
    res = _read(tmp_path, sheets, sheet_choice="dm b")
    assert res.sheet_name == "DM B"
    assert _read(tmp_path, sheets, hint_override={"bottle_catalog": "dm a"}).sheet_name == "DM A"


def test_legal_block_anchors_and_shifted_block_stops(tmp_path):
    top = [None] * 62
    sub = [None] * 62
    key = [None] * 62
    for name, col in (("Phân loại", 1), ("Tên pháp lý", 2), ("Công thức pháp lý", 3), ("NCC1", 38), ("NCC2", 40), ("NCC3", 42)):
        key[col] = name
    key[6], key[14], key[19], key[23], key[28], key[48], key[55] = ("ỦY QUYỀN", "GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH", "GIẤY CHƯNG NHẬN PHÙ HỢP QUY CHUẨN",
                                                                  "CÔNG BỐ HỢP QUY", "THÔNG BÁO TIẾP NHẬN HỢP QUY", "HỢP ĐỒNG NỘI BỘ", "Các thương hiệu đang sử dụng tên pháp lý")
    for col, txt in ((5, "Số"), (6, "Ngày hiệu lực"), (7, "Ngày hết hạn ủy quyền"), (8, "Bên cho thuê"), (9, "Bên nhận thuê tên"), (10, "Hình thức sở hữu"),
                     (13, "Số"), (14, "Ngày hiệu lực"), (15, "Ngày hết hạn"), (16, "Đơn vị"), (19, "Số"), (20, "Ngày đánh giá"), (21, "Đơn vị"),
                     (23, "Số"), (24, "Ngày công bố"), (25, "Đơn vị công bố"), (27, "Số"), (28, "Ngày hiệu lực"), (29, "Ngày hết hạn"), (30, "Đơn vị"),
                     (39, "Phân loại sở hữu"), (41, "Phân loại sở hữu"), (43, "Phân loại sở hữu")):
        sub[col] = txt
    data = [None] * 62
    data[2], data[5], data[13] = "Tên giả", "S-1", "R-1"
    sheets = {"PHÁP LÝ (TỪ 30.10.25)": [top, key, sub, data], "PHÁP LÝ (ngưng)": [top, key, sub, data]}
    res = _read(tmp_path, sheets, role="legal_records")
    assert res.sheet_name.endswith("30.10.25)")
    assert res.rows[0].raw["auth_no"] == "S-1" and res.rows[0].raw["reg_no"] == "R-1"
    sub[5] = "Ngày"        # dời khối: tiêu đề con không như mong đợi
    with pytest.raises(SourceError, match="đổi bố cục"):
        _read(tmp_path, {"PHÁP LÝ (TỪ 30.10.25)": [top, key, sub, data]}, role="legal_records")


@pytest.mark.parametrize("name,payload", [("a.xlsm", b"x"), ("a.xlsx", b"khong phai zip"), ("missing.xlsx", None)])
def test_bad_files_stop(tmp_path, name, payload):
    path = tmp_path / name
    if payload is not None:
        path.write_bytes(payload)
    with pytest.raises(SourceError):
        open_workbook(str(path))
