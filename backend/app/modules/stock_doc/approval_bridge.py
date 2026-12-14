"""Nối phiếu kho vào bộ máy duyệt dùng chung (chốt 01/12/2026: mọi phiếu kho qua Trưởng bộ phận duyệt). Khuôn theo
`vehicle_booking/approval_bridge.py` + `item_code_request/approval_bridge.py`.

Người lập chọn người duyệt trên phiếu (`approver_user_id`). Bối cảnh mang `picked_approver_employee_id` nên bước "Người có quyền
duyệt" của luồng giao cho đúng người đó (cộng người cùng quyền mà phạm vi phủ phiếu — `permission_approvers.resolve`).

**Chưa khai luồng, hoặc cờ bộ máy duyệt của `stock_doc` TẮT:** phiếu vào Chờ duyệt, người được chọn (hoặc người có quyền duyệt
mà phạm vi phủ phiếu) duyệt một bước ở trang phiếu. Có phiên đang chạy thì đường duyệt thẳng bị chặn (`block_legacy_path`).

Bốn kết cục: duyệt → Đã duyệt (chờ ghi sổ); từ chối → Đã hủy; trả lại → Trả lại; rút → Nháp. Mỗi kết cục ghi sổ vết.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.decision_codes import DecisionAction
from app.core.stock_codes import StockDocStatus as S
from app.modules.approval import entity_hooks, flow_service, instance_service

from .model import StockDoc

ENTITY = "stock_doc"


def entity_context(db: Session, doc: StockDoc) -> dict:
    from . import approver_picker

    picked = approver_picker.employee_of_user(db, doc.approver_user_id)
    return {"id": doc.id, "txn_type_id": doc.txn_type_id, "company_id": doc.company_id,
            "department_id": doc.department_id, "employee_id": doc.requester_employee_id,
            "requester_employee_id": doc.requester_employee_id, "picked_approver_employee_id": picked}


def is_enabled(db: Session) -> bool:
    return flow_service.is_enabled(db, ENTITY)


def running_instance(db: Session, doc_id: int):
    return instance_service.running_instance(db, ENTITY, doc_id)


def start_approval(db: Session, doc: StockDoc, user) -> int:
    """Trình phiếu vào bộ máy. Trả id phiên, hoặc 0 khi cờ tắt / không luồng nào áp (duyệt một bước)."""
    if not is_enabled(db):
        return 0
    instance = instance_service.start(
        db, ENTITY, doc.id, entity_context(db, doc),
        submitter_employee_id=getattr(user, "employee_id", 0) or doc.requester_employee_id or None,
        actor=user.id, entity_code=doc.code, entity_title=f"Phiếu kho {doc.code} — {doc.reason or ''}"[:255])
    return instance.id if instance is not None else 0


def block_legacy_path(db: Session, doc: StockDoc) -> None:
    if running_instance(db, doc.id) is not None:
        raise HTTPException(400, "Phiếu đang chạy trong luồng phê duyệt nhiều bước. Duyệt ở màn Phê duyệt.")


def withdraw_running_approval(db: Session, doc: StockDoc, user, reason: str = "") -> None:
    instance = running_instance(db, doc.id)
    if instance is None:
        return
    from app.modules.approval import action_service

    note = (reason or "").strip()
    action_service.withdraw(db, instance, getattr(user, "employee_id", 0) or 0, user.id,
                            f"Hủy phiếu kho: {note}" if note else "Người lập hủy phiếu kho")


# ── Bốn kết cục (bộ máy gọi ngược) ─────────────────────────────────────────────

def _get(db: Session, doc_id: int) -> StockDoc | None:
    obj = db.get(StockDoc, doc_id)
    return obj if obj is not None and not obj.is_deleted and obj.status == S.PENDING else None


def _actor(instance) -> int:
    return int(getattr(instance, "updated_by", 0) or 0)


def _note(instance, default: str) -> str:
    return (getattr(instance, "finish_reason", "") or default)[:500]


def _on_approved(db: Session, doc_id: int, instance) -> None:
    from . import service

    doc = _get(db, doc_id)
    if doc is not None:
        service.mark_approved(db, doc, _actor(instance))


def _on_rejected(db: Session, doc_id: int, instance) -> None:
    from . import service

    doc = _get(db, doc_id)
    if doc is not None:
        service.mark_cancelled(db, doc, _actor(instance), _note(instance, "Bị từ chối trong luồng phê duyệt"),
                               DecisionAction.REJECT)


def _on_returned(db: Session, doc_id: int, instance) -> None:
    from . import service

    doc = _get(db, doc_id)
    if doc is not None:
        service.mark_returned(db, doc, _actor(instance), _note(instance, "Trả lại trong luồng phê duyệt"))


def _on_withdrawn(db: Session, doc_id: int, instance) -> None:
    doc = _get(db, doc_id)
    if doc is not None:
        doc.status = int(S.DRAFT)


entity_hooks.register(ENTITY, on_approved=_on_approved, on_rejected=_on_rejected, on_returned=_on_returned,
                      on_withdrawn=_on_withdrawn)


def can_read_doc(db: Session, doc_id: int, user) -> bool:
    """Người xem phiếu duyệt đọc được phiếu kho không: quyền đọc + phạm vi, hoặc chính là người duyệt được chọn."""
    from app.core.auth import get_perm_profile, user_has_permission
    from app.core.scoping import get_scoped

    doc = db.get(StockDoc, doc_id)
    if doc is not None and doc.approver_user_id == user.id:
        return True
    if not user_has_permission(db, user, ENTITY, "read"):
        return False
    return get_scoped(db, StockDoc, ENTITY, doc_id, user, get_perm_profile(db, user)) is not None


def _context_by_id(db: Session, doc_id: int) -> dict:
    doc = db.get(StockDoc, doc_id)
    return entity_context(db, doc) if doc else {}


entity_hooks.register_reader(ENTITY, can_read_doc)
entity_hooks.register_subject(ENTITY, _context_by_id)
