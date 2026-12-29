"""Lưu dòng định mức theo PHẦN CHÊNH (duoc-CR-814, phase-01 mục 3.3; luật 6, 10, 14, 16).

`save_lines(db, bom_id, lines, user_id)` nhận CẢ BỘ dòng (khuôn `PUT parties` của P3): phần tử có `id` thì sửa theo id (không xóa
rồi chèn lại: giữ nhật ký từng dòng), không `id` thì thêm, dòng hiện có mà vắng thì xóa (ORM, bộ theo dõi ghi từng dòng). Bản nháp,
chờ duyệt sửa tự do; bản đang hiệu lực chỉ sửa được khi không còn đơn sản xuất mở dùng tới nó (duoc-CR-921). Không có gì đổi thì
không ghi, không nhật ký.

Thứ tự: khóa tên -> đọc khóa dòng bản rồi các dòng hiện có -> kiểm -> ghi -> `flush_or_conflict` -> kiểm vòng lặp -> commit -> nhật ký
`bom_change` (số dòng thêm / sửa / bỏ, KHÔNG lượng, KHÔNG mã). Truy vấn tra cứu gom theo từng chiều rồi một câu `IN`, số truy vấn không
tăng theo số dòng. Cảnh báo (luật 15 đổi đơn vị, thiếu tỷ trọng...) tính lúc đọc ở đợt B, không chặn lưu.
"""
from dataclasses import dataclass

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.audit import resolve_actor
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.core.row_locking import lock_row, lock_rows
from app.modules.catalog.model import Unit
from app.modules.product.model import Product

from .common import NOT_FOUND, fresh_map
from .cycle_check import check_bom_graph
from .edit_rules import check_active_edit
from .formula_access import check_submitted_lines, hidden_line_ids
from .line_rules import MAX_LINES, VALUE_FIELDS, check_line, normalize_line
from .lines_signature import lines_signature, stale_message
from .model import Bom, BomLine
from .write_guard import bom_write_guard, safe_record


@dataclass
class LineChanges:
    added: int = 0
    updated: int = 0
    removed: int = 0

    @property
    def any(self) -> bool:
        return bool(self.added or self.updated or self.removed)


def _check_same_as_chains(db: Session, owner_product_id: int, same_as_ids: set[int]) -> None:
    """Luật 16 (đặt mới): mã đích không được có dòng cùng ruột; mã được làm ra không được đang là đích của dòng cùng ruột khác."""
    if not same_as_ids:
        return
    chained = db.execute(
        select(Bom.product_id).join(BomLine, BomLine.bom_id == Bom.id)
        .where(Bom.product_id.in_(same_as_ids), Bom.status.in_(bc.NOT_RETIRED), BomLine.line_role == bc.BomLineRole.INTERMEDIATE,
               BomLine.same_as_product_id.is_not(None)).limit(1).with_for_update(read=True)).first()
    if chained is not None:
        raise HTTPException(400, "Mã cùng ruột phải là mã gốc, không được trỏ thành chuỗi (mã đó đã trỏ sang một mã khác)")
    back = db.execute(select(BomLine.id).join(Bom, Bom.id == BomLine.bom_id)
                      .where(BomLine.same_as_product_id == owner_product_id, Bom.status.in_(bc.NOT_RETIRED))
                      .limit(1).with_for_update(read=True)).first()
    if back is not None:
        raise HTTPException(400, "Mã được làm ra đang là mã gốc của một mã khác (cùng ruột), không được trỏ sang mã khác")


def _apply(db: Session, bom: Bom, items: list[dict], existing: dict[int, BomLine], user_id: int,
           protected: set[int]) -> LineChanges:
    ids = [i.get("id") for i in items if i.get("id")]
    if len(ids) != len(set(ids)):
        raise HTTPException(400, "Có dòng trùng id")
    foreign = [i for i in ids if i not in existing]
    if foreign:
        raise HTTPException(400, "Có dòng không thuộc bản định mức này")
    parsed = [(item.get("id"), normalize_line({k: v for k, v in item.items() if k != "id"}, pos))
              for pos, item in enumerate(items, start=1)]
    prod_ids = {n["component_id"] for _, n in parsed} | {n["same_as_product_id"] for _, n in parsed}
    products = fresh_map(db, Product, prod_ids)
    boms = fresh_map(db, Bom, {n["component_bom_id"] for _, n in parsed})
    units = fresh_map(db, Unit, {n["unit_id"] for _, n in parsed})
    new_same_as: set[int] = set()
    changes = LineChanges()
    for pos, (line_id, new) in enumerate(parsed, start=1):
        old = existing.get(line_id) if line_id else None
        check_line(pos, old, new, products, boms, units, bom.product_id)
        if new["same_as_product_id"] and (old is None or old.same_as_product_id != new["same_as_product_id"]):
            new_same_as.add(new["same_as_product_id"])
        comp = products.get(new["component_id"]) if new["component_id"] else None
        if new["unit_id"] is None and comp is not None:
            new["unit_id"] = comp.stock_unit_id
        new["component_code"] = comp.code if comp else ""
        if old is None:
            db.add(BomLine(bom_id=bom.id, created_by=user_id, updated_by=user_id, **new))
            changes.added += 1
        elif any(getattr(old, f) != new[f] for f in (*VALUE_FIELDS, "component_code")):
            for f in (*VALUE_FIELDS, "component_code"):
                setattr(old, f, new[f])
            old.updated_by = user_id
            changes.updated += 1
    _check_same_as_chains(db, bom.product_id, new_same_as)
    kept = set(ids) | protected
    for line_id, line in existing.items():
        if line_id not in kept:
            db.delete(line)
            changes.removed += 1
    return changes


def _check_editable(db: Session, bom: Bom, items: list[dict], can_edit_active: bool) -> None:
    """Bản nháp, chờ duyệt: sửa được. Bản hiệu lực: cần quyền duyệt, không còn đơn sản xuất mở, và phải còn ít nhất một dòng."""
    if bom.status in (bc.BomStatus.DRAFT, bc.BomStatus.PENDING):
        return
    if bom.status != bc.BomStatus.ACTIVE:
        raise HTTPException(400, "Bản đã hết hiệu lực không sửa dòng; hãy lập bản thay từ bản đang hiệu lực")
    check_active_edit(db, bom, can_edit_active, "dòng")
    if not items:
        raise HTTPException(400, "Bản đang hiệu lực phải còn ít nhất một dòng")


def save_lines(db: Session, bom_id: int, items: list[dict], user_id: int, expected_signature: str | None = None,
               *, can_edit_active: bool = False, with_formula: bool = True) -> LineChanges:
    """Lưu cả bộ dòng của một bản. Trả số dòng thêm, sửa, bỏ.

    `can_edit_active`: người lưu có quyền duyệt định mức, tức được sửa thẳng bản đang hiệu lực (xem `_check_editable`).

    `with_formula = False`: người lưu không thấy dòng công thức, nên các dòng đó vắng trong `items` mà vẫn được giữ (duoc-CR-927).
    `expected_signature` có thì so với chữ ký các dòng hiện có SAU khi đã khóa (duoc-CR-824 BE-2); lệch là 409 nêu người sửa cuối.
    """
    if len(items) > MAX_LINES:
        raise HTTPException(400, f"Một bản định mức tối đa {MAX_LINES} dòng")
    with bom_write_guard(db):
        bom = lock_row(db, Bom, bom_id, NOT_FOUND)
        _check_editable(db, bom, items, can_edit_active)
        existing = {line.id: line for line in lock_rows(db, BomLine, BomLine.bom_id == bom.id)}
        if expected_signature and expected_signature != lines_signature(existing.values()):
            raise HTTPException(409, stale_message(resolve_actor(db, bom.updated_by) if bom.updated_by else "", bom.updated_at))
        protected: set[int] = set()
        if not with_formula:
            protected = hidden_line_ids(db, bom.id)
            check_submitted_lines(db, items, protected)
            if len(items) + len(protected) > MAX_LINES:
                raise HTTPException(400, f"Một bản định mức tối đa {MAX_LINES} dòng, kể cả dòng bán thành phẩm")
        changes = _apply(db, bom, items, existing, user_id, protected)
        if not changes.any:
            db.rollback()
            return changes
        bom.updated_by = user_id
        bom.updated_at = func.now()      # tường minh: `onupdate` không chạy khi người sửa cuối vẫn là người này (duoc-CR-824)
        flush_or_conflict(db, "Một mã trong định mức vừa bị xóa hoặc dòng bị trùng, tải lại rồi thử lại")
        check_bom_graph(db, bom.product_id)
        commit_or_conflict(db, "Một mã trong định mức vừa bị xóa hoặc dòng bị trùng, tải lại rồi thử lại")
    safe_record(db, user_id, bom_id, "bom_change",
                f"Thêm {changes.added}, sửa {changes.updated}, bỏ {changes.removed} dòng")
    return changes
