"""Ai được thấy nơi gia công trong hồ sơ pháp lý (duoc-CR-939).

Cụm Pháp lý mở cho nhiều người hơn trang *Nơi gia công được phép*, nên thiếu `allowed_processor.read` thì phần nơi gia công của hồ sơ và giấy
tờ bị bỏ ở máy chủ. Người có `legal_name.write` luôn thấy: lưu phạm vi là gửi lại CẢ bộ, che thì lưu một lần là mất dòng.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.auth import user_has_permission

HIDDEN_TEXT = "Nơi gia công: (không đủ quyền xem)"


def can_see_processors(db: Session, user) -> bool:
    return user_has_permission(db, user, "allowed_processor", "read") or user_has_permission(db, user, "legal_name", "write")


def ensure_processor_filter_allowed(db: Session, user, processor_id: int | None) -> None:
    """Lọc theo nơi gia công cũng cho biết nơi đó làm tên nào, nên thiếu quyền thì 403 thay vì trả kết quả."""
    if processor_id is not None and not can_see_processors(db, user):
        raise HTTPException(403, "Không có quyền lọc theo nơi gia công")


def hide_processors(records: list[dict]) -> list[dict]:
    """Bỏ nơi gia công khỏi các hồ sơ đã dựng JSON. `processors_hidden` cho màn hình biết hồ sơ có giới hạn nơi làm mà không nói là nơi nào."""
    for record in records:
        kept = [s for s in record["scopes"] if not s["supplier_id"]]
        record["processors_hidden"] = len(kept) < len(record["scopes"])
        record["scopes"] = kept
        for document in record.get("documents", ()):
            document["supplier_id"], document["supplier_name"] = None, ""
    return records


def hide_processors_for(db: Session, user, records: list[dict]) -> None:
    if not can_see_processors(db, user):
        hide_processors(records)
