"""Dụng cụ chung của các service ghi định mức (duoc-CR-814): đọc khóa theo id, ép số, bộ (mã, nơi làm, mục đích, công ty)."""
from decimal import Decimal, InvalidOperation
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc

from .model import Bom

NOT_FOUND = "Không tìm thấy bản định mức"


def fresh_rows(db: Session, model, *conditions) -> list:
    """Đọc KHÓA CHIA SẺ các dòng thỏa điều kiện (thấy bản mới nhất, không sửa): dùng cho mọi tra cứu để quyết ghi."""
    return list(db.execute(select(model).where(*conditions).with_for_update(read=True)
                           .execution_options(populate_existing=True)).scalars().all())


def fresh_map(db: Session, model, ids) -> dict[int, Any]:
    """`{id: dòng}` của các id, một truy vấn (rỗng thì không truy vấn)."""
    ids = {int(i) for i in ids if i is not None}
    return {r.id: r for r in fresh_rows(db, model, model.id.in_(ids))} if ids else {}


def to_decimal(value: Any, field: str, *, low: Decimal | None = None, high: Decimal | None = None,
               places: int | None = None, strict_low: bool = False) -> Decimal | None:
    """Ép về `Decimal` hữu hạn, trong dải, đúng số chữ số lẻ; sai thì 400 nêu tên trường. None giữ None."""
    if value is None:
        return None
    if isinstance(value, bool):
        raise HTTPException(400, f"{field}: không phải số")
    try:
        num = Decimal(str(value))
    except InvalidOperation:
        raise HTTPException(400, f"{field}: không phải số") from None
    if not num.is_finite():
        raise HTTPException(400, f"{field}: không phải số hữu hạn")
    if low is not None and (num <= low if strict_low else num < low):
        raise HTTPException(400, f"{field}: phải {'lớn hơn' if strict_low else 'từ'} {low}")
    if high is not None and num > high:
        raise HTTPException(400, f"{field}: không được lớn hơn {high}")
    if places is not None and -num.as_tuple().exponent > places:
        raise HTTPException(400, f"{field}: tối đa {places} số lẻ")
    return num


def to_int(value: Any, field: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, Decimal, str)):
        raise HTTPException(400, f"{field}: không phải số nguyên")
    try:
        num = int(Decimal(str(value)))
        if Decimal(str(value)) != num:
            raise ValueError
    except (InvalidOperation, ValueError):
        raise HTTPException(400, f"{field}: không phải số nguyên") from None
    if not low <= num <= high:
        raise HTTPException(400, f"{field}: phải từ {low} đến {high}")
    return num


def same_set(bom: Bom):
    """Điều kiện SQL chọn các bản cùng bộ (mã, nơi làm, mục đích, công ty) với `bom`, không kể chính nó."""
    conds = [Bom.product_id == bom.product_id, Bom.purpose == bom.purpose, Bom.id != bom.id,
             Bom.processor_id.is_(None) if bom.processor_id is None else Bom.processor_id == bom.processor_id,
             Bom.company_id.is_(None) if bom.company_id is None else Bom.company_id == bom.company_id]
    return conds


def default_in_set(db: Session, bom: Bom) -> list[Bom]:
    """Bản đang mặc định của bộ (đọc khóa), không kể `bom`."""
    from app.core.row_locking import lock_rows
    return lock_rows(db, Bom, *same_set(bom), Bom.status == bc.BomStatus.ACTIVE, Bom.is_default.is_(True))


def lock_rows_exist(db: Session, model, *conditions) -> int:
    """Số dòng thỏa điều kiện, đọc khóa chia sẻ (để quyết có cho xóa hay không)."""
    return len(fresh_rows(db, model, *conditions))
