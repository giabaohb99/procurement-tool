"""bao-CR-821 — ô lọc *Duyệt của tôi* ở danh sách YCBG · YCMH · ĐMH (cả màn và tệp Excel).

Tham số `my_approval`:
  - `pending`  = Chờ tôi duyệt: ĐÚNG điều kiện của bóng đỏ menu (`filter_pending_for_me`): quyền `approve`,
    phạm vi duyệt, trạng thái Chờ duyệt, ô Trưởng phòng phê duyệt là nhân sự của tài khoản. Thiếu quyền
    `approve` thì ra rỗng.
  - `approved` = Tôi đã duyệt: ô Trưởng phòng phê duyệt là mình (bấm Duyệt thì `stamp_approver` ghi đè bằng
    người thực duyệt) VÀ trạng thái đã qua bước duyệt (`APPROVED_STATUSES`).
  - giá trị khác / trống = không lọc.

Tài khoản không gắn nhân sự thì cả hai lựa chọn ra rỗng. Bộ lọc chồng (AND) lên câu truy vấn danh sách đã lọc
phạm vi XEM, nên ghép được với mọi ô lọc khác (kể cả ô Trạng thái, ô Trưởng phòng phê duyệt).
"""
from sqlalchemy import false

from app.modules.dashboard.menu_badge_service import filter_pending_for_me

MY_APPROVAL_PARAM = "my_approval"
MY_APPROVAL_PENDING = "pending"
MY_APPROVAL_APPROVED = "approved"

#  Trạng thái ĐÃ QUA bước duyệt của từng chứng từ (kể cả các bước sau). Loại: nháp, chờ duyệt, bị trả lại
#  (`rejected`), đã từ chối (`cancelled`).
APPROVED_STATUSES = {
    #  YCBG: duyệt xong chuyển ngay sang Đang xử lý (`survey_request/controller.py`), rồi Đã khảo sát, Đã tạo
    #  YCMH, Hoàn thành.
    "survey_request": ("approved", "processing", "survey_done", "pr_created", "done"),
    #  YCMH: dòng đời `PR_STATUS_ORDER` (`purchase_request/sort_expressions.py`).
    "purchase_request": ("approved", "dispatched", "processing", "purchasing", "purchased", "completed"),
    #  ĐMH: dòng đời `PO_STATUS_ORDER` (`purchase_order/sort_expressions.py`).
    "purchase_order": ("approved", "processing", "partial", "received", "completed"),
}


def apply_my_approval_filter(query, model, entity: str, request, user, profile):
    """Chồng điều kiện *Duyệt của tôi* lên câu truy vấn danh sách (đã lọc phạm vi XEM)."""
    mode = (request.query_params.get(MY_APPROVAL_PARAM) or "").strip()
    if mode not in (MY_APPROVAL_PENDING, MY_APPROVAL_APPROVED):
        return query
    my_employee_id = int(getattr(user, "employee_id", 0) or 0)
    if not my_employee_id:
        return query.filter(false())
    if mode == MY_APPROVAL_PENDING:
        if not profile["perms_union"].get(entity, {}).get("approve"):
            return query.filter(false())
        return filter_pending_for_me(query, model, entity, user, profile, my_employee_id)
    return query.filter(model.approver_employee_id == my_employee_id,
                        model.status.in_(APPROVED_STATUSES[entity]))
