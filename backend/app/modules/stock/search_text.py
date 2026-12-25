"""Ô tìm của phân hệ Kho (bao-CR-810, A1 chốt 25/12): chữ người dùng gõ khớp đúng từng ký tự, kể cả `%` và `_` (không coi là
ký tự đại diện của LIKE). Một hàm dùng chung cho mọi ô tìm *chứa chuỗi* của Kho."""
from sqlalchemy import or_

LIKE_ESCAPE = "\\"


def escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def contains(column, text: str):
    """Điều kiện `column` chứa `text` (theo collation của cột: MySQL không phân biệt hoa thường)."""
    return column.like(f"%{escape_like(text)}%", escape=LIKE_ESCAPE)


def contains_any(text: str, *columns):
    return or_(*(contains(column, text) for column in columns))
