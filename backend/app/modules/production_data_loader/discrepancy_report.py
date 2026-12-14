"""Báo cáo lệch `.xlsx` + tóm tắt `.md` ghi ra NGOÀI repo (duoc-CR-822, phase 02 mục 8, phase 03 mục 1).

Chống CSV / công thức injection: chuỗi bắt đầu bằng `=`, `+`, `-`, `@`, tab, xuống dòng được ghi thành KIỂU CHỮ (`data_type = "s"`). Trường không
in giá trị (công thức pháp lý, quy cách, nguyên liệu) để trống ở cột giá trị. Ghi bằng `write_only` để dòng lệch nhiều vẫn nhẹ bộ nhớ.
"""
import os
from collections import defaultdict

from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell

from .plan_model import LOAI, NO_PRINT_FIELDS, Disc, Plan
from .source_rows import SheetResult
from .summary_builder import Section, render_markdown

_DANGEROUS = ("=", "+", "-", "@", "\t", "\r", "\n")
_HEAD = ["loai", "muc", "vai", "dong", "khoa", "cot", "chi_tiet", "gia_tri_nguon", "xu_ly", "bo_phan_soat"]


def _strip_control(text: str) -> str:
    return "".join(ch for ch in text if ch in ("\t", "\n", "\r") or ord(ch) >= 32)


def safe_cell(ws, value):
    """Ô an toàn: chuỗi có đầu nguy hiểm ghi kiểu chữ; số giữ nguyên."""
    if isinstance(value, str):
        value = _strip_control(value)[:32000]
        cell = WriteOnlyCell(ws, value=value)
        if value.startswith(_DANGEROUS):
            cell.data_type = "s"
        return cell
    return value


def _row(ws, values: list) -> list:
    return [safe_cell(ws, v) for v in values]


def _disc_values(d: Disc) -> list:
    shown = "" if d.column in NO_PRINT_FIELDS else d.value
    return [d.loai, d.level, d.role, d.row_no, d.key, d.column, d.detail, shown, d.action, LOAI[d.loai][1]]


def write_report(path_xlsx: str, path_md: str, plan: Plan, sections: list[Section], results: dict[str, SheetResult]) -> None:
    wb = Workbook(write_only=True)
    ws = wb.create_sheet("tong-hop")
    for title, rows in sections:
        ws.append(_row(ws, [title]))
        for r in rows:
            ws.append(_row(ws, list(r)))
        ws.append([])
    cols = wb.create_sheet("cot")
    cols.append(_row(cols, ["vai", "truong", "cot_so"]))
    for role, res in results.items():
        for fname, idx in sorted(res.field_columns.items(), key=lambda kv: kv[1]):
            cols.append(_row(cols, [role, fname, idx + 1]))
    by_loai: dict[str, list[Disc]] = defaultdict(list)
    for d in plan.discs:
        by_loai[d.loai].append(d)
    for loai in sorted(by_loai):
        sheet = wb.create_sheet(loai)
        sheet.append(_row(sheet, _HEAD))
        for d in by_loai[loai]:
            sheet.append(_row(sheet, _disc_values(d)))
    old_umask = os.umask(0o077)        # cả hai tệp sinh ra đã là 0600, không có khoảng hở
    try:
        wb.save(path_xlsx)
        with open(path_md, "w", encoding="utf-8") as fh:
            fh.write(render_markdown(sections))
    finally:
        os.umask(old_umask)
    os.chmod(path_xlsx, 0o600)
    os.chmod(path_md, 0o600)
