"""Luật chung của một danh sách khoản hao hụt, dùng cho cả định mức lẫn bộ hao hụt (duoc-CR-924). `owner` là chữ trong câu lỗi."""
from collections.abc import Iterable, Sequence
from decimal import Decimal
from typing import TypeVar

from fastapi import HTTPException

from app.core.bom_codes import BOM_WASTE_BASIS_SET, BomWasteBasis

from .waste_model import WasteLineColumns
from .schema_waste import MAX_ITEMS, BomWasteItemUpdate

MAX_PERCENT = 100
LINE_FIELDS = ("name", "qty", "basis")
Line = TypeVar("Line", bound=WasteLineColumns)
Source = TypeVar("Source", bound=WasteLineColumns)


def normalize_name(name: str) -> str:
    """Khóa so tên: không kể hoa thường, dấu cách thừa."""
    return " ".join(name.split()).casefold()


def read_line(line: WasteLineColumns) -> dict:
    """Tên, số lượng, cách tính của một khoản."""
    return {field: getattr(line, field) for field in LINE_FIELDS}


def pick_line(lines: Iterable[Line], line_id: int, owner: str) -> Line:
    line = next((i for i in lines if i.id == line_id), None)
    if line is None:
        raise HTTPException(404, f"Khoản này không còn trong {owner}, tải lại trang")
    return line


def reject_same_name(lines: Iterable[Line], name: str, owner: str, own_id: int | None = None) -> None:
    if same := next((i.name for i in lines if i.id != own_id and normalize_name(i.name) == normalize_name(name)), None):
        raise HTTPException(400, f"{owner[:1].upper()}{owner[1:]} này đã có khoản {same}")


def reject_too_many(count: int, owner: str) -> None:
    if count > MAX_ITEMS:
        raise HTTPException(400, f"Mỗi {owner} tối đa {MAX_ITEMS} khoản")


def check_percent(basis: int, qty: Decimal) -> None:
    if basis == BomWasteBasis.PERCENT and qty > MAX_PERCENT:
        raise HTTPException(400, f"Phần trăm hao hụt phải từ 0 đến {MAX_PERCENT}, sửa số lượng rồi thử lại")


def _format_qty(value: Decimal) -> str:
    text = f"{Decimal(value):f}"
    return (text.rstrip("0").rstrip(".") if "." in text else text).replace(".", ",")


def describe_line(line: WasteLineColumns) -> str:
    """Một khoản thành chữ cho nhật ký: *Bể khi xếp (3, Mỗi thùng)*."""
    return f"{line.name} ({_format_qty(line.qty)}, {BOM_WASTE_BASIS_SET.label_of(str(line.basis))})"


def apply_line_changes(lines: Sequence[Line], line: Line, body: BomWasteItemUpdate, owner: str, user_id: int) -> str | None:
    """Ghi các trường thật sự đổi vào khoản. Trả câu cho nhật ký, không đổi gì thì `None`."""
    changes = {k: v for k, v in body.model_dump(exclude_none=True).items() if v != getattr(line, k)}
    if not changes:
        return None
    before = describe_line(line)
    if "name" in changes:
        reject_same_name(lines, changes["name"], owner, line.id)
    check_percent(changes.get("basis", line.basis), changes.get("qty", line.qty))
    for field, value in changes.items():
        setattr(line, field, value)
    line.updated_by = user_id
    return f"{before} thành {describe_line(line)}"


def split_known_names(lines: Iterable[Line], sources: Iterable[Source]) -> tuple[list[Source], list[str]]:
    """Các khoản nguồn mà danh sách chưa có, và tên những khoản bỏ qua vì đã có."""
    known = {normalize_name(i.name) for i in lines}
    missing: list[Source] = []
    skipped: list[str] = []
    for source in sources:
        if normalize_name(source.name) in known:
            skipped.append(source.name)
        else:
            missing.append(source)
    return missing, skipped
