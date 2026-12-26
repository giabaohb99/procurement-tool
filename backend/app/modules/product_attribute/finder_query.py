"""Đọc tham số của màn *Tra theo thuộc tính* (duoc-CR-915, B02): chuỗi JSON điều kiện và khóa xếp. Sai thì 422 tiếng Việt, không để 500."""
import json

from fastapi import HTTPException
from pydantic import ValidationError

from .attribute_filter_service import AttributeFilter

CONDITIONS_MAX_LENGTH = 4000     # chuỗi JSON trên đường dẫn
MAX_CONDITIONS = 15
SORT_ATTRIBUTE_PREFIX = "attr_"  # `attr_12` là xếp theo thuộc tính số 12


def _describe(err: ValidationError) -> str:
    """Câu của luật hình dạng đã là tiếng Việt; lỗi kiểu của pydantic là tiếng Anh nên thay bằng câu chung."""
    first = err.errors()[0]
    return str(first["ctx"]["error"]) if first["type"] == "value_error" and "ctx" in first else "không đúng định dạng"


def parse_conditions(raw: str) -> list[AttributeFilter]:
    """`[{attribute_id, kind, option_ids | min, max, unit_id | state}]`; chuỗi rỗng là không có điều kiện."""
    if not raw.strip():
        return []
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError):
        raise HTTPException(422, "Điều kiện thuộc tính không phải JSON hợp lệ") from None
    if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
        raise HTTPException(422, "Điều kiện thuộc tính phải là một danh sách")
    if len(data) > MAX_CONDITIONS:
        raise HTTPException(422, f"Tối đa {MAX_CONDITIONS} điều kiện thuộc tính một lượt")
    out: list[AttributeFilter] = []
    for index, item in enumerate(data, start=1):
        try:
            cond = AttributeFilter(**item)
        except (ValidationError, TypeError) as err:
            reason = _describe(err) if isinstance(err, ValidationError) else "không đúng định dạng"
            raise HTTPException(422, f"Điều kiện số {index}: {reason}") from None
        if cond.min is not None and cond.max is not None and cond.min > cond.max:
            raise HTTPException(422, f"Điều kiện số {index}: số từ lớn hơn số đến")
        out.append(cond)
    if len({c.attribute_id for c in out}) != len(out):
        raise HTTPException(422, "Mỗi thuộc tính chỉ được một điều kiện")
    return out


def parse_sort_attribute(sort_by: str, conditions: list[AttributeFilter]) -> int | None:
    """`None` là xếp theo mã; ngược lại là id thuộc tính SỐ đang có điều kiện (luật B02: chỉ nối bảng giá trị một lần)."""
    if sort_by in ("", "code"):
        return None
    numeric = {f"{SORT_ATTRIBUTE_PREFIX}{c.attribute_id}": c.attribute_id for c in conditions if c.kind == "num_between"}
    if sort_by not in numeric:
        raise HTTPException(422, "Chỉ xếp được theo mã hoặc theo một thuộc tính số đang lọc")
    return numeric[sort_by]
