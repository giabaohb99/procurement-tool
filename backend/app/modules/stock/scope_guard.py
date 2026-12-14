"""Cổng phạm vi của phiếu kho (bao-CR-810): một người có được làm `action` trên một phiếu cụ thể không.

Dùng chung cho đường API (ghi xong phải còn trong phạm vi, nút Xác nhận) và chuông (người lập tự xác nhận được thì không báo
ai). Hai nơi phải cùng một điều kiện: lệch nhau là chuông im trong khi nút Xác nhận chặn, phiếu nằm chờ không ai biết.
"""
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile
from app.core.scoping import get_scoped

from .model import StockDoc

ENTITY = "stock_doc"


#  bao-CR-810 cụm b lượt 3 (A1 chốt sau bản rà lượt 2): người chỉ có phạm vi *của mình* trên `stock_doc`:
#  - xem: phiếu mình lập hoặc phiếu có kho thuộc kho mình (điều kiện ở `warehouse_rules.keeper_scope_cond`);
#  - lập, sửa, xác nhận: phiếu phải có kho đi, kho nhận hoặc kho đến thật thuộc kho mình (C2 a; xác nhận = vai người kiểm);
#  - sửa, xóa, hủy: chỉ phiếu mình lập.
#  Luật nằm ở đây (lớp phân hệ Kho), không đổi lõi `core/scoping.apply_scope`.
WAREHOUSE_BOUND_ACTIONS = frozenset({"create", "write", "approve"})
CREATOR_ONLY_ACTIONS = frozenset({"write", "delete", "cancel"})
OUTSIDE_MY_WAREHOUSES = "Phiếu có kho không thuộc kho bạn được giao: chỉ lập, sửa, xác nhận phiếu ở kho mình"
NOT_MY_DOC = "Chỉ sửa, xóa, hủy được phiếu do chính bạn lập"


def _scopes(profile: dict, entity: str, action: str) -> set[str]:
    return {g["perms"][entity].get("scope", "all") for g in profile.get("grants", [])
            if g["perms"].get(entity, {}).get(action)}


def has_only_own_scope(profile: dict, action: str) -> bool:
    """Người này chỉ giữ `stock_doc.<action>` ở phạm vi tính như *của mình* (`OWN_LIKE_SCOPES`: không grant nào theo công ty,
    phòng hay tất cả)."""
    from app.modules.catalog.warehouse_rules import OWN_LIKE_SCOPES

    scopes = _scopes(profile, ENTITY, action)
    return bool(scopes) and scopes <= OWN_LIKE_SCOPES


def touches_my_warehouses(db: Session, doc_id: int, user_id: int) -> bool:
    """Phiếu có kho đi, kho nhận hoặc kho đến thật thuộc kho mình (cùng điều kiện SQL với phạm vi xem, không gồm vế người lập)."""
    from app.modules.catalog.warehouse_rules import keeper_scope_cond

    return db.query(StockDoc.id).filter(StockDoc.id == doc_id, keeper_scope_cond(StockDoc, user_id)).first() is not None


def doc_scope_error(db: Session, doc_id: int, user, action: str) -> str | None:
    """Câu báo vì sao người này không được làm `action` trên phiếu (None = được). Phiếu ngoài phạm vi xem: câu rỗng `""`."""
    profile = get_perm_profile(db, user)
    doc = get_scoped(db, StockDoc, ENTITY, doc_id, user, profile, action)
    if doc is None:
        return ""
    if not has_only_own_scope(profile, action):
        return None
    if action in CREATOR_ONLY_ACTIONS and doc.created_by != user.id:
        return NOT_MY_DOC
    if action in WAREHOUSE_BOUND_ACTIONS and not touches_my_warehouses(db, doc.id, user.id):
        return OUTSIDE_MY_WAREHOUSES
    return None


def is_doc_in_scope(db: Session, doc_id: int, user, action: str) -> bool:
    """Phiếu nằm trong phạm vi `action` của người này (luật ở đầu tệp). Không ghi, không cuộn giao dịch."""
    return doc_scope_error(db, doc_id, user, action) is None


def _evaluate(db: Session, cond, table, values: dict) -> bool:
    """Chạy một điều kiện phạm vi trên bảng `table` với các cột thay bằng hằng; điều kiện trỏ cột khác thì coi như không thuộc."""
    from sqlalchemy import Column, literal, select
    from sqlalchemy.sql import visitors

    unknown: list[str] = []

    def replace(element):
        if isinstance(element, Column) and element.table is table:
            if element.name in values:
                return literal(values[element.name])
            unknown.append(element.name)
            return literal(None)
        return None

    bound = visitors.replacement_traverse(cond, {}, replace)
    if unknown:
        return False
    return db.execute(select(literal(1)).where(bound)).first() is not None


def is_company_in_scope(db: Session, company_id: int, user, action: str) -> bool:
    """Công ty này nằm trong phạm vi `stock_doc.<action>` của người này (bao-CR-810: nút *Bỏ qua* phần chờ, ô chọn *Theo ĐMH*).

    Grant tính như *của mình*: công ty phải khớp một dòng gán thủ kho của người đó (dòng trống công ty khớp mọi công ty), cùng luật
    kho mình với `is_doc_in_scope`. Grant khác: thay cột công ty của phiếu bằng `company_id` trong điều kiện phạm vi của riêng các
    grant đó rồi hỏi máy chủ. Không ghi, không cuộn giao dịch.
    """
    from app.core.scoping import scope_condition
    from app.modules.catalog.model import WarehouseKeeper
    from app.modules.catalog.warehouse_rules import OWN_LIKE_SCOPES

    if not company_id:
        return False
    profile = get_perm_profile(db, user)
    grants = [g for g in profile.get("grants", []) if g["perms"].get(ENTITY, {}).get(action)]
    if not grants:
        return False
    own_like = [g for g in grants if g["perms"][ENTITY].get("scope", "all") in OWN_LIKE_SCOPES]
    if own_like and db.query(WarehouseKeeper.id).filter(
            WarehouseKeeper.user_id == user.id,
            (WarehouseKeeper.company_id.is_(None)) | (WarehouseKeeper.company_id == company_id)).first() is not None:
        return True
    others = [g for g in grants if g not in own_like]
    if not others:
        return False
    cond = scope_condition(StockDoc, ENTITY, user, {**profile, "grants": others}, action)
    if cond is None:
        return True
    return _evaluate(db, cond, StockDoc.__table__, {"company_id": company_id, "created_by": -1})


def stock_scope_allows(db: Session, user, company_id: int, warehouse_id: int) -> bool:
    """Một kho của một công ty nằm trong phạm vi đọc `stock` của người này (C2 b: đường lấy tồn sổ, xem trước phiếu)."""
    from app.core.scoping import scope_condition

    from .model import StockBalance

    cond = scope_condition(StockBalance, "stock", user, get_perm_profile(db, user), "read")
    return cond is None or _evaluate(db, cond, StockBalance.__table__, {"company_id": company_id, "warehouse_id": warehouse_id})
