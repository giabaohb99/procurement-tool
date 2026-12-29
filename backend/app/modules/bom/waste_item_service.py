"""Các khoản hao hụt của một bản định mức: thêm, sửa, xóa, chép (duoc-CR-920, 924).

Sửa được ở bản nháp lẫn bản đang hiệu lực (dòng định mức không đổi); bản đã hết hiệu lực thì không.
"""
from collections.abc import Iterable, Iterator
from contextlib import contextmanager

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.row_locking import lock_row

from .common import NOT_FOUND
from .model import Bom
from .schema_waste import BomWasteItemAdd, BomWasteItemUpdate
from .waste_line_rules import (
    apply_line_changes, check_percent, describe_line, pick_line, read_line, reject_same_name, reject_too_many, split_known_names,
)
from .waste_model import BomWasteItem, WasteSet
from .waste_set_service import NOT_FOUND as SET_NOT_FOUND
from .waste_set_service import load_set_items
from .write_guard import bom_write_guard, safe_record

OWNER = "định mức"
MAX_LOG_LENGTH = 500


def _load_items(db: Session, bom_id: int) -> list[BomWasteItem]:
    return list(db.scalars(select(BomWasteItem).where(BomWasteItem.bom_id == bom_id).order_by(BomWasteItem.id)))


def _to_dict(item: BomWasteItem) -> dict:
    return {"id": item.id, "waste_set_id": item.waste_set_id, **read_line(item)}


def list_items(db: Session, bom_id: int) -> list[dict]:
    """Các khoản của một bản theo thứ tự thêm."""
    return [_to_dict(i) for i in _load_items(db, bom_id)]


@contextmanager
def _edit_items(db: Session, bom_id: int) -> Iterator[list[BomWasteItem]]:
    """Khóa bản, trả các khoản hiện có, xong thì commit."""
    with bom_write_guard(db):
        if lock_row(db, Bom, bom_id, NOT_FOUND).status == bc.BomStatus.RETIRED:
            raise HTTPException(400, "Bản đã hết hiệu lực, không sửa khoản hao hụt")
        yield _load_items(db, bom_id)
        db.commit()


def _log_change(db: Session, user_id: int, bom_id: int, message: str) -> None:
    safe_record(db, user_id, bom_id, "bom_change", message[:MAX_LOG_LENGTH])


def add_item(db: Session, bom_id: int, body: BomWasteItemAdd, user_id: int) -> dict:
    """Thêm một khoản vào bản."""
    with _edit_items(db, bom_id) as items:
        reject_same_name(items, body.name, OWNER)
        reject_too_many(len(items) + 1, OWNER)
        check_percent(body.basis, body.qty)
        if body.waste_set_id is not None and db.get(WasteSet, body.waste_set_id) is None:
            body.waste_set_id = None      # bộ bị xóa giữa lúc xóa khoản và Hoàn tác
        item = BomWasteItem(bom_id=bom_id, **body.model_dump(), created_by=user_id, updated_by=user_id)
        db.add(item)
    _log_change(db, user_id, bom_id, f"Thêm khoản hao hụt {describe_line(item)}")
    return _to_dict(item)


def update_item(db: Session, bom_id: int, item_id: int, body: BomWasteItemUpdate, user_id: int) -> dict:
    """Sửa một khoản; không đổi gì thì không ghi."""
    with _edit_items(db, bom_id) as items:
        item = pick_line(items, item_id, OWNER)
        change = apply_line_changes(items, item, body, OWNER, user_id)
    if change:
        _log_change(db, user_id, bom_id, f"Sửa khoản hao hụt {change}")
    return _to_dict(item)


def delete_item(db: Session, bom_id: int, item_id: int, user_id: int) -> None:
    """Xóa một khoản khỏi bản; bộ hao hụt và các bản khác không đổi."""
    with _edit_items(db, bom_id) as items:
        item = pick_line(items, item_id, OWNER)
        name = item.name
        db.delete(item)
    _log_change(db, user_id, bom_id, f"Xóa khoản hao hụt {name}")


def delete_items(db: Session, bom_id: int, item_ids: list[int], user_id: int) -> None:
    """Gỡ nhiều khoản một lúc (Hoàn tác lần chép). Khoản ai đó đã xóa trước thì bỏ qua."""
    with _edit_items(db, bom_id) as items:
        doomed = [i for i in items if i.id in item_ids]
        names = [i.name for i in doomed]
        for item in doomed:
            db.delete(item)
    if names:
        _log_change(db, user_id, bom_id, "Xóa khoản hao hụt " + ", ".join(names))


def _copy_lines(db: Session, source_id: int, target_id: int, user_id: int) -> list[BomWasteItem]:
    """Dòng mới cho bản đích từ mọi khoản của bản nguồn, vẫn nhớ khoản đến từ bộ nào."""
    return [BomWasteItem(bom_id=target_id, waste_set_id=i.waste_set_id, **read_line(i), created_by=user_id, updated_by=user_id)
            for i in _load_items(db, source_id)]


def _add_missing(db: Session, target_id: int, copies: Iterable[BomWasteItem], origin: str, user_id: int) -> dict:
    """Chép những khoản bản này chưa có tên; khoản đã có giữ nguyên. Trả khoản đã thêm và tên khoản bỏ qua."""
    with _edit_items(db, target_id) as items:
        added, skipped = split_known_names(items, copies)
        reject_too_many(len(items) + len(added), OWNER)
        db.add_all(added)
    if added:
        _log_change(db, user_id, target_id, f"Chép khoản hao hụt từ {origin}: " + ", ".join(i.name for i in added))
    return {"added": [_to_dict(i) for i in added], "skipped": skipped}


def copy_items_from_bom(db: Session, source: Bom, target_id: int, user_id: int) -> dict:
    """Chép khoản của bản khác."""
    return _add_missing(db, target_id, _copy_lines(db, source.id, target_id, user_id), source.code, user_id)


def copy_items_from_set(db: Session, set_id: int, target_id: int, user_id: int) -> dict:
    """Chép khoản của một bộ; sau đó sửa bộ không đổi bản này."""
    waste_set = db.get(WasteSet, set_id)
    if waste_set is None:
        raise HTTPException(404, SET_NOT_FOUND)
    copies = [BomWasteItem(bom_id=target_id, waste_set_id=set_id, **read_line(i), created_by=user_id, updated_by=user_id)
              for i in load_set_items(db, set_id)]
    return _add_missing(db, target_id, copies, f"bộ {waste_set.name}", user_id)


def copy_waste_items(db: Session, source_id: int, target_id: int, user_id: int) -> None:
    """Chép mọi khoản sang bản thay. Gọi trong giao dịch của `revise_bom`, không commit."""
    db.add_all(_copy_lines(db, source_id, target_id, user_id))
