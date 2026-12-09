"""Sửa phiếu đóng dấu đang CHỜ DUYỆT (duoc-CR-806).

Trước đây phiếu đã gửi duyệt là khóa cứng: người yêu cầu thấy sai mục đích, chọn nhầm
công ty hay nhầm người duyệt thì chỉ còn cách nhờ người duyệt trả về. Nay cho sửa, kèm
ba ràng buộc:

1. **Chỉ chính người yêu cầu** (`requester_id`). Người duyệt hay người có quyền ghi rộng
   (admin) không được sửa nội dung phiếu mà mình sắp ký / người khác đã trình.
2. **Chỉ khi chưa ai bấm duyệt.** Cùng luật Rút phiếu của bộ máy duyệt
   (`approval.action_service.withdraw`): đã có người ký chặng 1 mà nội dung còn đổi
   được thì chữ ký đó thành ký cho một thứ khác. Khi đó phải xin trả về.
3. **Lưu xong là trình duyệt LẠI TỪ ĐẦU.** Đổi người duyệt / công ty / loại dấu có thể
   đổi luồng khớp và người được giao, nên rút phiên đang chạy rồi mở phiên mới — người
   duyệt nhận thông báo mới với nội dung mới. Phiếu vẫn đứng ở Chờ duyệt.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from .model import SEAL_PENDING, SealRequest

#  Lý do ghi vào dấu vết phiên duyệt bị rút + nhật ký phiếu.
RESTART_REASON = "Người yêu cầu sửa phiếu khi đang chờ duyệt — trình duyệt lại từ đầu"


def lock_request(db: Session, req: SealRequest) -> SealRequest:
    """Đọc lại phiếu KÈM KHÓA DÒNG (MySQL `FOR UPDATE`) — trạng thái mới nhất đã commit.

    Không khóa thì lượt sửa đọc ảnh chụp cũ: TBP vừa bấm Duyệt (đường một bước) mà ta
    vẫn thấy Chờ duyệt, lưu đè nội dung lên một phiếu ĐÃ DUYỆT. Hook duyệt xong của bộ
    máy cũng ghi dòng này nên khóa ở đây xếp hàng nó sau lượt sửa.
    """
    return (db.query(SealRequest).filter(SealRequest.id == req.id)
            .with_for_update().populate_existing().one())


def locked_running_instance(db: Session, req_id: int):
    from app.modules.approval.instance_model import INSTANCE_OPEN_STATUSES, ApprovalInstance

    from .approval_bridge import ENTITY

    return (db.query(ApprovalInstance)
            .filter(ApprovalInstance.entity == ENTITY, ApprovalInstance.entity_id == req_id,
                    ApprovalInstance.status.in_(INSTANCE_OPEN_STATUSES))
            .with_for_update().populate_existing().first())


def has_any_approval(db: Session, req: SealRequest, *, lock: bool = False) -> bool:
    """Phiên duyệt đang chạy của phiếu đã có ai bấm Duyệt chưa.

    Không có phiên (đường duyệt một bước cũ) thì Chờ duyệt nghĩa là TBP chưa đụng tới.
    `lock=True` (đường GHI): khóa phiên + các việc của nó rồi mới đọc — người duyệt
    đang chiếm việc (`claim_task`) thì ta chờ họ commit và thấy chữ ký của họ, còn ta
    khóa trước thì lượt chiếm của họ thấy việc đã hủy và báo "vừa được xử lý".
    """
    from app.modules.approval import instance_service
    from app.modules.approval.instance_model import TASK_APPROVED, ApprovalTask

    from .approval_bridge import running_instance

    if not lock:
        instance = running_instance(db, req.id)
        if instance is None:
            return False
        return any(row.status == TASK_APPROVED
                   for row in instance_service.tasks_of_instance(db, instance.id))
    instance = locked_running_instance(db, req.id)
    if instance is None:
        return False
    rows = (db.query(ApprovalTask).filter(ApprovalTask.instance_id == instance.id)
            .with_for_update().populate_existing().all())
    return any(row.status == TASK_APPROVED for row in rows)


def is_requester(req: SealRequest, user) -> bool:
    uid = getattr(user, "id", 0) or 0
    return bool(uid) and req.requester_id == uid


def can_edit_pending(db: Session, req: SealRequest, user) -> bool:
    """Cờ cho giao diện: người này có sửa được phiếu Chờ duyệt này không."""
    return (req.status == SEAL_PENDING and is_requester(req, user)
            and not has_any_approval(db, req))


def ensure_can_edit_pending(db: Session, req: SealRequest, user) -> None:
    """Chốt ở backend — ném 403 / 400 với câu nói rõ vì sao không sửa được."""
    if not is_requester(req, user):
        raise HTTPException(403, "Chỉ người yêu cầu mới sửa được phiếu đang chờ duyệt")
    if has_any_approval(db, req, lock=True):
        raise HTTPException(
            400, "Đã có người duyệt phiếu này nên không sửa được nữa — "
                 "nhờ người duyệt trả về để chỉnh sửa")


def ensure_new_flow_can_start(db: Session, req: SealRequest) -> None:
    """Kiểm trước luồng SẼ khớp với nội dung mới có mở được không — TRƯỚC khi rút phiên cũ.

    Đổi loại dấu / công ty có thể làm khớp một luồng chưa khai bước; để `start` ném lỗi
    sau khi đã rút thì phiếu đứng Chờ duyệt mà không có phiên nào, nút duyệt một bước
    mở lại và luồng nhiều bước bị đi vòng. Cùng câu báo với `instance_service.start`.
    """
    from app.modules.approval import flow_service

    from .approval_bridge import ENTITY, entity_context, is_enabled

    if not is_enabled(db):
        return
    flow = flow_service.pick_flow(db, ENTITY, entity_context(req))
    if flow is not None and not flow_service.stages(flow_service.snapshot(db, flow)):
        raise HTTPException(400, f"Luồng \"{flow.name}\" chưa khai bước nào")


def restart_approval(db: Session, req: SealRequest, user, background_tasks=None) -> None:
    """Rút phiên đang chạy (nếu có) rồi trình lại từ đầu. Nơi gọi đã gán nội dung mới,
    đã khóa phiếu + phiên (`ensure_can_edit_pending`) và đã kiểm dữ liệu gửi duyệt.

    Thứ tự có chủ ý: mọi câu kiểm chạy TRƯỚC khi rút phiên — rút là commit, kiểm sau mà
    hỏng thì phiếu kẹt và người duyệt mất việc.
    """
    from app.modules.approval import action_service

    from .service import _after_submit

    ensure_new_flow_can_start(db, req)
    uid = getattr(user, "id", 0) or 0
    instance = locked_running_instance(db, req.id)
    if instance is not None:
        #  Đã chốt "đúng người yêu cầu" ở `ensure_can_edit_pending`. Người TRÌNH phiên có
        #  thể khác người yêu cầu (admin / người có quyền ghi rộng bấm Gửi duyệt hộ, hoặc
        #  tài khoản lúc trình chưa gắn hồ sơ nhân sự) — đưa đúng mã người trình để câu
        #  kiểm của `withdraw` không chặn oan chính chủ phiếu; `actor` vẫn là người sửa.
        #  Hook `_on_withdrawn` đưa phiếu về Nháp + commit (cả nội dung vừa sửa).
        action_service.withdraw(db, instance, instance.started_by_employee_id, uid,
                                RESTART_REASON)
    req.status = SEAL_PENDING
    req.updated_by = uid
    db.commit()
    db.refresh(req)
    _after_submit(db, req, user, background_tasks)
