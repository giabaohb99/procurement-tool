"""Nối phiếu khai mã mới vào bộ máy duyệt dùng chung (kế hoạch 261128 P2). Khuôn theo `leave/approval_bridge.py`.

Tạm chốt A1: mã HH do Thiết kế khai, Pháp lý chung và Điều phối VTBB duyệt, mỗi bước duyệt là một quyền riêng — tức là luồng
NHIỀU BƯỚC, khai ở màn Luồng phê duyệt cho entity `item_code_request` (rẽ nhánh theo `item_kind` / `code_type_code`).

**Chưa khai luồng, hoặc cờ bộ máy duyệt của entity này TẮT, thì vẫn chạy được:** phiếu vào Chờ duyệt với
`approval_instance_id = 0` và người có quyền `item_code_request.approve` duyệt một bước. Có phiên đang chạy thì đường duyệt
thẳng bị chặn (`block_legacy_path`), không thì nút duyệt một bước thành đường tắt đi vòng qua cả luồng.

Bốn kết cục đều có mặt: duyệt → Chờ mã MISA; từ chối → Đã hủy; trả lại → Trả lại; rút → Nháp. Mỗi kết cục ghi sổ vết.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.decision_codes import DecisionAction
from app.core.item_master_codes import ItemCodeRequestStatus as S
from app.modules.approval import entity_hooks, flow_service, instance_service
from app.modules.decision_log.service import record_decision

from .model import ItemCodeRequest

ENTITY = "item_code_request"


def entity_context(db: Session, obj: ItemCodeRequest) -> dict:
    """Bối cảnh rẽ nhánh và chọn người duyệt: chỉ những ô thật sự dùng để rẽ nhánh."""
    from app.modules.item_master.model import ItemCodeType

    ct = db.get(ItemCodeType, obj.code_type_id)
    return {"id": obj.id, "code_type_id": obj.code_type_id, "code_type_code": ct.code if ct else "",
            "item_kind": ct.item_kind if ct else 0, "reason_kind": obj.reason_kind,
            "company_id": obj.company_id, "department_id": obj.department_id,
            "employee_id": obj.requester_employee_id}


def is_enabled(db: Session) -> bool:
    return flow_service.is_enabled(db, ENTITY)


def running_instance(db: Session, request_id: int):
    return instance_service.running_instance(db, ENTITY, request_id)


def start_approval(db: Session, obj: ItemCodeRequest, user) -> int:
    """Trình phiếu vào bộ máy. Trả id phiên, hoặc 0 khi cờ tắt / không luồng nào áp (duyệt một bước)."""
    if not is_enabled(db):
        return 0
    instance = instance_service.start(
        db, ENTITY, obj.id, entity_context(db, obj), submitter_employee_id=obj.requester_employee_id or None,
        actor=obj.created_by, entity_code=obj.code, entity_title=f"Khai mã mới {obj.code} — {obj.name}")
    return instance.id if instance is not None else 0


def block_legacy_path(db: Session, obj: ItemCodeRequest) -> None:
    if running_instance(db, obj.id) is not None:
        raise HTTPException(400, "Phiếu đang chạy trong luồng phê duyệt nhiều bước. Duyệt ở màn Phê duyệt.")


def withdraw_running_approval(db: Session, obj: ItemCodeRequest, user, reason: str = "") -> None:
    instance = running_instance(db, obj.id)
    if instance is None:
        return
    from app.modules.approval import action_service

    note = (reason or "").strip()
    action_service.withdraw(db, instance, getattr(user, "employee_id", 0) or 0, user.id,
                            f"Hủy phiếu khai mã mới: {note}" if note else "Người khai hủy phiếu khai mã mới")


# ── Bốn kết cục ───────────────────────────────────────────────────────────────

def _get(db: Session, request_id: int) -> ItemCodeRequest | None:
    obj = db.get(ItemCodeRequest, request_id)
    return obj if obj is not None and not obj.is_deleted else None


def _actor(instance) -> int:
    return int(getattr(instance, "updated_by", 0) or 0)


def _note(instance, default: str) -> str:
    return (getattr(instance, "finish_reason", "") or default)[:500]


def _on_approved(db: Session, request_id: int, instance) -> None:
    from . import service

    obj = _get(db, request_id)
    if obj is None or obj.status != S.PENDING:
        return
    service.mark_approved(db, obj, _actor(instance))


def _on_rejected(db: Session, request_id: int, instance) -> None:
    from . import service

    obj = _get(db, request_id)
    if obj is None or obj.status != S.PENDING:
        return
    reason = _note(instance, "Bị từ chối trong luồng phê duyệt")
    record_decision(db, _actor(instance), ENTITY, obj.id, DecisionAction.REJECT, doc_code=obj.code, reason=reason)
    service.mark_cancelled(db, obj, _actor(instance), reason)


def _on_returned(db: Session, request_id: int, instance) -> None:
    from . import service

    obj = _get(db, request_id)
    if obj is None or obj.status != S.PENDING:
        return
    service.mark_returned(db, obj, _actor(instance), _note(instance, "Trả lại trong luồng phê duyệt"))


def _on_withdrawn(db: Session, request_id: int, instance) -> None:
    obj = _get(db, request_id)
    if obj is None or obj.status != S.PENDING:
        return
    obj.status = int(S.DRAFT)


entity_hooks.register(ENTITY, on_approved=_on_approved, on_rejected=_on_rejected, on_returned=_on_returned,
                      on_withdrawn=_on_withdrawn)


def can_read_request(db: Session, request_id: int, user) -> bool:
    """Người xem phiếu duyệt có đọc được phiếu khai mã này không: quyền đọc + phạm vi của chính phiếu."""
    from app.core.auth import get_perm_profile, user_has_permission
    from app.core.scoping import get_scoped

    if not user_has_permission(db, user, ENTITY, "read"):
        return False
    return get_scoped(db, ItemCodeRequest, ENTITY, request_id, user, get_perm_profile(db, user)) is not None


def _context_by_id(db: Session, request_id: int) -> dict:
    obj = _get(db, request_id)
    return entity_context(db, obj) if obj else {}


entity_hooks.register_reader(ENTITY, can_read_request)
entity_hooks.register_subject(ENTITY, _context_by_id)
