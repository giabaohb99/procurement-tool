"""Dụng cụ dùng chung cho bài kiểm P7a (duoc-CR-822): dựng tệp .xlsx GIẢ và ảnh chụp DB giả. Mã, tên đều là dữ liệu giả sinh ra."""
from openpyxl import Workbook

from app.modules.production_data_loader.db_snapshot import DbSnapshot
from app.modules.production_data_loader.plan_model import Plan
from app.modules.production_data_loader.value_mapping import load_mapping

CATALOG_HEAD = ["STT", "Phân loại", "Mã VTBB", "Tên vật tư", "Đơn vị tính", "Dung tích", "Kích thước / Trọng lượng", "Cổ chai", "Màu sắc", "Chất liệu"]


def make_workbook(path, sheets: dict[str, list[list]], error_cells: tuple[tuple[str, int, int, str], ...] = ()):
    """Ghi sổ giả. `error_cells`: (sheet, dòng, cột, mã lỗi) ghi bằng kiểu ô lỗi thật `data_type = "e"`."""
    wb = Workbook()
    wb.remove(wb.active)
    for title, rows in sheets.items():
        ws = wb.create_sheet(title)
        for r in rows:
            ws.append(r)
    for sheet, row, col, code in error_cells:
        cell = wb[sheet].cell(row=row, column=col)
        cell.value = code
        cell.data_type = "e"
    wb.save(path)
    return str(path)


def bottle_sheet(rows: list[list]) -> list[list]:
    return [[None] * 10, CATALOG_HEAD, *rows]


def fake_db(**kw) -> DbSnapshot:
    db = DbSnapshot()
    db.units = {"cai": 1, "chai": 2, "ml": 3}
    db.groups = {"chai pet": 10, "nhan": 11}
    for k, v in kw.items():
        setattr(db, k, v)
    return db


def fake_attributes() -> dict:
    return {c: {"id": i, "data_type": 2, "options": set()} for i, c in enumerate(
        ("dung_tich", "trong_luong", "co_chai", "mau_sac", "chat_lieu", "dai", "rong", "cao", "dong_san_pham"), start=1)}


def mapping():
    return load_mapping(None)


def new_plan() -> Plan:
    return Plan()
