"""Nối Đơn hàng sản xuất vào Luồng phê duyệt dùng chung (hop-dong-api.md mục 6.5, 8; plan mục 6.2).

Lát c phần một: mở phiên, ghi tình trạng duyệt của đơn khi phiên đủ duyệt, trả lại, từ chối, rút. Phần nhánh chạy cùng lúc (số
nhánh đã duyệt `approval_done / approval_total`, khóa phần bộ phận ghi theo nhánh, giữ kết quả khi gửi lại) nối vào hook nhánh của
bộ máy khi bản G1 lên erp-v2.

Chưa khai luồng thì gửi duyệt không chặn: đơn ở lại *chưa gửi duyệt*, trả cảnh báo `no_flow` như Yêu cầu sản xuất.
"""
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.production_codes import ProductionApprovalState
from app.modules.approval import entity_hooks, flow_service, instance_service

from .model import ProductionOrder

ENTITY = "production_order"


def entity_context(order: ProductionOrder) -> dict:
    """Bối cảnh cho điều kiện rẽ nhánh và chọn người duyệt. `requester_id` là id NHÂN SỰ người phụ trách đơn."""
    return {
        "id": order.id,
        "company_id": order.company_id,
        "processor_id": order.processor_id,
        "supplier_id": order.processor_id,
        "requester_id": order.owner_id or 0,
        "requester_employee_id": order.owner_id or 0,
    }


def running_instance(db: Session, order_id: int):
    return instance_service.running_instance(db, ENTITY, order_id)


def submit_for_approval(db: Session, order: ProductionOrder, actor: int) -> bool:
    """Mở phiên duyệt. `False` khi chưa khai luồng hoặc bộ máy tắt cho loại chứng từ này."""
    if not flow_service.is_enabled(db, ENTITY):
        return False
    instance = instance_service.start(
        db, ENTITY, order.id, entity_context(order),
        submitter_employee_id=order.owner_id or None, actor=actor,
        entity_code=order.code or "", entity_title=order.note or "")
    return instance is not None


def withdraw_if_running(db: Session, order: ProductionOrder, actor: int, reason: str) -> None:
    """Hủy đơn đang duyệt thì rút luôn phiên duyệt."""
    from app.modules.approval.action_service import _cancel_pending_tasks
    from app.modules.approval.instance_model import INSTANCE_WITHDRAWN

    instance = running_instance(db, order.id)
    if instance is not None:
        _cancel_pending_tasks(db, instance, None, actor)
        instance.status = INSTANCE_WITHDRAWN
        instance.finished_at = datetime.utcnow()
        instance.finish_reason = reason
        instance.updated_by = actor
    #  Rút thẳng ở đây không đi qua hook `on_withdrawn`, nên tự đưa đơn về *chưa gửi duyệt* (không thì đơn kẹt ở đang duyệt).
    if order.approval_state == int(ProductionApprovalState.APPROVING):
        order.approval_state = int(ProductionApprovalState.NOT_SUBMITTED)


def _load(db: Session, order_id: int) -> ProductionOrder | None:
    order = db.get(ProductionOrder, order_id)
    return None if order is None or order.is_deleted else order


def _on_approved(db: Session, order_id: int, instance) -> None:
    from app.core.audit import record

    order = _load(db, order_id)
    if order is None:
        return
    order.approval_state = int(ProductionApprovalState.APPROVED)
    order.approval_done = order.approval_total
    order.approved_at = datetime.utcnow()
    order.updated_by = instance.updated_by or 0
    db.commit()
    record(db, instance.updated_by or 0, ENTITY, order_id, "approve", "Đơn đã đủ duyệt", doc_code=order.code or "")


def _on_returned(db: Session, order_id: int, instance) -> None:
    from app.core.audit import record

    order = _load(db, order_id)
    if order is None:
        return
    order.approval_state = int(ProductionApprovalState.RETURNED)
    order.updated_by = instance.updated_by or 0
    db.commit()
    record(db, instance.updated_by or 0, ENTITY, order_id, "return",
           (instance.finish_reason or "").strip() or "Bị trả lại", doc_code=order.code or "")


def _on_rejected(db: Session, order_id: int, instance) -> None:
    from app.core.audit import record

    order = _load(db, order_id)
    if order is None:
        return
    order.approval_state = int(ProductionApprovalState.REJECTED)
    order.updated_by = instance.updated_by or 0
    db.commit()
    record(db, instance.updated_by or 0, ENTITY, order_id, "reject",
           (instance.finish_reason or "").strip() or "Bị từ chối", doc_code=order.code or "")


def _on_withdrawn(db: Session, order_id: int, instance) -> None:
    from app.core.audit import record

    order = _load(db, order_id)
    if order is None or order.approval_state != int(ProductionApprovalState.APPROVING):
        return
    order.approval_state = int(ProductionApprovalState.NOT_SUBMITTED)
    order.updated_by = instance.updated_by or 0
    db.commit()
    record(db, instance.updated_by or 0, ENTITY, order_id, "update",
           (instance.finish_reason or "").strip() or "Rút lại phiên duyệt", doc_code=order.code or "")


entity_hooks.register(ENTITY, on_approved=_on_approved, on_rejected=_on_rejected, on_returned=_on_returned,
                      on_withdrawn=_on_withdrawn)


def _context_by_id(db: Session, order_id: int) -> dict:
    order = db.get(ProductionOrder, order_id)
    return entity_context(order) if order else {}


entity_hooks.register_subject(ENTITY, _context_by_id)


def order_for_approver(db: Session, order_id: int, user) -> ProductionOrder | None:
    """Đơn mà người này đang phải duyệt (đường lùi chỉ đọc của trang chi tiết)."""
    from app.modules.approval.pending_reader import is_pending_approver

    order = _load(db, order_id)
    return order if order is not None and is_pending_approver(db, ENTITY, order_id, user) else None


def _can_read_order(db: Session, order_id: int, user) -> bool:
    from app.core.auth import get_perm_profile
    from app.core.scoping import get_scoped

    if get_scoped(db, ProductionOrder, ENTITY, order_id, user, get_perm_profile(db, user)) is not None:
        return True
    return order_for_approver(db, order_id, user) is not None


entity_hooks.register_reader(ENTITY, _can_read_order)
