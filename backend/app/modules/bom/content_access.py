"""Ai được thấy và sửa phần nào của TỪNG bản định mức (duoc-CR-933, thay lớp *công thức* một khóa của duoc-CR-927).

Mỗi loại nội dung (`core/bom_content.py`) là một khóa quyền có phạm vi theo NGƯỜI LẬP bản: của tôi, của những người được chọn, tất cả. Nên cùng
một người có thể thấy đủ ở bản mình lập mà chỉ thấy vật tư bao bì ở bản của người khác. Luật:
  * không xem được loại gốc `bom` của một bản thì không thấy bản đó; bản CỦA mã nguyên liệu, bán thành phẩm cần thêm loại tương ứng;
  * dòng thuộc loại không xem được thì không rời máy chủ, và được giữ nguyên khi người đó lưu;
  * bản còn phần đang giấu thì không chép ra bản mới (bản chép là *của tôi*, chép được là đọc được) và không đổi sang hiệu lực được.
Mọi đường trả dòng định mức phải đi qua tệp này và `content_lines.py` (tách, bỏ, kiểm từng dòng).
"""
from dataclasses import dataclass
from typing import Iterable

from fastapi import HTTPException
from sqlalchemy import and_, case, exists, false, literal, not_, or_, select
from sqlalchemy.orm import Session, aliased
from sqlalchemy.sql.elements import False_

from app.core.auth import get_perm_profile
from app.core.bom_content import (ALL_CONTENT, BASE_ENTITY, BOM_CONTENT_TYPES, CONTENT_ENTITIES, EXTRA_TYPES, describe_content, list_product_entities)
from app.core.item_role_limit import list_allowed_item_roles
from app.core.scoping import get_scoped, scope_condition
from app.modules.product.model import Product

from .common import NOT_FOUND
from .model import Bom, BomLine

_LINE_ROLES = {t.entity: tuple(int(r) for r in t.line_roles) for t in BOM_CONTENT_TYPES}
_ITEM_ROLES = {t.entity: tuple(int(r) for r in t.item_roles) for t in BOM_CONTENT_TYPES}
_KNOWN_LINE_ROLES = tuple(r for roles in _LINE_ROLES.values() for r in roles)
_KNOWN_ITEM_ROLES = tuple(r for roles in _ITEM_ROLES.values() for r in roles)


@dataclass(frozen=True)
class BomView:
    """Phần xem được, sửa được của MỘT bản. `visible`: có mở được bản hay không."""

    visible: bool
    reads: frozenset[str]
    writes: frozenset[str]


FULL_VIEW = BomView(True, ALL_CONTENT, ALL_CONTENT)
CLOSED_VIEW = BomView(False, frozenset(), frozenset())


class BomAccess:
    """Quyền của một người trên nội dung định mức. `None` ở một điều kiện nghĩa là thấy của mọi người."""

    def __init__(self, reads: dict, writes: dict):
        base = reads[BASE_ENTITY]
        self._reads = {e: _and(base, reads[e]) for e in CONTENT_ENTITIES}
        self._writes = {e: _and(self._reads[e], writes[e]) for e in CONTENT_ENTITIES}

    @property
    def sees_all(self) -> bool:
        return all(c is None for c in self._reads.values())

    def holds(self, entity: str, action: str = "read") -> bool:
        """Có khóa này ở BẤT KỲ phạm vi nào không; từng bản thì hỏi `load_views`."""
        return not isinstance((self._reads if action == "read" else self._writes)[entity], False_)

    def holds_all(self) -> bool:
        return all(self.holds(e) for e in CONTENT_ENTITIES)

    def content_condition(self):
        """Bỏ các bản CỦA mã thuộc loại không xem được; `None` khi không phải bỏ gì. Không xét khóa gốc."""
        kept = [or_(Bom.product_id.not_in(select(Product.id).where(Product.item_role.in_(_ITEM_ROLES[t.entity]))), self._reads[t.entity])
                for t in EXTRA_TYPES if self._reads[t.entity] is not None]
        if kept:
            kept.append(or_(Bom.product_id.not_in(select(Product.id).where(Product.item_role.not_in(_KNOWN_ITEM_ROLES))), self._everything()))
        return and_(*kept) if kept else None

    def bom_condition(self):
        """Điều kiện trên `Bom`: các bản mở được; `None` khi mở được hết."""
        return _and(self._reads[BASE_ENTITY], self.content_condition())

    def filter_boms(self, query):
        cond = self.bom_condition()
        return query if cond is None else query.filter(cond)

    def hidden_line_condition(self):
        """Điều kiện của dòng đang giấu; `None` khi không giấu gì. Câu bên ngoài phải có cả `Bom` lẫn `BomLine`."""
        if self.sees_all:
            return None
        comp = aliased(Product)          # bí danh: câu ngoài thường đã nối `Product` cho mã được làm ra

        def points_to(cond):
            return exists().where(comp.id == BomLine.component_id, cond)

        parts = [and_(or_(BomLine.line_role.in_(_LINE_ROLES[e]), points_to(comp.item_role.in_(_ITEM_ROLES[e]))), not_(cond))
                 for e, cond in self._reads.items() if cond is not None and e != BASE_ENTITY]
        unknown = or_(BomLine.line_role.not_in(_KNOWN_LINE_ROLES), points_to(comp.item_role.not_in(_KNOWN_ITEM_ROLES)))
        parts.append(and_(unknown, not_(self._everything())))
        if self._reads[BASE_ENTITY] is not None:
            parts.append(not_(self._reads[BASE_ENTITY]))
        return or_(*parts)

    def shown_lines(self) -> list:
        """Mệnh đề để thêm vào `where(...)`: chỉ dòng được thấy."""
        hidden = self.hidden_line_condition()
        return [] if hidden is None else [not_(hidden)]

    def _everything(self):
        conds = [c for c in self._reads.values() if c is not None]
        return and_(*conds) if conds else literal(1) == 1

    def load_views(self, db: Session, bom_ids: Iterable[int | None]) -> dict[int, BomView]:
        """Phần xem được của từng bản, một truy vấn bất kể số bản; bản không có thì vắng mặt."""
        ids = {int(i) for i in bom_ids if i}
        if not ids:
            return {}
        if all(c is None for c in (*self._reads.values(), *self._writes.values())):
            return dict.fromkeys(ids, FULL_VIEW)

        def flag(cond):
            return literal(1) if cond is None else case((cond, 1), else_=0)

        flags = [flag(self._reads[e]) for e in CONTENT_ENTITIES] + [flag(self._writes[e]) for e in CONTENT_ENTITIES]
        rows = db.execute(select(Bom.id, Product.item_role, *flags).select_from(Bom).outerjoin(Product, Product.id == Bom.product_id)
                          .where(Bom.id.in_(ids)))
        out = {}
        for bom_id, item_role, *got in rows:
            n = len(CONTENT_ENTITIES)
            reads = frozenset(e for e, on in zip(CONTENT_ENTITIES, got[:n], strict=True) if on)
            writes = frozenset(e for e, on in zip(CONTENT_ENTITIES, got[n:], strict=True) if on)
            out[bom_id] = BomView(list_product_entities(item_role) <= reads, reads, writes)
        return out

    def load_view(self, db: Session, bom_id: int) -> BomView:
        return self.load_views(db, [bom_id]).get(bom_id, CLOSED_VIEW)


def _and(a, b):
    if a is None or isinstance(b, False_):
        return b
    if b is None or isinstance(a, False_):
        return a
    return and_(a, b)


#  Việc của máy (số theo ngày, kiểm dữ liệu): không theo quyền của ai.
FULL_ACCESS = BomAccess(dict.fromkeys(CONTENT_ENTITIES), dict.fromkeys(CONTENT_ENTITIES))


def combine_conditions(*conds):
    """Gộp các điều kiện; `None` khi không có điều kiện nào."""
    kept = [c for c in conds if c is not None]
    return and_(*kept) if kept else None


def resolve_access(db: Session, user) -> BomAccess:
    """Dựng quyền của người gọi từ hồ sơ quyền; không có người thì đóng hết."""
    if user is None:
        return BomAccess(dict.fromkeys(CONTENT_ENTITIES, false()), dict.fromkeys(CONTENT_ENTITIES, false()))
    profile = get_perm_profile(db, user)
    return BomAccess(*({e: scope_condition(Bom, e, user, profile, action) for e in CONTENT_ENTITIES} for action in ("read", "write")))


def load_user_view(db: Session, user, bom_id: int) -> BomView:
    """Phần người gọi xem được, sửa được của một bản."""
    return resolve_access(db, user).load_view(db, bom_id)


# ── Cả bản ──────────────────────────────────────────────────────────────────────
def deny_content(missing: frozenset[str], what: str = "xem"):
    """403 nêu tên phần còn thiếu quyền."""
    raise HTTPException(403, f"Bạn chưa được cấp quyền {what} phần {describe_content(missing)} của định mức")


def ensure_product_bom_allowed(db: Session, user, product_id: int, action: str = "read") -> None:
    """403 khi người gọi không có khóa của loại mã này, ở bất kỳ phạm vi nào."""
    access = resolve_access(db, user)
    item_role = db.scalar(select(Product.item_role).where(Product.id == product_id))
    needed = list_product_entities(item_role) - {BASE_ENTITY}
    missing = frozenset(e for e in needed if not access.holds(e, action))
    if missing:
        deny_content(missing, "xem" if action == "read" else "sửa")
    allowed = list_allowed_item_roles(get_perm_profile(db, user), BASE_ENTITY, "read")      # giới hạn loại hàng (duoc-CR-934)
    if allowed is not None and item_role is not None and int(item_role) not in allowed:
        raise HTTPException(404, "Không tìm thấy mã")


def ensure_bom_visible(db: Session, user, bom: Bom, *, write: bool = False) -> Bom:
    """403 khi bản là của mã thuộc loại không được xem (với `write`: không được sửa)."""
    view = resolve_access(db, user).load_view(db, bom.id)
    needed = list_product_entities(db.scalar(select(Product.item_role).where(Product.id == bom.product_id)))
    if needed - view.reads:
        deny_content(needed - view.reads)
    if write and needed - view.writes - {BASE_ENTITY}:
        deny_content(needed - view.writes - {BASE_ENTITY}, "sửa")
    return bom


def get_visible_bom(db: Session, user, bom_id: int, action: str) -> Bom:
    """Một bản theo phạm vi của người gọi: ngoài phạm vi là 404, loại không được xem là 403."""
    row = get_scoped(db, Bom, BASE_ENTITY, bom_id, user, get_perm_profile(db, user), action)
    if row is None:
        raise HTTPException(404, NOT_FOUND)
    return ensure_bom_visible(db, user, row, write=action in ("write", "delete"))
