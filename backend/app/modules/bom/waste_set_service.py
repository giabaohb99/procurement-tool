"""Bộ hao hụt đặt sẵn: một bộ chứa nhiều khoản, chọn một bộ là chép đủ các khoản vào định mức (duoc-CR-924).

Sửa, xóa ở đây không đổi định mức nào.
"""
from collections import defaultdict
from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import HTTPException
from sqlalchemy import distinct, func, select
from sqlalchemy.orm import Query, Session

from app.core.audit import record
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.core.row_locking import lock_row

from .model import Bom
from .schema_waste import MAX_SETS, BomWasteItemUpdate, WasteSetCreate, WasteSetItemSave, WasteSetUpdate
from .waste_line_rules import (
    apply_line_changes, check_percent, describe_line, normalize_name, pick_line, read_line, reject_same_name, reject_too_many,
)
from .waste_model import BomWasteItem, WasteSet, WasteSetItem
from .write_guard import bom_write_guard

ENTITY = "waste_set"     # tên trong nhật ký thao tác; quyền gác bằng `bom`
NOT_FOUND = "Không tìm thấy bộ hao hụt"
DUPLICATED = "Đã có bộ hao hụt tên này"
OWNER = "bộ"
NAME_LENGTH = WasteSet.__table__.c.name.type.length


def load_set_items(db: Session, set_id: int) -> list[WasteSetItem]:
    """Các khoản của một bộ theo thứ tự trong bộ."""
    return list(db.scalars(select(WasteSetItem).where(WasteSetItem.set_id == set_id).order_by(WasteSetItem.line_no, WasteSetItem.id)))


def _to_dict(row: WasteSet) -> dict:
    return {field: getattr(row, field) for field in ("id", "name", "is_favorite", "note")}


def _item_to_dict(item: WasteSetItem) -> dict:
    return {"id": item.id, "line_no": item.line_no, **read_line(item)}


def _count_boms(db: Session, visible_boms: Query) -> dict[int, int]:
    """Số ĐỊNH MỨC (không phải số dòng) còn ít nhất một khoản chép từ từng bộ, trong phạm vi người xem."""
    rows = db.execute(select(BomWasteItem.waste_set_id, func.count(distinct(BomWasteItem.bom_id)))
                      .where(BomWasteItem.waste_set_id.isnot(None), BomWasteItem.bom_id.in_(visible_boms.with_entities(Bom.id)))
                      .group_by(BomWasteItem.waste_set_id))
    return dict(rows.tuples().all())


def list_sets(db: Session, visible_boms: Query) -> list[dict]:
    """Mọi bộ, bộ có sao lên đầu rồi theo tên, kèm tên các khoản và số định mức đang dùng. Luôn ba câu truy vấn.

    `visible_boms` là truy vấn định mức đã lọc phạm vi của người xem.
    """
    counts = _count_boms(db, visible_boms)
    names: dict[int, list[str]] = defaultdict(list)
    for set_id, name in db.execute(select(WasteSetItem.set_id, WasteSetItem.name).order_by(WasteSetItem.line_no, WasteSetItem.id)):
        names[set_id].append(name)
    rows = db.scalars(select(WasteSet).order_by(WasteSet.is_favorite.desc(), WasteSet.name, WasteSet.id))
    return [{**_to_dict(r), "item_names": names[r.id], "bom_count": counts.get(r.id, 0)} for r in rows]


def get_set(db: Session, set_id: int) -> dict:
    """Một bộ kèm đủ các khoản."""
    row = db.get(WasteSet, set_id)
    if row is None:
        raise HTTPException(404, NOT_FOUND)
    return {**_to_dict(row), "items": [_item_to_dict(i) for i in load_set_items(db, set_id)]}


def _load_names(db: Session, own_id: int | None = None) -> dict[str, str]:
    return {normalize_name(name): name for set_id, name in db.execute(select(WasteSet.id, WasteSet.name)) if set_id != own_id}


def _reject_same_set(db: Session, name: str, own_id: int | None = None) -> None:
    if same := _load_names(db, own_id).get(normalize_name(name)):
        raise HTTPException(400, f"{DUPLICATED}: {same}")


def _reject_full(db: Session) -> None:
    if db.scalar(select(func.count(WasteSet.id))) >= MAX_SETS:
        raise HTTPException(400, f"Đã đủ {MAX_SETS} bộ hao hụt")


@contextmanager
def _edit_set(db: Session, set_id: int) -> Iterator[WasteSet]:
    """Khóa bộ, xong thì commit."""
    with bom_write_guard(db):
        yield lock_row(db, WasteSet, set_id, NOT_FOUND)
        commit_or_conflict(db, DUPLICATED)


def create_set(db: Session, body: WasteSetCreate, user_id: int) -> dict:
    """Lập một bộ trống."""
    with bom_write_guard(db):
        _reject_same_set(db, body.name)
        _reject_full(db)
        row = WasteSet(**body.model_dump(), created_by=user_id, updated_by=user_id)
        db.add(row)
        commit_or_conflict(db, DUPLICATED)
    record(db, user_id, ENTITY, row.id, "create", f"Thêm bộ hao hụt {row.name}")
    return get_set(db, row.id)


def update_set(db: Session, set_id: int, body: WasteSetUpdate, user_id: int) -> dict:
    """Đổi tên, ghi chú, dấu sao; trường không gửi thì giữ nguyên."""
    with _edit_set(db, set_id) as row:
        if body.name is not None:
            _reject_same_set(db, body.name, set_id)
        for field, value in body.model_dump(exclude_none=True).items():
            setattr(row, field, value)
        row.updated_by = user_id
    record(db, user_id, ENTITY, set_id, "update", f"Sửa bộ hao hụt {row.name}")
    return get_set(db, set_id)


def delete_set(db: Session, set_id: int, user_id: int) -> None:
    """Xóa bộ kèm các khoản trong bộ; định mức đã chép từ bộ giữ nguyên."""
    with _edit_set(db, set_id) as row:
        name = row.name
        for item in load_set_items(db, set_id):
            db.delete(item)
        flush_or_conflict(db, NOT_FOUND)
        db.delete(row)
    record(db, user_id, ENTITY, set_id, "delete", f"Xóa bộ hao hụt {name}")


def _pick_copy_name(db: Session, name: str) -> str:
    """Tên bản sao chưa ai dùng: *(bản sao)*, *(bản sao 2)*..."""
    known = _load_names(db)
    suffixes = [" (bản sao)", *(f" (bản sao {n})" for n in range(2, MAX_SETS + 2))]
    candidates = (name[:NAME_LENGTH - len(suffix)] + suffix for suffix in suffixes)
    return next(c for c in candidates if normalize_name(c) not in known)


def duplicate_set(db: Session, set_id: int, user_id: int) -> dict:
    """Nhân bản một bộ kèm đủ các khoản; bản sao không có dấu sao."""
    with bom_write_guard(db):
        source = lock_row(db, WasteSet, set_id, NOT_FOUND)
        _reject_full(db)
        stamp = {"created_by": user_id, "updated_by": user_id}
        row = WasteSet(name=_pick_copy_name(db, source.name), note=source.note, **stamp)
        db.add(row)
        flush_or_conflict(db, DUPLICATED)
        db.add_all([WasteSetItem(set_id=row.id, line_no=i.line_no, **read_line(i), **stamp) for i in load_set_items(db, set_id)])
        commit_or_conflict(db, DUPLICATED)
    record(db, user_id, ENTITY, row.id, "create", f"Nhân bản bộ hao hụt {source.name} thành {row.name}")
    return get_set(db, row.id)


def add_set_item(db: Session, set_id: int, body: WasteSetItemSave, user_id: int) -> dict:
    """Thêm một khoản vào bộ, mặc định xuống cuối."""
    with _edit_set(db, set_id) as row:
        items = load_set_items(db, set_id)
        reject_same_name(items, body.name, OWNER)
        reject_too_many(len(items) + 1, OWNER)
        check_percent(body.basis, body.qty)
        line_no = body.line_no if body.line_no is not None else max((i.line_no for i in items), default=0) + 1
        item = WasteSetItem(set_id=set_id, line_no=line_no, **body.model_dump(exclude={"line_no"}), created_by=user_id, updated_by=user_id)
        db.add(item)
    record(db, user_id, ENTITY, set_id, "update", f"Bộ hao hụt {row.name}: thêm khoản {describe_line(item)}")
    return _item_to_dict(item)


def update_set_item(db: Session, set_id: int, item_id: int, body: BomWasteItemUpdate, user_id: int) -> dict:
    """Sửa một khoản của bộ; không đổi gì thì không ghi."""
    with _edit_set(db, set_id) as row:
        items = load_set_items(db, set_id)
        item = pick_line(items, item_id, OWNER)
        change = apply_line_changes(items, item, body, OWNER, user_id)
    if change:
        record(db, user_id, ENTITY, set_id, "update", f"Bộ hao hụt {row.name}: sửa khoản {change}")
    return _item_to_dict(item)


def delete_set_item(db: Session, set_id: int, item_id: int, user_id: int) -> None:
    """Xóa một khoản khỏi bộ."""
    with _edit_set(db, set_id) as row:
        item = pick_line(load_set_items(db, set_id), item_id, OWNER)
        name = item.name
        db.delete(item)
    record(db, user_id, ENTITY, set_id, "update", f"Bộ hao hụt {row.name}: xóa khoản {name}")
