"""Tách, bỏ và kiểm từng DÒNG định mức theo quyền trên loại nội dung (duoc-CR-933). Luật ở `content_access.py`."""
from dataclasses import replace
from typing import Iterable

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.bom_content import ALL_CONTENT, BASE_ENTITY, BOM_CONTENT_TYPES, describe_content, list_line_entities
from app.modules.product.model import Product

from .content_access import CLOSED_VIEW, BomAccess, BomView, deny_content, load_user_view
from .explode_types import ExplodeResult
from .line_rules import VALUE_FIELDS, normalize_line
from .model import Bom, BomLine


def load_item_roles(db: Session, product_ids: Iterable[int | None]) -> dict[int, int]:
    ids = {int(i) for i in product_ids if i}
    if not ids:
        return {}
    return {r.id: int(r.item_role or 0) for r in db.execute(select(Product.id, Product.item_role).where(Product.id.in_(ids)))}


def split_lines(db: Session, view: BomView, lines: list[BomLine]) -> tuple[list[BomLine], frozenset[str]]:
    """`(dòng được thấy theo thứ tự cũ, các loại đang giấu)`."""
    if view.reads == ALL_CONTENT:
        return lines, frozenset()
    roles = load_item_roles(db, (ln.component_id for ln in lines))
    shown, missing = [], set()
    for ln in lines:
        lack = list_line_entities(ln.line_role, roles.get(ln.component_id, 0)) - view.reads
        if lack:
            missing |= lack
        else:
            shown.append(ln)
    return shown, frozenset(missing)


def list_locked_fields(entities: frozenset[str]) -> set[str]:
    """Cột đầu phiếu thuộc loại không nằm trong `entities`."""
    return {f for t in BOM_CONTENT_TYPES if t.entity not in entities for f in t.header_fields}


def list_hidden_header(view: BomView, bom: Bom) -> frozenset[str]:
    """Các loại có cột đầu phiếu đang giấu mà bản này có điền."""
    return frozenset(t.entity for t in BOM_CONTENT_TYPES if t.entity not in view.reads and any(getattr(bom, f) is not None for f in t.header_fields))


def prune_exploded(db: Session, access: BomAccess, bom_id: int, result: ExplodeResult) -> ExplodeResult:
    """Bỏ dòng không được thấy và mọi tầng nằm dưới nó; cảnh báo nhắc tới mã đã bỏ cũng bỏ theo.

    `lines` xếp theo tầng tăng dần nên bản cha luôn được xét trước dòng con. Mỗi bản con xét quyền theo người lập của CHÍNH NÓ.
    """
    if access.sees_all:
        return result
    roles = load_item_roles(db, (ln.component_id for ln in result.lines))
    views = access.load_views(db, {bom_id, *(ln.parent_bom_id for ln in result.lines), *(ln.child_bom_id for ln in result.lines)})
    root = db.scalar(select(Product.code).join(Bom, Bom.product_id == Product.id).where(Bom.id == bom_id)) or ""
    open_boms, shown_codes, keep = {bom_id}, {root}, []
    for i, ln in enumerate(result.lines):
        reads = views.get(ln.parent_bom_id, CLOSED_VIEW).reads
        needed = frozenset().union(*(list_line_entities(r, roles.get(ln.component_id, 0)) for r in ln.line_roles or [0]))
        if ln.parent_bom_id not in open_boms or needed - reads:
            continue
        keep.append(i)
        shown_codes.add(ln.component_code or ln.component_text)
        if ln.child_bom_id and views.get(ln.child_bom_id, CLOSED_VIEW).visible:
            open_boms.add(ln.child_bom_id)
    return replace(result, lines=[result.lines[i] for i in keep], net_qtys=[result.net_qtys[i] for i in keep],
                   loss_pcts=[result.loss_pcts[i] for i in keep], warnings=[w for w in result.warnings if w.get("product_code") in shown_codes])


def ensure_nothing_hidden(db: Session, user, bom: Bom, doing: str) -> None:
    """403 khi bản còn phần người gọi không xem được. `doing` là việc đang làm, để ghép vào câu báo."""
    lines = list(db.scalars(select(BomLine).where(BomLine.bom_id == bom.id)))
    view = load_user_view(db, user, bom.id)
    missing = split_lines(db, view, lines)[1] | list_hidden_header(view, bom)
    if missing:
        raise HTTPException(403, f"Bản này còn phần {describe_content(missing)} bạn chưa được xem nên không {doing} được")


def protect_lines(db: Session, view: BomView, items: list[dict], existing: dict[int, BomLine]) -> tuple[set[int], set[int]]:
    """Kiểm bộ dòng người lưu gửi lên; trả `(id dòng đang giấu, id dòng chỉ xem)`. Dòng giấu phải giữ nguyên dù vắng mặt.

    Dòng đang giấu mà gửi lên, dòng mới hay dòng đổi thành loại không được sửa là 403. Dòng chỉ xem phải được gửi lại y nguyên (chỉ số thứ tự
    được đổi), bỏ đi cũng là 403: người lưu có thấy nó nên vắng mặt là muốn xóa.
    """
    roles = load_item_roles(db, [i.get("component_id") for i in items] + [ln.component_id for ln in existing.values()])
    needed = {i: list_line_entities(ln.line_role, roles.get(ln.component_id, 0)) for i, ln in existing.items()}
    hidden = {i for i, need in needed.items() if need - view.reads}
    locked = {i for i, need in needed.items() if i not in hidden and need - view.writes}
    sent = {item["id"] for item in items if item.get("id")}
    for pos, item in enumerate(items, start=1):
        line_id = item.get("id")
        if line_id in locked and _is_unchanged(existing[line_id], item, pos):
            continue
        lack = list_line_entities(item.get("line_role") or 0, roles.get(item.get("component_id"), 0)) - view.writes
        lack |= needed.get(line_id, frozenset()) - view.writes
        if lack:
            deny_content(lack - {BASE_ENTITY} or lack, "sửa")
    for line_id in locked - sent:
        deny_content(needed[line_id] - view.writes, "sửa")
    return hidden, locked


def _is_unchanged(old: BomLine, item: dict, pos: int) -> bool:
    new = normalize_line({k: v for k, v in item.items() if k != "id"}, pos)
    return all(getattr(old, f) == new[f] for f in VALUE_FIELDS if f != "line_no")
