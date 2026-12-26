"""Nối Yêu cầu sản xuất vào Luồng phê duyệt dùng chung (luồng một bước, chế độ cũ; hop-dong-api.md mục 5.6).

Chưa khai luồng (hoặc bộ máy tắt cho loại chứng từ này) thì gửi duyệt không chặn lưu: yêu cầu ở lại nháp, trả cảnh báo
`no_flow` để người dùng biết nhờ quản trị khai luồng. Mẫu: `seal_request/approval_bridge.py`.
"""
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.production_codes import ProductionRequestStatus
from app.modules.approval import entity_hooks, flow_service, instance_service

from .model import ProductionRequest
from .recompute import recompute_requests

ENTITY = "production_request"


def entity_context(req: ProductionRequest) -> dict:
    """Bối cảnh cho điều kiện rẽ nhánh và chọn người duyệt. `requester_id` là id NHÂN SỰ như bộ máy cần."""
    return {
        "id": req.id,
        "company_id": req.company_id,
        "department_id": req.department_id or 0,
        "requester_id": req.requester_id or 0,
        "requester_employee_id": req.requester_id or 0,
        "brand_id": req.brand_id or 0,
    }


def running_instance(db: Session, req_id: int):
    return instance_service.running_instance(db, ENTITY, req_id)


def submit_for_approval(db: Session, req: ProductionRequest, actor: int) -> bool:
    """Mở phiên duyệt. `False` khi chưa khai luồng hoặc bộ máy tắt: nơi gọi giữ nháp và trả cảnh báo."""
    if not flow_service.is_enabled(db, ENTITY):
        return False
    instance = instance_service.start(
        db, ENTITY, req.id, entity_context(req),
        submitter_employee_id=req.requester_id or None, actor=actor,
        entity_code=req.code or "", entity_title=req.note or "")
    return instance is not None


def withdraw_if_running(db: Session, req: ProductionRequest, actor: int, reason: str) -> None:
    """Hủy yêu cầu đang chờ duyệt thì rút luôn phiên duyệt (người duyệt khỏi phải xử lý tờ đã hủy)."""
    from app.modules.approval.action_service import _cancel_pending_tasks
    from app.modules.approval.instance_model import INSTANCE_WITHDRAWN

    instance = running_instance(db, req.id)
    if instance is None:
        return
    _cancel_pending_tasks(db, instance, None, actor)
    instance.status = INSTANCE_WITHDRAWN
    instance.finished_at = datetime.utcnow()
    instance.finish_reason = reason
    instance.updated_by = actor


def _load(db: Session, req_id: int) -> ProductionRequest | None:
    req = db.get(ProductionRequest, req_id)
    return None if req is None or req.is_deleted else req


def _on_approved(db: Session, req_id: int, instance) -> None:
    """Đủ duyệt: sang *Đã duyệt, chờ lên đơn*, các dòng mở ra ở thẻ Chờ lên đơn."""
    from app.core.audit import record

    req = _load(db, req_id)
    if req is None:
        return
    req.status = int(ProductionRequestStatus.APPROVED)
    req.approved_at = datetime.utcnow()
    req.decision_reason = ""
    req.updated_by = instance.updated_by or 0
    recompute_requests(db, [req.id])
    db.commit()
    record(db, instance.updated_by or 0, ENTITY, req_id, "approve", "Yêu cầu đã được duyệt")


def _back_to_requester(db: Session, req_id: int, instance, default: str) -> str | None:
    """Trả về người lập (trả lại hoặc từ chối). Trả lý do để ghi nhật ký, `None` khi không có yêu cầu."""
    req = _load(db, req_id)
    if req is None:
        return None
    reason = (instance.finish_reason or "").strip() or default
    req.status = int(ProductionRequestStatus.RETURNED)
    req.decision_reason = reason[:500]
    req.updated_by = instance.updated_by or 0
    db.commit()
    return reason


def _on_returned(db: Session, req_id: int, instance) -> None:
    from app.core.audit import record

    reason = _back_to_requester(db, req_id, instance, "Bị trả lại")
    if reason is not None:
        record(db, instance.updated_by or 0, ENTITY, req_id, "return", reason)


def _on_rejected(db: Session, req_id: int, instance) -> None:
    """Yêu cầu không có trạng thái *từ chối* riêng: từ chối là trả lại kèm lý do, người lập sửa hoặc hủy."""
    from app.core.audit import record

    reason = _back_to_requester(db, req_id, instance, "Bị từ chối")
    if reason is not None:
        record(db, instance.updated_by or 0, ENTITY, req_id, "reject", reason)


def _on_withdrawn(db: Session, req_id: int, instance) -> None:
    from app.core.audit import record

    req = _load(db, req_id)
    if req is None or req.status != ProductionRequestStatus.PENDING:
        return
    req.status = int(ProductionRequestStatus.DRAFT)
    req.updated_by = instance.updated_by or 0
    db.commit()
    record(db, instance.updated_by or 0, ENTITY, req_id, "update",
           (instance.finish_reason or "").strip() or "Người lập rút lại")


entity_hooks.register(ENTITY, on_approved=_on_approved, on_rejected=_on_rejected, on_returned=_on_returned,
                      on_withdrawn=_on_withdrawn)


def _context_by_id(db: Session, req_id: int) -> dict:
    req = db.get(ProductionRequest, req_id)
    return entity_context(req) if req else {}


entity_hooks.register_subject(ENTITY, _context_by_id)


def request_for_approver(db: Session, req_id: int, user) -> ProductionRequest | None:
    """Yêu cầu mà người này đang phải duyệt (đường lùi chỉ đọc của trang chi tiết, như Duyệt dấu)."""
    from app.modules.approval.pending_reader import is_pending_approver

    req = _load(db, req_id)
    return req if req is not None and is_pending_approver(db, ENTITY, req_id, user) else None


def _can_read_request(db: Session, req_id: int, user) -> bool:
    from app.core.auth import get_perm_profile
    from app.core.scoping import get_scoped

    if get_scoped(db, ProductionRequest, ENTITY, req_id, user, get_perm_profile(db, user)) is not None:
        return True
    return request_for_approver(db, req_id, user) is not None


entity_hooks.register_reader(ENTITY, _can_read_request)
