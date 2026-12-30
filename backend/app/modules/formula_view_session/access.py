"""Ai xem được số liệu thời lượng của một bản (duoc-CR-818, quyết 6; rà cổng 2, C3).

Phải xem được đủ các loại nội dung của bản đó VÀ có `bom.approve`, và bản nằm trong phạm vi của hành động **`approve`** (không phải `read`): `apply_scope` lấy HỢP các
grant theo từng hành động, nên người có `approve` hẹp mà `read` rộng không được xem số của bản ngoài phạm vi duyệt. Một chỗ duy nhất cho
cả đường số liệu và ba khóa `view_*` trên lịch sử của bản.
"""
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, user_has_permission
from app.core.scoping import get_scoped
from app.core.bom_content import ALL_CONTENT
from app.modules.bom.content_access import load_user_view
from app.modules.bom.model import Bom


def can_view_stats(db: Session, user, bom_id: int) -> bool:
    return (user_has_permission(db, user, "bom", "approve") and load_user_view(db, user, bom_id).reads == ALL_CONTENT
            and get_scoped(db, Bom, "bom", bom_id, user, get_perm_profile(db, user), "approve") is not None)
