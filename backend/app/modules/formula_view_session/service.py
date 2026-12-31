"""Mở phiên xem công thức (duoc-CR-818, phase-01 mục 5 *Mở*). Nhịp và đóng ở `beat_service.py`."""
import logging
from datetime import timedelta

from sqlalchemy import exists, func, select
from sqlalchemy.orm import Session

from app.core.bom_codes import FormulaViewEndReason
from app.core.request_context import current_ai_channel
from app.modules.audit.model import AuditLog
from app.modules.bom.formula_view_log import DEDUP_MINUTES, FORMULA_ROLES, log_formula_views
from app.modules.bom.model import BomLine

from . import clock
from .model import FormulaViewSession
from .rules import BEAT_SECONDS, IDLE_SECONDS, timing_enabled

log = logging.getLogger("app.formula_view_session")
VIA = "phiên xem"


def has_formula_lines(db: Session, bom_id: int) -> bool:
    """Bản có ít nhất một dòng công thức (bán thành phẩm, nguyên liệu, phụ gia) không. Bản chỉ có bao bì thì không đo."""
    return bool(db.scalar(select(exists().where(BomLine.bom_id == bom_id, BomLine.line_role.in_(FORMULA_ROLES)))))


def _latest_view_audit_id(db: Session, user_id: int, bom_id: int, now) -> int | None:
    """Id dòng `formula_view` mới nhất của (người, bản, kênh) trong cửa sổ chống lặp (duoc-CR-821: lọc kênh để phiên web không
    gắn nhầm dòng do AI ghi); kèm `created_at >=` để tỉa phân vùng của nhật ký."""
    return db.scalar(
        select(func.max(AuditLog.id)).where(
            AuditLog.entity == "bom", AuditLog.entity_id == bom_id, AuditLog.action == "formula_view",
            AuditLog.created_by == user_id, AuditLog.ai_channel == current_ai_channel(),
            AuditLog.created_at >= now - timedelta(minutes=DEDUP_MINUTES)))


def open_session(db: Session, user_id: int, bom_id: int, login_session_id: int | None) -> dict:
    """Mở một phiên. Người gọi đã kiểm `bom.read` + phạm vi và bản tồn tại.

    Trả `{session_id, beat_seconds, idle_seconds}`; `session_id = None` khi công tắc tắt hoặc bản không có dòng công thức.
    Gọi lại `log_formula_views` (chống lặp 10 phút sẵn) để mọi phiên có dòng *Xem công thức* gánh, kể cả lần mở từ bộ đệm giao diện
    (không gọi GET). Lỗi ở bước ghi dấu hay tìm dòng không chặn việc mở: `view_audit_id` để trống."""
    out = {"session_id": None, "beat_seconds": BEAT_SECONDS, "idle_seconds": IDLE_SECONDS}
    if not timing_enabled() or not has_formula_lines(db, bom_id):
        return out
    audit_id = None
    try:
        log_formula_views(db, user_id, [bom_id], VIA)       # tự commit, nuốt lỗi
        audit_id = _latest_view_audit_id(db, user_id, bom_id, clock.db_now(db))
    except Exception:  # noqa: BLE001 — dấu vết hỏng không được chặn phép đo
        db.rollback()
        log.exception("Không gắn được dòng Xem công thức cho phiên (người %s, bản %s)", user_id, bom_id)
    now = clock.db_now(db)
    row = FormulaViewSession(user_id=user_id, bom_id=bom_id, view_audit_id=audit_id, login_session_id=login_session_id,
                             started_at=now, last_beat_at=now, active_ms=0, visible_ms=0, beat_count=0,
                             end_reason=int(FormulaViewEndReason.OPEN))
    db.add(row)
    db.commit()
    out["session_id"] = row.id
    return out
