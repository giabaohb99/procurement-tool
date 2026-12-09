"""API Duyệt dấu (Yêu cầu đóng dấu).

Gác hai trục như mọi module: `require("seal_request", action)` cho quyền hành động,
`apply_scope`/`get_scoped` bó phạm vi theo công ty/phòng ban/người tạo. Tệp chứng từ có
chữ ký sống đi qua module `attachment` dùng chung (entity="seal_request").
"""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.core.audit import record as audit_record
from app.core.auth import get_current_user, get_perm_profile, require, user_has_permission
from app.core.base_controller import (
    apply_datetime_range,
    apply_filters,
    apply_sort_from_request,
    pagination,
)
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import approval_bridge, pending_edit, requester_cancel, service
from .model import SEAL_PENDING, SealRequest
from .schema import (
    CompleteSealIn,
    ReasonIn,
    SealRequestCreate,
    SealRequestUpdate,
)
from .sort_expressions import list_sort_allow

router = APIRouter(prefix="/api/seal-requests", tags=["seal-request"])


def _with_reason(action: str, reason: str) -> str:
    reason = (reason or "").strip()
    return f"{action} — Lý do: {reason}" if reason else action


def _scoped_or_404(db: Session, rid: int, user, action: str) -> SealRequest:
    obj = get_scoped(db, SealRequest, "seal_request", rid,
                     user, get_perm_profile(db, user), action)
    if obj is None or obj.is_deleted:
        raise HTTPException(404, "Không tìm thấy yêu cầu đóng dấu")
    return obj


def _can_stamp(db: Session, user, obj: SealRequest) -> bool:
    """Người dùng có được thao tác CỔNG-2 (đóng dấu / trả / từ chối) phiếu này không?

    = Văn thư được phân công công ty của phiếu, HOẶC quản trị (grant `write` phạm vi
    'all'). Dùng cho cả chốt endpoint lẫn cờ `can_stamp` để giao diện ẩn nút cho
    người không phải văn thư (mọi nhân sự đều có `write` phạm vi own)."""
    if service.is_assigned_clerk(db, user, obj):
        return True
    prof = get_perm_profile(db, user)
    for g in prof.get("grants", []):
        p = g["perms"].get("seal_request")
        if p and p.get("write") and p.get("scope") == "all":
            return True
    return False


def _require_seal_clerk(db: Session, user, obj: SealRequest) -> None:
    """Khóa CỔNG-2 CHỈ cho Văn thư được phân công (hoặc quản trị) — dù nhân sự/TBP nào
    khác cũng có `write`."""
    if not _can_stamp(db, user, obj):
        raise HTTPException(
            403, "Chỉ Văn thư được phân công công ty của phiếu mới đóng dấu / trả / từ chối phiếu này.")


def _is_designated_approver(db: Session, user, obj: SealRequest) -> bool:
    """Đường duyệt MỘT BƯỚC cũ: người này là TBP được chọn trên phiếu và có quyền duyệt.

    Chỉ để giao diện bày ba nút Duyệt / Yêu cầu chỉnh sửa / Từ chối cho đúng người
    (duoc-CR-806). Phiếu chạy luồng nhiều bước thì giao diện đọc việc treo của bộ máy,
    cờ này luôn tắt. Backend vẫn chốt bằng `require("seal_request", "approve")`.
    """
    if obj.status != SEAL_PENDING or not obj.first_approver_id:
        return False
    if obj.first_approver_id != getattr(user, "id", 0):
        return False
    if approval_bridge.running_instance(db, obj.id) is not None:
        return False
    return user_has_permission(db, user, "seal_request", "approve")


def _seal_snapshot(db: Session, obj: SealRequest) -> tuple:
    """Ảnh chụp các trường người dùng sửa (gồm danh sách công ty) — để biết có đổi gì không."""
    return (obj.purpose, obj.department_id, obj.first_approver_id, obj.note,
            tuple(sorted(service.get_company_ids(db, obj.id))))


@router.get("")
def list_seal_requests(
    request: Request,
    pg: dict = Depends(pagination),
    db: Session = Depends(get_db),
    user=Depends(require("seal_request", "read")),
):
    query = db.query(SealRequest).filter(SealRequest.is_deleted == False)  # noqa: E712
    query = apply_filters(query, SealRequest, request, service.FILTERABLE)
    query = apply_datetime_range(query, SealRequest, request)  # bộ lọc "Ngày tạo"
    query = service.apply_keyword_search(query, request.query_params.get("search"))
    query = apply_scope(query, SealRequest, "seal_request", user, get_perm_profile(db, user))
    query = apply_sort_from_request(query, SealRequest, request, default=SealRequest.id.desc(),
                                    allow=list_sort_allow())
    total = query.count()
    items = query.offset(pg["offset"]).limit(pg["limit"]).all()
    return success({"total": total, "items": service.serialize_seal_requests(db, items)})


@router.get("/overview")
def seal_overview(
    date_from: str = Query("", description="Lọc báo cáo từ ngày tạo (yyyy-mm-dd)"),
    date_to: str = Query("", description="Lọc báo cáo đến ngày tạo (yyyy-mm-dd)"),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Tổng quan Duyệt dấu theo vai trò — gác từng khối bằng quyền, lọc theo phạm vi.

    `date_from`/`date_to` lọc theo khoảng ngày tạo cho CẢ BA khối báo cáo (theo tháng /
    trạng thái / công ty); mặc định 30 ngày gần nhất do giao diện truyền, bỏ trống = tất cả.

    ⚠️ Khai TRƯỚC `/{rid}` để "overview" không bị bắt làm id phiếu.
    """
    from . import dashboard_service

    return success(dashboard_service.build_overview(db, user, date_from or None, date_to or None))


@router.get("/approvers")
def list_approvers(db: Session = Depends(get_db),
                   user=Depends(require("seal_request", "create"))):
    """Trưởng bộ phận có quyền phê duyệt (để chọn), mặc định = TBP của người tạo."""
    return success(service.approver_options(db, user))


@router.get("/{rid}")
def get_seal_request(rid: int, db: Session = Depends(get_db),
                     user=Depends(get_current_user)):
    """Chi tiết phiếu: trong phạm vi dữ liệu, HOẶC đang được giao duyệt nó (bao-CR-584).

    Cổng KHÔNG đòi `require("seal_request", "read")` ở mức route nữa: người được luồng
    giao duyệt (Pháp lý, trưởng bộ phận phòng khác) có thể không có quyền đọc Duyệt
    dấu nào. Hai lớp vẫn còn đủ: có quyền đọc thì soi phạm vi như cũ; không thì chỉ
    qua được khi đang giữ việc duyệt treo trên ĐÚNG phiếu này.
    """
    obj = None
    if user_has_permission(db, user, "seal_request", "read"):
        obj = get_scoped(db, SealRequest, "seal_request", rid, user, get_perm_profile(db, user))
    if obj is None or obj.is_deleted:
        obj = approval_bridge.request_for_approver(db, rid, user)
    if obj is None:
        raise HTTPException(404, "Không tìm thấy yêu cầu đóng dấu")
    data = service.serialize_seal_request(db, obj)
    #  Cờ để giao diện ẩn cụm nút CỔNG-2 với người không phải Văn thư (backend vẫn chốt).
    data["can_stamp"] = _can_stamp(db, user, obj)
    #  duoc-CR-806: người yêu cầu sửa được phiếu Chờ duyệt khi chưa ai duyệt, và tự hủy.
    data["can_edit_pending"] = pending_edit.can_edit_pending(db, obj, user)
    data["can_cancel"] = requester_cancel.can_cancel(db, obj, user)
    data["is_designated_approver"] = _is_designated_approver(db, user, obj)
    return success(data)


@router.post("")
def create_seal_request(
    data: SealRequestCreate,
    background_tasks: BackgroundTasks,
    submit: bool = Query(False, description="true = gửi duyệt luôn; false = lưu nháp"),
    db: Session = Depends(get_db),
    user=Depends(require("seal_request", "create")),
):
    obj = service.create_seal_request(db, data, user, submit, background_tasks)
    audit_record(db, user.id, "seal_request", obj.id, "create",
                 f"Tạo yêu cầu đóng dấu {obj.code}")
    msg = "Đã gửi duyệt yêu cầu đóng dấu" if submit else "Đã lưu nháp yêu cầu đóng dấu"
    return success(service.serialize_seal_request(db, obj), msg, 201)


@router.patch("/{rid}")
def update_seal_request(
    rid: int,
    data: SealRequestUpdate,
    background_tasks: BackgroundTasks,
    submit: bool = Query(False, description="true = lưu rồi gửi duyệt"),
    db: Session = Depends(get_db),
    user=Depends(require("seal_request", "write")),
):
    """Sửa yêu cầu đóng dấu (Nháp, Yêu cầu chỉnh sửa, hoặc Chờ duyệt khi chưa ai duyệt).

    Quyền `seal_request.write` trong phạm vi dữ liệu. Phiếu Chờ duyệt: chỉ người yêu cầu
    (403), chưa ai bấm duyệt (400); lưu xong rút phiên đang chạy và trình duyệt lại từ
    đầu, bỏ qua `submit`. Phiếu đã duyệt / hoàn thành / từ chối / hủy: 400.
    """
    obj = _scoped_or_404(db, rid, user, "write")
    before = _seal_snapshot(db, obj)
    was_pending = obj.status == SEAL_PENDING
    obj = service.update_seal_request(db, obj, data, user, submit, background_tasks)
    if was_pending:
        #  duoc-CR-806: sửa phiếu Chờ duyệt luôn kéo theo trình duyệt lại từ đầu.
        audit_record(db, user.id, "seal_request", obj.id, "update",
                     f"Sửa yêu cầu đóng dấu {obj.code} khi đang chờ duyệt — gửi duyệt lại từ đầu")
    elif submit:
        #  Gửi duyệt: nhãn "Gửi duyệt", nội dung chỉ còn mã phiếu (không lặp "Cập nhật").
        audit_record(db, user.id, "seal_request", obj.id, "submit",
                     f"Yêu cầu đóng dấu {obj.code}")
    elif _seal_snapshot(db, obj) != before:
        #  KHÔNG đổi gì thì KHÔNG ghi lịch sử — bỏ dòng "Cập nhật" vô nghĩa.
        audit_record(db, user.id, "seal_request", obj.id, "update",
                     f"Cập nhật yêu cầu đóng dấu {obj.code}")
    out = service.serialize_seal_request(db, obj)
    out["can_edit_pending"] = pending_edit.can_edit_pending(db, obj, user)
    return success(out, "Đã lưu và gửi duyệt lại" if was_pending else "Đã cập nhật")


@router.post("/{rid}/submit")
def submit_seal_request(rid: int, background_tasks: BackgroundTasks,
                        db: Session = Depends(get_db),
                        user=Depends(require("seal_request", "write"))):
    """Gửi duyệt phiếu Nháp / bị Yêu cầu chỉnh sửa (kiểm dữ liệu + ≥1 chứng từ chữ ký sống)."""
    obj = _scoped_or_404(db, rid, user, "write")
    obj = service.submit_seal_request(db, obj, user, background_tasks)
    audit_record(db, user.id, "seal_request", obj.id, "submit",
                 f"Yêu cầu đóng dấu {obj.code}")
    return success(service.serialize_seal_request(db, obj), "Đã gửi duyệt")


@router.post("/{rid}/cancel")
def cancel_seal_request(rid: int, data: ReasonIn, db: Session = Depends(get_db),
                        user=Depends(require("seal_request", "write"))):
    """Người yêu cầu tự hủy phiếu (duoc-CR-806).

    Quyền `seal_request.write` trong phạm vi dữ liệu; chỉ người yêu cầu (403). Hủy được
    khi Nháp, Yêu cầu chỉnh sửa, hoặc Chờ duyệt mà chưa ai duyệt (400 nếu đã có người
    ký hoặc phiếu đã duyệt / kết thúc). Lý do bắt buộc. Đang chạy luồng nhiều bước thì
    rút phiên trước rồi mới hủy.
    """
    obj = _scoped_or_404(db, rid, user, "write")
    obj = requester_cancel.cancel_by_requester(db, obj, user, data.reason)
    audit_record(db, user.id, "seal_request", obj.id, "cancel",
                 _with_reason(f"Hủy yêu cầu đóng dấu {obj.code}", data.reason))
    return success(service.serialize_seal_request(db, obj), "Đã hủy yêu cầu đóng dấu")


# --- Cổng 1: Trưởng bộ phận (approve) --------------------------------------

@router.post("/{rid}/approve")
def approve_seal(rid: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db),
                 user=Depends(require("seal_request", "approve"))):
    obj = _scoped_or_404(db, rid, user, "approve")
    approval_bridge.block_legacy_path(db, obj)  # đang chạy luồng nhiều bước thì chặn đường tắt
    obj = service.approve_seal(db, obj, user, background_tasks)
    audit_record(db, user.id, "seal_request", obj.id, "approve",
                 f"Duyệt yêu cầu đóng dấu {obj.code}")
    return success(service.serialize_seal_request(db, obj), "Đã duyệt yêu cầu")


@router.post("/{rid}/return")
def return_seal(rid: int, data: ReasonIn, background_tasks: BackgroundTasks,
                db: Session = Depends(get_db),
                user=Depends(require("seal_request", "approve"))):
    obj = _scoped_or_404(db, rid, user, "approve")
    approval_bridge.block_legacy_path(db, obj)
    obj = service.return_seal(db, obj, data, user, background_tasks)
    audit_record(db, user.id, "seal_request", obj.id, "update",
                 _with_reason("Yêu cầu chỉnh sửa", data.reason))
    return success(service.serialize_seal_request(db, obj), "Đã trả lại để chỉnh sửa")


@router.post("/{rid}/reject")
def reject_seal(rid: int, data: ReasonIn, background_tasks: BackgroundTasks,
                db: Session = Depends(get_db),
                user=Depends(require("seal_request", "approve"))):
    obj = _scoped_or_404(db, rid, user, "approve")
    approval_bridge.block_legacy_path(db, obj)
    obj = service.reject_seal(db, obj, data, user, background_tasks)
    audit_record(db, user.id, "seal_request", obj.id, "cancel",
                 _with_reason("Từ chối yêu cầu", data.reason))
    return success(service.serialize_seal_request(db, obj), "Đã từ chối yêu cầu")


# --- Cổng 2: Văn thư (write) -----------------------------------------------

@router.post("/{rid}/complete")
def complete_seal(rid: int, data: CompleteSealIn, background_tasks: BackgroundTasks,
                  db: Session = Depends(get_db),
                  user=Depends(require("seal_request", "write"))):
    """Văn thư đóng dấu xong → Hoàn thành."""
    obj = _scoped_or_404(db, rid, user, "write")
    _require_seal_clerk(db, user, obj)
    obj = service.complete_seal(db, obj, data, user, background_tasks)
    #  Nhãn hành động riêng "Hoàn thành (đóng dấu)"; nội dung chỉ còn mã phiếu.
    audit_record(db, user.id, "seal_request", obj.id, "seal_completed", f"Yêu cầu {obj.code}")
    return success(service.serialize_seal_request(db, obj), "Đã hoàn thành đóng dấu")


@router.post("/{rid}/return-clerk")
def return_seal_clerk(rid: int, data: ReasonIn, background_tasks: BackgroundTasks,
                      db: Session = Depends(get_db),
                      user=Depends(require("seal_request", "write"))):
    """Văn thư YÊU CẦU CHỈNH SỬA (phiếu Đã duyệt) — vd chụp lại chữ ký rõ hơn."""
    obj = _scoped_or_404(db, rid, user, "write")
    _require_seal_clerk(db, user, obj)
    obj = service.return_seal(db, obj, data, user, background_tasks)
    #  Vai trò "(Văn thư)" gắn sau TÊN người (do audit serializer thêm theo mã hành động),
    #  không nằm trong nội dung.
    audit_record(db, user.id, "seal_request", obj.id, "seal_return_clerk",
                 _with_reason("Yêu cầu chỉnh sửa", data.reason))
    return success(service.serialize_seal_request(db, obj), "Đã trả lại để chỉnh sửa")


@router.post("/{rid}/reject-clerk")
def reject_seal_clerk(rid: int, data: ReasonIn, background_tasks: BackgroundTasks,
                      db: Session = Depends(get_db),
                      user=Depends(require("seal_request", "write"))):
    """Văn thư TỪ CHỐI (phiếu Đã duyệt)."""
    obj = _scoped_or_404(db, rid, user, "write")
    _require_seal_clerk(db, user, obj)
    obj = service.reject_seal(db, obj, data, user, background_tasks)
    audit_record(db, user.id, "seal_request", obj.id, "seal_reject_clerk",
                 _with_reason("Từ chối", data.reason))
    return success(service.serialize_seal_request(db, obj), "Đã từ chối yêu cầu")


@router.delete("/{rid}")
def delete_seal_request(rid: int, db: Session = Depends(get_db),
                        user=Depends(require("seal_request", "delete"))):
    """Xóa mềm yêu cầu đóng dấu, dọn luôn phiên duyệt của nó.

    Quyền `seal_request.delete` trong phạm vi dữ liệu. duoc-CR-806: trước đây xóa phiếu
    đang chạy luồng nhiều bước thì việc duyệt vẫn treo trong "Việc của tôi" của người
    duyệt, trỏ vào một phiếu không còn mở được. Cùng khuôn văn bản (`delete_by_entity`
    gọi TRƯỚC, chung một giao dịch).
    """
    from app.modules.approval import instance_service

    obj = _scoped_or_404(db, rid, user, "delete")
    instance_service.delete_by_entity(db, approval_bridge.ENTITY, obj.id)
    obj.is_deleted = True
    obj.updated_by = user.id
    db.commit()
    audit_record(db, user.id, "seal_request", obj.id, "delete",
                 f"Xóa yêu cầu đóng dấu {obj.code}")
    return success(None, "Đã xóa")
