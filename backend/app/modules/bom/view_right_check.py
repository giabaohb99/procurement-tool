"""Kiểm LẠI quyền sau khi đã dựng dữ liệu định mức để trả, và báo khi lệch (duoc-CR-947).

Chốt chặn thật nằm ở `content_access.py`. Tệp này là mắt canh thứ hai: nếu một đường đọc quên gọi chốt hay chốt tính sai mà dữ liệu vẫn ra
tới người dùng, thì ghi dòng `formula_view_denied` (*Xem khi không có quyền*) và báo chuông cho quản trị. Hai lượt kiểm, thiếu ở lượt nào cũng tính:
  * khóa quyền đọc THẲNG từ bảng vai trò, không qua hồ sơ quyền đã nhớ sẵn hay hàm phạm vi nào;
  * phạm vi theo người lập và loại hàng, tính lại bằng `BomAccess` trên đúng các bản vừa trả.
Chỉ ghi và báo, KHÔNG chặn câu trả lời. Lỗi ở đây không làm hỏng việc đọc. Quyền bị cấp nhầm thì vẫn là có quyền nên không bị báo.
"""
import logging
from datetime import timedelta
from typing import Iterable

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.audit import record_many, resolve_actor
from app.core.bom_content import BASE_ENTITY, CONTENT_ENTITIES, describe_content, list_line_entities, list_product_entities
from app.core.logging_codes import AI_CHANNEL_LABELS, AI_CHANNEL_NONE
from app.core.logging_policy import ANOMALY_COOLDOWN_MINUTES
from app.core.request_context import current_ai_channel
from app.modules.product.model import Product

from .content_access import CLOSED_VIEW, resolve_access
from .model import Bom

log = logging.getLogger("app.bom")
ACTION_DENIED = "formula_view_denied"
DEDUP_MINUTES = 10
MAX_ROWS = 100
ALERT_LINK = "/production/product-logs?entity=bom&action=formula_view_denied"


def _load_held_entities(db: Session, user_id: int) -> frozenset[str]:
    """Các khóa định mức người này có quyền xem, đọc thẳng từ bảng vai trò."""
    from app.modules.role.model import Permission
    from app.modules.user.model import UserRole

    return frozenset(db.scalars(select(Permission.entity).join(UserRole, UserRole.role_id == Permission.role_id).where(
        UserRole.user_id == user_id, Permission.entity.in_(CONTENT_ENTITIES), Permission.can_read.is_(True))))


def find_denied_boms(db: Session, user_id: int, pairs: Iterable[tuple[int, int | None]]) -> dict[int, frozenset[str]]:
    """`{id bản: các loại nội dung đã trả mà người này không được xem}`. `line_role` là `None` khi chỉ trả đầu phiếu."""
    from app.modules.user.model import User

    roles: dict[int, set[int]] = {}
    for bom_id, line_role in pairs:
        shown = roles.setdefault(int(bom_id), set())
        if line_role is not None:
            shown.add(int(line_role))
    if not roles:
        return {}
    held = _load_held_entities(db, user_id)
    views = resolve_access(db, db.get(User, user_id)).load_views(db, roles)
    item_roles = db.execute(select(Bom.id, Product.item_role).outerjoin(Product, Product.id == Bom.product_id).where(Bom.id.in_(roles)))
    out = {}
    for bom_id, item_role in item_roles:
        needed = {BASE_ENTITY} | list_product_entities(item_role)
        for role in roles[bom_id]:
            needed |= list_line_entities(role, None)
        missing = needed - (held & views.get(bom_id, CLOSED_VIEW).reads)
        if missing:
            out[bom_id] = frozenset(missing)
    return out


def report_denied_views(db: Session, user_id: int, pairs: Iterable[tuple[int, int | None]], via: str) -> int:
    """Kiểm lại, ghi dấu và báo chuông. Trả số dòng đã ghi (0 khi đúng quyền, khi vừa ghi trong 10 phút, hoặc khi lỗi)."""
    if not user_id:
        return 0
    try:
        with db.begin_nested():
            denied = find_denied_boms(db, user_id, pairs)
            count = _write_denied(db, user_id, denied, via) if denied else 0
        if count:
            db.commit()
            log.warning("Người %s nhận dữ liệu định mức không có quyền xem (%s): %s", user_id, via, sorted(denied))
            _ring_admins(db, user_id, len(denied), via)
        return count
    except Exception:  # noqa: BLE001 — mắt canh hỏng không được làm hỏng việc đọc
        if not db.is_active:
            db.rollback()
        log.exception("Không kiểm lại được quyền xem định mức của người %s", user_id)
        return 0


def _write_denied(db: Session, user_id: int, denied: dict[int, frozenset[str]], via: str) -> int:
    from app.modules.audit.model import AuditLog

    channel = current_ai_channel()
    since = db.scalar(select(func.now())) - timedelta(minutes=DEDUP_MINUTES)
    seen = set(db.scalars(select(AuditLog.entity_id).where(
        AuditLog.entity == BASE_ENTITY, AuditLog.action == ACTION_DENIED, AuditLog.created_by == user_id,
        AuditLog.created_at >= since, AuditLog.ai_channel == channel, AuditLog.entity_id.in_(denied))))
    fresh = sorted(set(denied) - seen)[:MAX_ROWS]
    suffix = "" if channel == AI_CHANNEL_NONE else f", qua {AI_CHANNEL_LABELS.get(channel, 'AI')}"
    return record_many(db, user_id, BASE_ENTITY, fresh, "formula_view_denied",
                       lambda i: f"Xem phần {describe_content(denied[i])} khi không có quyền ({via}){suffix}")


def _ring_admins(db: Session, user_id: int, bom_count: int, via: str) -> None:
    """Một chuông cho mỗi người trong thời gian nguội; các bản sau đó vẫn có dòng nhật ký riêng."""
    from app.modules.system_log.anomaly import Anomaly, alert_recipients, already_alerted, db_now, raise_alert

    key = f"bom_denied:u:{user_id}"
    if already_alerted(db, key, db_now(db) - timedelta(minutes=ANOMALY_COOLDOWN_MINUTES)):
        return
    name = resolve_actor(db, user_id)
    raise_alert(db, Anomaly(
        kind="bom_denied", key=key, user_id=user_id, title=f"Cảnh báo: {name} xem định mức khi không có quyền",
        body=(f"{name} vừa nhận được dữ liệu của {bom_count} bản định mức mà tài khoản không được cấp quyền xem ({via}). "
              "Đây là dấu hiệu hệ thống để lọt, cần báo bộ phận kỹ thuật. Mở Nhật ký sản phẩm để xem từng bản."),
        link=ALERT_LINK), alert_recipients(db))
