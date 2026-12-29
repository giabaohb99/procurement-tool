"""Ai được thấy phần CÔNG THỨC của định mức (duoc-CR-927).

Hai khóa quyền: `bom` mở định mức và các dòng vật tư bao bì, chi phí; `bom_formula` mở thêm phần bán thành phẩm. Thiếu `bom_formula.read` thì:
  * bản định mức CỦA nguyên liệu, bán thành phẩm bị giấu cả bản (không có trong danh sách, mở thẳng là 403);
  * ở các bản còn lại, dòng ruột, nguyên liệu, phụ gia và dòng trỏ tới một mã bán thành phẩm không rời máy chủ;
  * lưu dòng thì các dòng đang giấu được giữ nguyên, người lưu không thêm hay sửa được chúng.
Mọi đường trả dòng định mức phải đi qua tệp này.
"""
import dataclasses
from typing import Iterable

from fastapi import HTTPException
from sqlalchemy import and_, exists, or_, select
from sqlalchemy.orm import Session, aliased

from app.core.auth import get_perm_profile, user_has_permission
from app.core.bom_codes import BomLineRole
from app.core.product_codes import ItemRole
from app.core.scoping import get_scoped
from app.modules.product.model import Product

from .common import NOT_FOUND
from .explode_types import ExplodeResult
from .model import Bom, BomLine

FORMULA_LINE_ROLES = frozenset({int(BomLineRole.INTERMEDIATE), int(BomLineRole.RAW_MATERIAL), int(BomLineRole.ADDITIVE)})
FORMULA_PRODUCT_ROLES = (int(ItemRole.MATERIAL), int(ItemRole.SEMI_FINISHED))
DENIED = "Bạn chưa được cấp quyền xem định mức bán thành phẩm"


def can_read_formula(db: Session, user) -> bool:
    """Phải có cả hai khóa: `bom_formula` một mình không mở được định mức."""
    return user_has_permission(db, user, "bom", "read") and user_has_permission(db, user, "bom_formula", "read")


def visible_bom_condition(db: Session, user):
    """Điều kiện trên `Bom` để bỏ các bản bị giấu cả bản; `None` khi người xem được hết."""
    if can_read_formula(db, user):
        return None
    return Bom.product_id.not_in(select(Product.id).where(Product.item_role.in_(FORMULA_PRODUCT_ROLES)))


def combine_bom_conditions(*conds):
    """Gộp điều kiện phạm vi và điều kiện giấu bản; `None` khi không có điều kiện nào."""
    kept = [c for c in conds if c is not None]
    return and_(*kept) if kept else None


def filter_visible_boms(db: Session, user, query):
    cond = visible_bom_condition(db, user)
    return query if cond is None else query.filter(cond)


def ensure_product_bom_allowed(db: Session, user, product_id: int) -> None:
    """403 khi định mức của mã này thuộc loại bị giấu cả bản với người gọi."""
    if can_read_formula(db, user):
        return
    if int(db.scalar(select(Product.item_role).where(Product.id == product_id)) or 0) in FORMULA_PRODUCT_ROLES:
        raise HTTPException(403, DENIED)


def ensure_bom_visible(db: Session, user, bom: Bom) -> Bom:
    ensure_product_bom_allowed(db, user, bom.product_id)
    return bom


def get_visible_bom(db: Session, user, bom_id: int, action: str) -> Bom:
    """Một bản theo phạm vi của người gọi: không thấy là 404, bản bị giấu cả bản là 403."""
    row = get_scoped(db, Bom, "bom", bom_id, user, get_perm_profile(db, user), action)
    if row is None:
        raise HTTPException(404, NOT_FOUND)
    return ensure_bom_visible(db, user, row)


def hidden_line_condition():
    """Điều kiện SQL của dòng công thức. Bí danh cho `Product` vì truy vấn ngoài thường đã nối bảng đó cho mã được làm ra."""
    comp = aliased(Product)
    return or_(BomLine.line_role.in_(FORMULA_LINE_ROLES),
               exists().where(comp.id == BomLine.component_id, comp.item_role == int(ItemRole.SEMI_FINISHED)))


def _semi_finished_ids(db: Session, product_ids: Iterable[int | None]) -> set[int]:
    ids = {int(i) for i in product_ids if i}
    if not ids:
        return set()
    return set(db.scalars(select(Product.id).where(Product.id.in_(ids), Product.item_role == int(ItemRole.SEMI_FINISHED))))


def split_formula_lines(db: Session, lines: list[BomLine]) -> tuple[list[BomLine], list[BomLine]]:
    """`(dòng được thấy, dòng công thức)`, giữ thứ tự."""
    semi = _semi_finished_ids(db, (ln.component_id for ln in lines))
    shown, hidden = [], []
    for ln in lines:
        (hidden if int(ln.line_role) in FORMULA_LINE_ROLES or ln.component_id in semi else shown).append(ln)
    return shown, hidden


def hidden_line_ids(db: Session, bom_id: int) -> set[int]:
    return set(db.scalars(select(BomLine.id).where(BomLine.bom_id == bom_id, hidden_line_condition())))


def check_submitted_lines(db: Session, items: list[dict], hidden: set[int]) -> None:
    """Người không xem được công thức thì không gửi được dòng công thức: dòng mới, dòng đang giấu, hay đổi dòng khác thành công thức."""
    semi = _semi_finished_ids(db, (i.get("component_id") for i in items))
    for item in items:
        if item.get("id") in hidden or int(item.get("line_role") or 0) in FORMULA_LINE_ROLES or item.get("component_id") in semi:
            raise HTTPException(403, "Bạn chưa được cấp quyền sửa phần bán thành phẩm của định mức")


def prune_exploded(db: Session, bom_id: int, result: ExplodeResult) -> ExplodeResult:
    """Bỏ dòng công thức và mọi tầng nằm dưới nó khỏi kết quả bung; cảnh báo nhắc tới mã đã bỏ cũng bỏ theo.

    `lines` xếp theo tầng tăng dần nên bản cha luôn được xét trước dòng con. Một bản con chỉ còn thấy khi có ít nhất một dòng ĐƯỢC THẤY dẫn tới nó.
    """
    roles = {r.id: int(r.item_role or 0) for r in db.execute(select(Product.id, Product.item_role).where(
        Product.id.in_({ln.component_id for ln in result.lines if ln.component_id})))}
    root = db.execute(select(Product.code).join(Bom, Bom.product_id == Product.id).where(Bom.id == bom_id)).scalar() or ""
    open_boms, shown_codes, keep = {bom_id}, {root}, []
    for i, ln in enumerate(result.lines):
        role = roles.get(ln.component_id, 0)
        if ln.parent_bom_id not in open_boms or FORMULA_LINE_ROLES & set(ln.line_roles) or role == int(ItemRole.SEMI_FINISHED):
            continue
        keep.append(i)
        shown_codes.add(ln.component_code or ln.component_text)
        if ln.child_bom_id and role not in FORMULA_PRODUCT_ROLES:
            open_boms.add(ln.child_bom_id)
    return dataclasses.replace(
        result, lines=[result.lines[i] for i in keep], net_qtys=[result.net_qtys[i] for i in keep],
        loss_pcts=[result.loss_pcts[i] for i in keep],
        warnings=[w for w in result.warnings if w.get("product_code") in shown_codes])
