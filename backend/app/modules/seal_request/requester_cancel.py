"""Người yêu cầu tự HỦY phiếu đóng dấu (duoc-CR-806, lượt 2).

Hủy được khi phiếu còn Nháp, Yêu cầu chỉnh sửa, hoặc Chờ duyệt mà chưa ai bấm duyệt —
cùng mốc với sửa phiếu Chờ duyệt (`pending_edit.py`): đã có chữ ký thì chữ ký đó không
được biến mất, phải để người duyệt Từ chối. Từ Đã duyệt trở đi không hủy được.

Phiếu đang chạy luồng nhiều bước thì RÚT phiên trước rồi mới hủy, không thì người duyệt
vẫn thấy việc chờ mình và ký xong hook đưa một phiếu đã hủy về Đã duyệt.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from .model import EDITABLE_STATUSES, SEAL_CANCELLED, SEAL_PENDING, SealRequest
from .pending_edit import (locked_running_instance, has_any_approval, is_requester,
                           lock_request)

CANCELLABLE_STATUSES = (*EDITABLE_STATUSES, SEAL_PENDING)


def can_cancel(db: Session, req: SealRequest, user) -> bool:
    """Cờ cho giao diện: người này có bấm Hủy yêu cầu được không."""
    if not is_requester(req, user) or req.status not in CANCELLABLE_STATUSES:
        return False
    return req.status != SEAL_PENDING or not has_any_approval(db, req)


def cancel_by_requester(db: Session, req: SealRequest, user, reason: str) -> SealRequest:
    """Hủy phiếu. Lý do bắt buộc: nó đi vào dấu vết phiên duyệt + nhật ký phiếu."""
    from app.modules.approval import action_service

    reason = (reason or "").strip()
    if not reason:
        raise HTTPException(400, "Vui lòng nhập lý do hủy yêu cầu")
    req = lock_request(db, req)
    if not is_requester(req, user):
        raise HTTPException(403, "Chỉ người yêu cầu mới hủy được phiếu này")
    if req.status not in CANCELLABLE_STATUSES:
        raise HTTPException(400, "Phiếu đã được duyệt hoặc đã kết thúc — không hủy được nữa")
    if req.status == SEAL_PENDING and has_any_approval(db, req, lock=True):
        raise HTTPException(
            400, "Đã có người duyệt phiếu này nên không hủy được — nhờ người duyệt Từ chối")

    uid = getattr(user, "id", 0) or 0
    instance = locked_running_instance(db, req.id)
    if instance is not None:
        #  Cùng lý do `pending_edit.restart_approval`: người trình phiên có thể khác người
        #  yêu cầu (gửi hộ), nên đưa đúng mã người trình; `actor` vẫn là người hủy.
        action_service.withdraw(db, instance, instance.started_by_employee_id, uid,
                                f"Người yêu cầu hủy phiếu: {reason}")
    req.status = SEAL_CANCELLED
    req.updated_by = uid
    db.commit()
    db.refresh(req)
    return req
