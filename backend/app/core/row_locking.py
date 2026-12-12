"""Đọc khóa dùng chung cho mọi câu đọc dẫn tới ghi (dời từ `legal_name/locking.py`, duoc-CR-814 quyết 5; gốc duoc-CR-812 B1).

Engine chạy REPEATABLE-READ và mỗi yêu cầu đã đọc người dùng, quyền ở bước xác thực TRƯỚC khi vào service, nên ảnh chụp đã lập.
`FOR UPDATE` khóa dòng nhưng một câu đọc THƯỜNG sau đó vẫn thấy ảnh cũ. Vì vậy mọi câu đọc để tính ghi (dòng cha, `MAX(...)`,
bộ dòng hiện có) là `select(...).with_for_update()`; `populate_existing` ép làm mới đối tượng đã nằm trong phiên.
`read=True` đổi thành khóa chia sẻ (`FOR SHARE`): dùng khi chỉ cần thấy bản mới nhất chứ không định sửa (kiểm vòng lặp).
"""
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session


def lock_row(db: Session, model, row_id: int, not_found: str):
    """Khóa và đọc MỘT dòng; không có thì 404 (trước khi đọc gì thêm)."""
    obj = db.execute(select(model).where(model.id == row_id).with_for_update()
                     .execution_options(populate_existing=True)).scalars().first()
    if obj is None:
        db.rollback()
        raise HTTPException(404, not_found)
    return obj


def lock_rows(db: Session, model, *conditions) -> list:
    """Khóa và đọc các dòng thỏa điều kiện (thứ tự theo id để hai luồng khóa cùng chiều)."""
    return list(db.execute(select(model).where(*conditions).order_by(model.id).with_for_update()
                           .execution_options(populate_existing=True)).scalars().all())
