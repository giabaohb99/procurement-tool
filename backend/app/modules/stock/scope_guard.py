"""Cổng phạm vi của phiếu kho (bao-CR-810): một người có được làm `action` trên một phiếu cụ thể không.

Dùng chung cho đường API (ghi xong phải còn trong phạm vi, nút Xác nhận) và chuông (người lập tự xác nhận được thì không báo
ai). Hai nơi phải cùng một điều kiện: lệch nhau là chuông im trong khi nút Xác nhận chặn, phiếu nằm chờ không ai biết.
"""
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile
from app.core.scoping import _own_companies, get_scoped   # công ty của chính người dùng, cùng luật bậc `company`

from .model import StockDoc

ENTITY = "stock_doc"


def has_only_own_scope(profile: dict, action: str) -> bool:
    """Người này chỉ giữ `stock_doc.<action>` ở phạm vi *phiếu do mình lập* (không có grant nào theo công ty hay tất cả)."""
    scopes = {g["perms"][ENTITY].get("scope", "all") for g in profile.get("grants", [])
              if g["perms"].get(ENTITY, {}).get(action)}
    return bool(scopes) and scopes <= {"own"}


def is_doc_in_scope(db: Session, doc_id: int, user, action: str) -> bool:
    """Phiếu nằm trong phạm vi `action` của người này.

    Phạm vi *người lập* tự đúng với mọi phiếu mình vừa lập, nên với người chỉ có phạm vi đó, công ty của phiếu phải là công ty
    của chính họ (công ty chính hoặc kiêm nhiệm). Không thì người đó lập và xác nhận được phiếu đổi tồn của công ty bất kỳ.
    Không ghi, không cuộn giao dịch.
    """
    profile = get_perm_profile(db, user)
    doc = get_scoped(db, StockDoc, ENTITY, doc_id, user, profile, action)
    if doc is None:
        return False
    return not (has_only_own_scope(profile, action) and doc.company_id not in _own_companies(profile))


def is_company_in_scope(db: Session, company_id: int, user, action: str) -> bool:
    """Công ty này nằm trong phạm vi `stock_doc.<action>` của người này (bao-CR-810: nút *Bỏ qua* phần chờ, ô chọn *Theo ĐMH*).

    Thay cột công ty của phiếu bằng `company_id` trong điều kiện phạm vi rồi hỏi máy chủ; vế *phiếu do mình lập* không tính (một
    phiếu chưa có), thay bằng luật như `is_doc_in_scope`: người giữ phạm vi đó thì công ty phải là công ty của chính họ. Điều kiện
    trỏ cột khác của phiếu thì coi như không thuộc phạm vi. Không ghi, không cuộn giao dịch.
    """
    from sqlalchemy import Column, literal, select
    from sqlalchemy.sql import visitors

    from app.core.scoping import scope_condition

    if not company_id:
        return False
    profile = get_perm_profile(db, user)
    grants = [g for g in profile.get("grants", []) if g["perms"].get(ENTITY, {}).get(action)]
    if not grants:
        return False
    if any(g["perms"][ENTITY].get("scope", "all") == "own" for g in grants) and company_id in _own_companies(profile):
        return True
    cond = scope_condition(StockDoc, ENTITY, user, profile, action)
    if cond is None:
        return True
    values = {"company_id": company_id, "created_by": -1}
    unknown: list[str] = []

    def replace(element):
        if isinstance(element, Column) and element.table is StockDoc.__table__:
            if element.name in values:
                return literal(values[element.name])
            unknown.append(element.name)
            return literal(None)
        return None

    bound = visitors.replacement_traverse(cond, {}, replace)
    if unknown:
        return False
    return db.execute(select(literal(1)).where(bound)).first() is not None
