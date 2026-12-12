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
