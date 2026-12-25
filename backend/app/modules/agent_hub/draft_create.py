"""Tạo THẬT chứng từ từ bản nháp của Trợ lý AI, sau khi người dùng xác nhận trong Telegram (ai-CR-046).

Trên web, tool "soạn nháp" của Trợ lý chỉ trả bản nháp; người dùng bấm nút mở form điền sẵn rồi tự
bấm Lưu. Telegram không mở được form, nên trước đây bot chỉ bảo "lên web". Nay bot tóm tắt bản nháp,
người dùng nhắn "tạo" là bot tạo đúng như nút Lưu của web:

  - kiểm lại quyền `create` của CHÍNH tài khoản đang dùng chat (không tin kết quả tool lúc soạn);
  - tự điền phần đầu phiếu từ hồ sơ nhân sự (người lập, chức vụ, phòng, pháp nhân, ngày) — việc mà
    form web làm ở phía trình duyệt;
  - gọi đúng hàm service mà đường API của web gọi, và làm nốt phần đường API tự làm (nhật ký thao
    tác cho đơn nghỉ, báo nhóm hỗ trợ cho phiếu hỗ trợ).

Phiếu tạo ra ở trạng thái NHÁP như bấm Lưu trên web; nhắn "tạo và gửi duyệt" thì gửi duyệt luôn
(ai-CR-047, `submit` ở cuối tệp).
Đề nghị thanh toán (ai-CR-236, đại ca chốt hướng A 12/11): cổng MCP tạo được phiếu NHÁP bằng đúng service của form
web (kiểm phạm vi công nợ + `create_requests`, một bản nháp có thể tách nhiều phiếu theo NCC + pháp nhân), KHÔNG BAO
GIỜ gửi duyệt (không có trong `SUBMITTABLE`) — người lập vào web xem lại rồi tự bấm Gửi duyệt. Bot Telegram (đóng băng)
vẫn gửi link form web điền sẵn như cũ.
"""
from __future__ import annotations

from datetime import date, time

from sqlalchemy.orm import Session

from .timeutil import now_local

KIND_BY_TOOL = {
    "draft_leave_request": "leave",
    "ticket_create": "ticket",
    "draft_survey_request": "survey",
    "draft_purchase_request": "purchase",
    "draft_payment_request": "payment",
    "draft_work_task": "work_task",      # ai-CR-080
    "draft_work_plan": "work_plan",      # bao-CR-616 (phase 24.1): cả cây kế hoạch → một bảng Dự án
    "draft_vehicle_booking": "vehicle_booking",   # kh-AI2-6
    "draft_seal_request": "seal_request",         # kh-AI2-6
    "draft_leave_comp_request": "leave_comp",     # duoc-CR-715 C: phiếu xin nghỉ bù
    "draft_po_receipt": "po_receipt",             # bao-CR-740: lần nhận hàng ĐMH từ phiếu xuất kho NCC
    "draft_supplier_quote": "supplier_quote",     # ai-CR-238: báo giá NCC vào phiếu khảo sát / YCBG đang mở
    "draft_product": "product",                   # duoc-CR-902: mã sản phẩm
    "draft_product_batch": "product_batch",       # duoc-CR-904: nhiều mã sản phẩm một lượt
    #  duoc-CR-903: dữ liệu gốc phần Sản xuất, khuôn chung `master_draft_tool`.
    "draft_product_update": "product_update",
    "draft_supplier": "supplier",
    "draft_legal_name": "legal_name",
    "draft_unit": "unit",
    "draft_item_group": "item_group",
    "draft_stock_doc": "stock_doc",               # bao-CR-810: phiếu kho Nháp (nhập khác, xuất, chuyển, điều chỉnh)
}
LABELS = {
    "leave": "đơn nghỉ phép",
    "ticket": "phiếu hỗ trợ",
    "survey": "yêu cầu báo giá (YCBG)",
    "purchase": "yêu cầu mua hàng (YCMH)",
    "payment": "đề nghị thanh toán",
    "work_task": "công việc (Dự án)",
    "work_plan": "kế hoạch việc (Dự án)",
    "vehicle_booking": "phiếu đặt xe",
    "seal_request": "phiếu duyệt dấu",
    "leave_comp": "phiếu xin nghỉ bù",
    "po_receipt": "lần nhận hàng vào đơn mua hàng",
    "supplier_quote": "báo giá NCC vào phiếu khảo sát",
    "product": "mã sản phẩm",
    "product_batch": "các mã sản phẩm",
    "product_update": "thay đổi của mã sản phẩm",
    "supplier": "nhà cung cấp",
    "legal_name": "tên pháp lý",
    "unit": "đơn vị tính",
    "item_group": "phân loại hàng",
    "stock_doc": "phiếu kho Nháp",
}
#  Khóa QUYỀN để tạo từng loại (kế hoạch = quyền tạo việc Dự án).
PERM_ENTITIES = {"work_plan": "work_task"}
ENTITIES = {
    "leave": "leave_request",
    "ticket": "ticket",
    "survey": "survey_request",
    "purchase": "purchase_request",
    "payment": "payment_request",
    "work_task": "work_task",
    #  Sổ thay đổi ghi theo bảng (không hoàn tác được — `change_service` từ chối loại lạ), còn quyền kiểm theo
    #  `PERM_ENTITIES`.
    "work_plan": "work_list",
    "vehicle_booking": "vehicle_booking",
    "seal_request": "seal_request",
    "leave_comp": "leave_comp_request",
    "po_receipt": "purchase_order",   # bao-CR-740: quyền write + sổ thay đổi tự ghi ở po_receipt_tool
    "supplier_quote": "survey",       # ai-CR-238: quyền write + sổ thay đổi tự ghi ở supplier_quote_tool
    "product": "product",             # duoc-CR-902: quyền create kiểm ở product_draft_confirm
    "product_batch": "product",
    #  duoc-CR-903: quyền kiểm ở `master_draft_tool`.
    "product_update": "product",
    "supplier": "supplier",
    "legal_name": "legal_name",
    "unit": "unit",
    "item_group": "item_group",
    "stock_doc": "stock_doc",         # bao-CR-810: quyền create kiểm ở stock_draft_tool, nhật ký do route tạo phiếu ghi
}
DETAIL_PATHS = {
    "leave": "/hr/leave-requests/{id}",
    "ticket": "/support/tickets/{id}",
    "survey": "/procurement/survey-requests/{id}",
    "purchase": "/procurement/purchase-requests/{id}",
    "work_task": "/project/tasks/{id}",
    "work_plan": "/project/lists/{id}",
    "vehicle_booking": "/vehicle-booking/{id}",
    "seal_request": "/approval-seal/{id}",
    "leave_comp": "/hr/leave-comp-requests/{id}",
    "po_receipt": "/procurement/purchase-orders/{id}",
    "payment": "/finance/payment-requests/{id}",       # ai-CR-236
    "supplier_quote": "/procurement/surveys/{id}",     # ai-CR-238: phiếu khảo sát đã nhập giá / vừa lập
    "product": "/production/products/{id}",            # duoc-CR-902
    "product_batch": "/production/products",           # duoc-CR-904: nhiều mã, mở danh sách
    "product_update": "/production/products/{id}",
    "supplier": "/production/suppliers/{id}",
    "legal_name": "/production/legal-names/{id}",
    "unit": "/production/units/{id}",
    "item_group": "/production/item-groups/{id}",
    "stock_doc": "/inventory/docs/{id}",               # bao-CR-810
}
MASTER_KINDS = frozenset({"product_update", "supplier", "legal_name", "unit", "item_group"})     # duoc-CR-903
SESSION_LABELS = {1: "cả ngày", 2: "buổi sáng", 3: "buổi chiều", 4: "theo giờ"}


class DraftError(ValueError):
    """Câu lỗi đọc được cho người dùng (thiếu quyền, thiếu dữ liệu, service từ chối)."""


class DraftKept(DraftError):
    """Không tạo trọn được nhưng ĐÃ LƯU một phần (lần nhận hàng ghi được ĐMH đầu; kế hoạch đã lưu thành đề xuất chờ duyệt).
    Lớp con của `DraftError` nên chỗ đang bắt `DraftError` (bot) chạy như cũ; chốt *mỗi bản nháp một lần* của cổng MCP
    (`assistant/once.py`) thì GIỮ dấu thay vì gỡ, để gọi lại không ghi trùng. `codes`: mã đã ghi; `oid`: id bản ghi đầu."""

    def __init__(self, message: str, codes: str = "", oid: int = 0):
        super().__init__(message)
        self.codes, self.oid = codes, int(oid or 0)


def kind_of(tool_name: str) -> str:
    return KIND_BY_TOOL.get(tool_name or "", "")


def payment_link(draft: dict) -> str:
    """Đường dẫn form tạo đề nghị thanh toán điền sẵn — cùng khuôn nút "Tạo" của web (CR-025/CR-264)."""
    ids = [int(i) for i in (draft.get("payable_ids") or []) if str(i).isdigit() and int(i) > 0]
    offsets = [f"{int(k)}:{v}" for k, v in (draft.get("offsets") or {}).items()
               if str(k).isdigit() and isinstance(v, (int, float)) and v > 0]
    return (f"/finance/payment-requests/new?payables={','.join(map(str, ids))}"
            + (f"&offsets={','.join(offsets)}" if offsets else ""))


_WEEKDAY = ("thứ hai", "thứ ba", "thứ tư", "thứ năm", "thứ sáu", "thứ bảy", "chủ nhật")


def _vn_date(iso: str) -> str:
    """'2026-10-12' → '12/10/2026 (thứ hai)'. Sai dạng thì trả nguyên."""
    from datetime import date

    try:
        d = date.fromisoformat(str(iso or "")[:10])
    except ValueError:
        return str(iso or "")
    return f"{d:%d/%m/%Y} ({_WEEKDAY[d.weekday()]})"


def _days(n) -> str:
    try:
        return f"{float(n):g} ngày"
    except (TypeError, ValueError):
        return ""


def summarize(kind: str, draft: dict) -> list[str]:
    """Dòng "Nhãn: giá trị" tóm tắt bản nháp để người dùng đọc trước khi nhắn tạo (thẻ in đậm phần nhãn)."""
    if kind == "leave":
        lines = draft.get("lines") or []
        types = ", ".join(f"{ln.get('leave_type') or 'loại #' + str(ln.get('leave_type_id'))}"
                          + (f" · {_days(ln.get('days'))}" if ln.get("days") else "") for ln in lines)
        span = _vn_date(draft.get("from_date", ""))
        if draft.get("to_date") and draft.get("to_date") != draft.get("from_date"):
            span += f" → {_vn_date(draft.get('to_date'))}"
        session = SESSION_LABELS.get(draft.get("from_session"), "")
        if draft.get("to_session") not in (None, draft.get("from_session")):
            session += f" → {SESSION_LABELS.get(draft.get('to_session'), '')}"
        draft_periods = _draft_periods(draft)
        if len(draft_periods) > 1:
            #  Đơn nhiều khoảng: một dòng liệt kê từng khoảng (kèm buổi), thay hai dòng "Ngày nghỉ" + "Buổi".
            from app.modules.leave.period_spans import PeriodView, period_text

            shown = period_text([PeriodView(from_date=p.from_date, to_date=p.to_date, from_session=p.from_session,
                                            to_session=p.to_session) for p in draft_periods])
            out = [f"Ngày nghỉ ({len(draft_periods)} khoảng): {shown}", f"Loại nghỉ: {types or 'chưa rõ'}",
                   f"Lý do: {draft.get('reason') or '(trống)'}"]
        else:
            out = [f"Ngày nghỉ: {span}", f"Buổi: {session or 'cả ngày'}", f"Loại nghỉ: {types or 'chưa rõ'}",
                   f"Lý do: {draft.get('reason') or '(trống)'}"]
        if draft.get("contact_phone"):
            out.append(f"Liên hệ: {draft['contact_phone']}")
        return out
    if kind == "ticket":
        return [f"Chủ đề: {draft.get('subject', '')}", f"Bộ phận: {draft.get('department') or '(trống)'}",
                f"Nội dung: {(draft.get('body') or '')[:300]}"]
    if kind == "work_task":
        people = ", ".join(p.get("name", "?") for p in draft.get("assignees") or []) or "(chưa giao ai)"
        out = [f"Việc: {draft.get('title', '')}", f"Dự án: {draft.get('list_name', '?')}", f"Người phụ trách: {people}"]
        if draft.get("section_name"):
            out.append(f"Cột: {draft['section_name']}")        # ai-CR-181
        if draft.get("due_date"):
            out.append(f"Hạn: {_vn_date(draft['due_date'])}")
        if draft.get("description"):
            out.append(f"Mô tả: {draft['description'][:300]}")
        return out
    if kind == "work_plan":
        from . import work_plan

        return work_plan.summary_lines(draft)
    if kind == "vehicle_booking":
        return [f"Loại: {draft.get('request_type_label', '')}", f"Mục đích: {draft.get('purpose', '')}",
                f"Lộ trình: {draft.get('start_location', '')} → {draft.get('end_location', '')}",
                f"Thời gian: {draft.get('start_time', '')} → {draft.get('end_time', '')}",
                f"Công ty: {draft.get('company_name') or '(công ty của bạn)'}",
                f"Người phê duyệt: {draft.get('approver_name') or '(chưa chọn)'}"]
    if kind == "leave_comp":
        out = [f"Ngày đi làm: {_vn_date(draft.get('work_date', ''))}", f"Xin nghỉ bù: {_days(draft.get('days'))}",
               f"Lý do: {draft.get('reason') or '(trống)'}"]
        if int(draft.get("employee_id") or 0):
            out.insert(0, f"Người đi làm: {draft.get('employee_name') or '#' + str(draft.get('employee_id'))} (lập hộ)")
        return out
    if kind == "po_receipt":
        from app.modules.assistant.tools import po_receipt_tool

        return po_receipt_tool.summary_lines(draft)
    if kind == "supplier_quote":
        from app.modules.assistant.tools import supplier_quote_tool

        return supplier_quote_tool.summary_lines(draft)
    if kind == "stock_doc":
        from app.modules.assistant.tools import stock_draft_tool

        return stock_draft_tool.draft_summary(draft)
    if kind == "product":
        from app.modules.assistant.tools import product_draft_tool

        return product_draft_tool.summary_lines(draft)
    if kind == "product_batch":
        from app.modules.assistant.tools import product_batch_tool

        return product_batch_tool.summary_lines(draft)
    if kind in MASTER_KINDS:
        from app.modules.assistant.tools import master_draft_tool

        return master_draft_tool.summary_lines(kind, draft)
    if kind == "seal_request":
        return [f"Mục đích: {draft.get('purpose', '')}", f"Chứng từ: {draft.get('title') or '(chưa ghi)'}",
                f"Số bản: {draft.get('copies', 1)}", f"Công ty: {', '.join(draft.get('company_names') or []) or '(trống)'}",
                f"Người phê duyệt: {draft.get('approver_name') or '(mặc định trưởng bộ phận)'}"]
    if kind in ("survey", "purchase"):
        items = draft.get("lines") or []
        out = [f"Mục đích: {draft.get('purpose') or '(trống)'}"]
        #  Bộ mẫu ai-CR-203 (mẫu 12): tóm tắt không nêu ngày cần hàng / kho nhận nên người dùng không biết ô nào trống.
        if kind == "purchase":
            need = draft.get("need_date") or next((ln.get("required_date") for ln in items if ln.get("required_date")), "")
            out.append(f"Ngày cần hàng: {_vn_date(need) if need else '(trống)'}")
        elif draft.get("result_due_date"):
            out.append(f"Cần kết quả: {_vn_date(draft['result_due_date'])}")
        out.append(f"{len(items)} dòng:")
        for ln in items[:8]:
            name = ln.get("product_name") or ln.get("requirement_detail") or "?"
            qty = ln.get("qty", ln.get("request_qty", 0))
            unit = ln.get("unit", ln.get("uom", ""))
            text = f"- {name} × {qty:g} {unit}".rstrip() if isinstance(qty, (int, float)) else f"- {name}"
            if kind == "purchase" and ln.get("warehouse"):
                text += f" (kho {ln['warehouse']})"
            out.append(text)
        if len(items) > 8:
            out.append(f"… và {len(items) - 8} dòng nữa")
        return out
    return []


def _check_permission(db: Session, user, kind: str) -> None:
    from app.core.auth import user_has_permission

    if not user_has_permission(db, user, PERM_ENTITIES.get(kind, ENTITIES[kind]), "create"):
        raise DraftError(f"Tài khoản này không có quyền tạo {LABELS[kind]}.")


def _header(db: Session, user) -> dict:
    """Phần đầu phiếu mà form web tự điền từ người đang đăng nhập (createEmpty*Request)."""
    from app.modules.employee.model import Employee

    emp = db.get(Employee, user.employee_id) if getattr(user, "employee_id", 0) else None
    if emp is None:
        raise DraftError("Tài khoản này chưa gắn hồ sơ nhân sự nên không lập phiếu thay được.")
    return {"company_id": emp.company_id or 0, "requester": emp.full_name, "requester_id": emp.id,
            "requester_position": emp.position or "", "department_id": emp.department_id or 0,
            "department": emp.department_name or "", "request_date": now_local().date().isoformat()}


def _as_time(value) -> time | None:
    if not value:
        return None
    try:
        return time.fromisoformat(str(value))
    except ValueError:
        return None


def _doc_of(db: Session, kind: str, oid: int):
    """Bản ghi phiếu theo loại nháp (đọc thẳng — chỉ dùng để chụp ảnh ghi sổ thay đổi)."""
    if kind == "leave":
        from app.modules.leave.request_model import LeaveRequest as model
    elif kind == "ticket":
        from app.modules.ticket.model import Ticket as model
    elif kind == "survey":
        from app.modules.survey_request.model import SurveyRequest as model
    elif kind == "purchase":
        from app.modules.purchase_request.model import PurchaseRequest as model
    elif kind == "work_task":
        from app.modules.work.task_model import WorkTask as model
    elif kind == "work_plan":
        from app.modules.work.model import WorkList as model
    elif kind == "vehicle_booking":
        from app.modules.vehicle_booking.model import VehicleBooking as model
    elif kind == "seal_request":
        from app.modules.seal_request.model import SealRequest as model
    elif kind == "leave_comp":
        from app.modules.leave.comp_request_model import LeaveCompRequest as model
    elif kind == "payment":
        from app.modules.payment_request.model import PaymentRequest as model
    else:
        return None
    return db.get(model, int(oid or 0)) if oid else None


def log_change(db: Session, user, kind: str, oid: int, code: str, action, summary: str, before: dict | None,
               source: int = 0) -> None:
    """ai-CR-182: ghi MỘT dòng sổ thay đổi SAU khi phiếu đã ghi xong (ảnh SAU + dấu đọc lại từ chính bản ghi).
    Không ném lỗi ra ngoài — sổ hỏng không được làm hỏng phiếu đã tạo."""
    from app.modules.assistant import change_service

    try:
        doc = _doc_of(db, kind, oid)
        if doc is None:
            return
        entity = ENTITIES[kind]
        after = None if int(action) == int(change_service.ChangeAction.DELETE) else change_service.snapshot(db, entity, doc)
        change_service.record_change(db, user, entity=entity, entity_id=int(oid), doc_code=(code or f"#{oid}")[:50],
                                     action=action, summary=summary, before=before, after=after,
                                     after_sig=change_service.state_sig(db, entity, doc), source=source)
    except Exception:  # noqa: BLE001
        import logging
        logging.getLogger("app.agent_hub").exception("agent_hub: ghi sổ thay đổi hỏng (%s #%s)", kind, oid)


#  Câu báo thêm của lần ghi (bao-CR-810: lần nhận đã lưu ở ĐMH mà sổ kho chưa ghi) — `confirm_receipt` đặt vào `db.info`, chốt một
#  lần (`once.create_once`, cùng tiến trình ERP) lấy ra trả cổng MCP dưới khóa `notes`.
NOTES_KEY = "draft_notes"


def create(db: Session, user, kind: str, draft: dict, source: int = 0) -> tuple[str, int]:
    """Tạo thật; trả (mã phiếu, id). Ném DraftError với câu đọc được khi không tạo được.
    `source` (ai-CR-182): kênh người dùng xác nhận — chỉ để ghi sổ thay đổi."""
    from fastapi import HTTPException

    from app.modules.assistant.change_model import ChangeAction

    if kind not in DETAIL_PATHS:
        raise DraftError(f"Loại {LABELS.get(kind, kind)} không tạo được từ chat.")
    if kind == "po_receipt":
        #  bao-CR-740: không TẠO phiếu mà SỬA ĐMH (thêm / điền lần giao) — tự kiểm quyền write + phạm vi từng đơn, tự ghi
        #  nhật ký thao tác + sổ thay đổi; trả (các mã ĐMH đã ghi, id đơn đầu).
        from app.modules.assistant.tools import po_receipt_tool

        return po_receipt_tool.confirm_receipt(db, user, draft, source=source)
    if kind == "supplier_quote":
        #  ai-CR-238: SỬA phiếu khảo sát đang mở (hoặc lập phiếu Nháp gắn YCBG) bằng service của form web — tự kiểm quyền
        #  write + phạm vi + trạng thái, tự ghi nhật ký thao tác + sổ thay đổi; trả (mã phiếu khảo sát, id).
        from app.modules.assistant.tools import supplier_quote_tool

        return supplier_quote_tool.confirm_quote(db, user, draft, source=source)
    if kind == "stock_doc":
        #  bao-CR-810: soạn lại từ đầu + gọi route tạo phiếu kho (tự kiểm quyền create, phạm vi, nhật ký, chuông).
        from app.modules.assistant.tools import stock_draft_tool

        from pydantic import ValidationError

        try:
            out = stock_draft_tool.confirm_stock_draft(db, user, draft, source=source)
        except HTTPException as e:
            db.rollback()
            raise DraftError(str(e.detail)) from None
        except ValidationError as e:
            #  Lỗi kiểm dữ liệu khi dựng `StockDocCreate`: xảy ra TRƯỚC lúc lưu phiếu (biên bản rà plan confirm_draft điểm 3).
            db.rollback()
            raise DraftError(f"Bản nháp phiếu kho chưa hợp lệ: {str(e)[:300]}") from None
        return str(out.get("code") or ""), int(out.get("id") or 0)
    if kind in ("product", "product_batch"):
        #  duoc-CR-902, 904: soạn lại từ đầu + đi qua service của trang Thêm sản phẩm (tự kiểm quyền, trùng mã, nhật ký).
        from app.modules.assistant.tools import product_batch_tool, product_draft_confirm

        confirm = product_draft_confirm.confirm_product_draft if kind == "product" else product_batch_tool.confirm_product_batch
        try:
            out = confirm(db, user, draft)
        except HTTPException as e:
            db.rollback()
            raise DraftError(str(e.detail)) from None
        return out["code"], out["id"]
    if kind in MASTER_KINDS:
        #  duoc-CR-903: dựng lại từ đầu + đi qua service của từng màn (tự kiểm quyền, trùng, nhật ký).
        from app.modules.assistant.tools import master_draft_tool

        try:
            out = master_draft_tool.confirm_master_draft(db, user, kind, draft)
        except HTTPException as e:
            db.rollback()
            raise DraftError(str(e.detail)) from None
        return out["code"], out["id"]
    _check_permission(db, user, kind)
    if kind == "work_plan":
        _hold_plan_for_review(db, user, draft)          # kh-AI1-3: công tắc duyệt bật → dừng ở đây, chưa tạo việc
    try:
        if kind == "leave":
            code, oid = _create_leave(db, user, draft)
        elif kind == "ticket":
            code, oid = _create_ticket(db, user, draft)
        elif kind == "survey":
            code, oid = _create_survey(db, user, draft)
        elif kind == "work_task":
            code, oid = _create_work_task(db, user, draft)
        elif kind == "work_plan":
            from app.modules.ai_plan import service as ai_plan

            code, oid = ai_plan.create_direct(db, user, draft)     # như bao-CR-616 + ghi đề xuất "Tạo thẳng" (kh-AI1-3)
        elif kind == "vehicle_booking":
            code, oid = _create_vehicle_booking(db, user, draft)
        elif kind == "seal_request":
            code, oid = _create_seal_request(db, user, draft)
        elif kind == "leave_comp":
            code, oid = _create_leave_comp(db, user, draft)
        elif kind == "payment":
            reqs = _create_payment(db, user, draft)
        else:
            code, oid = _create_purchase(db, user, draft)
    except HTTPException as e:
        db.rollback()
        raise DraftError(str(e.detail)) from None
    except (ValueError, TypeError) as e:
        db.rollback()
        raise DraftError(f"Bản nháp chưa đủ dữ liệu: {str(e)[:300]}") from None
    if kind == "payment":
        #  Một bản nháp có thể tách nhiều phiếu (mỗi cặp NCC + công ty một phiếu): ghi sổ từng phiếu, trả các mã nối
        #  bằng dấu phẩy + id phiếu đầu (đường cổng B chỉ chở một cặp mã / id).
        for r in reqs:
            log_change(db, user, kind, r.id, r.code, ChangeAction.CREATE, f"Tạo {LABELS[kind]} {r.code}", None, source)
        return ", ".join(r.code for r in reqs), int(reqs[0].id)
    log_change(db, user, kind, oid, code, ChangeAction.CREATE, f"Tạo {LABELS[kind]} {code}", None, source)
    return code, oid


def _create_payment(db: Session, user, draft: dict) -> list:
    """ai-CR-236 — tạo YCTT NHÁP từ bản nháp `draft_payment_request`, dựng đúng gói dữ liệu mà form web
    `/finance/payment-requests/new?payables=...&offsets=...` gửi lên `POST /api/payment-requests` (khoản nợ đã tick, số đề
    nghị = nợ còn lại trừ phần cấn trừ đề xuất, cấn trừ kẹp trong [0, nợ còn lại] như `splitLineOffset`), rồi gọi cùng
    hai hàm service mà đường API gọi. Đọc lại nợ từ DB lúc tạo — không tin số trong bản nháp."""
    from app.modules.payable.model import Payable
    from app.modules.payment_request import service as pr_service
    from app.modules.payment_request.schema import LineIn, PRequestCreate

    raw = draft.get("payable_ids") if isinstance(draft.get("payable_ids"), list) else []
    ids = list(dict.fromkeys(int(i) for i in raw if str(i).isdigit() and int(i) > 0))[:200]
    if not ids:
        raise DraftError("Bản nháp chưa có khoản công nợ nào — gọi draft_payment_request để chọn khoản nợ rồi xác nhận lại.")
    pr_service.ensure_payables_in_scope(db, user, ids)           # 403 như web → DraftError ở `create`
    found = {p.id: p for p in db.query(Payable).filter(Payable.id.in_(ids)).all()}
    rows = [found[i] for i in ids if i in found and found[i].status != "paid" and float(found[i].remaining or 0) > 0]
    if not rows:
        raise DraftError("Các khoản trong bản nháp không còn khoản nào còn phải trả (đã tất toán hoặc không còn) — "
                         "tra lại bằng payable_lookup rồi soạn nháp mới. Chưa tạo gì.")
    no_company = [p.po_code or f"#{p.id}" for p in rows if not int(p.company_id or 0)]
    if no_company:
        raise DraftError(f"Khoản công nợ {', '.join(no_company[:5])} chưa gắn công ty nhận hóa đơn nên phiếu không biết "
                         "đứng tên công ty nào — hỏi người dùng, hoặc bỏ các khoản đó khỏi bản nháp. Chưa tạo gì.")
    offsets: dict[int, float] = {}
    for k, v in (draft.get("offsets") or {}).items() if isinstance(draft.get("offsets"), dict) else ():
        if str(k).isdigit() and isinstance(v, (int, float)) and v > 0:
            offsets[int(k)] = float(v)
    lines = []
    for p in rows:
        remaining = max(0.0, float(p.remaining or 0))         # form web: `row.remaining`
        offset = round(min(offsets.get(p.id, 0.0), remaining), 2)
        lines.append(LineIn(payable_id=p.id, po_code=p.po_code or "", invoice_no=p.invoice_no or "", invoice_date="",
                            amount=round(remaining - offset, 2), offset_amount=offset))
    data = PRequestCreate(request_date=now_local().date().isoformat(), note="", payment_method="transfer", prepay=0,
                          supplier_code=rows[0].supplier_code or "", company_id=0,
                          source_type=rows[0].source_type or "goods", lines=lines)
    return pr_service.create_requests(db, data, user.id)


def _hold_plan_for_review(db: Session, user, draft: dict) -> None:
    """kh-AI1-3 (doc/erp/tai-lieu-ai/22 §5.2): công tắc `ai_plan_review_enabled` BẬT thì kế hoạch AI soạn chỉ được lưu
    thành đề xuất Chờ duyệt — người hỏi mở màn duyệt, sửa, bấm Duyệt mới tạo việc. Báo bằng DraftError để bot / cổng MCP
    giữ nguyên luồng hiện có (bot đóng băng tính năng — không đổi câu chữ hay nút của bot). Tắt thì không làm gì."""
    from app.modules.ai_plan import service as ai_plan

    if not ai_plan.review_enabled():
        return
    try:
        row = ai_plan.submit_for_review(db, user, draft)
    except ai_plan.PlanInvalid as e:
        db.rollback()
        raise DraftError(f"Bản nháp kế hoạch chưa hợp lệ: {'; '.join(e.messages[:5])}") from None
    #  DraftKept: đề xuất ĐÃ lưu (`submit_for_review` commit) — cổng MCP giữ dấu, gọi lại không ra đề xuất thứ hai.
    raise DraftKept(f"Kế hoạch CHƯA tạo việc: đã lưu thành đề xuất #{row.id} chờ duyệt. Mở "
                    f"{ai_plan.REVIEW_PATH.format(id=row.id)} trên ERP để xem, sửa người / giờ rồi bấm Duyệt — duyệt xong "
                    "mới tạo việc trong Dự án.", codes=f"#{row.id}", oid=row.id)


#  kh-AI2-6: phiếu đặt xe / duyệt dấu — ĐÚNG service tạo phiếu của màn web, luôn lưu Nháp (gửi duyệt là bước `submit`).
#  Service tự kiểm công ty + người duyệt (duoc-CR-681); khuôn Pydantic của form chặn độ dài / kiểu như form web.
def _create_vehicle_booking(db: Session, user, draft: dict) -> tuple[str, int]:
    from app.core.audit import record as audit_record
    from app.modules.vehicle_booking import service
    from app.modules.vehicle_booking.schema import VehicleBookingCreate

    fields = set(VehicleBookingCreate.model_fields) - {"department_id", "license_number", "license_class", "is_self_drive"}
    obj = service.create_booking(db, VehicleBookingCreate(**{k: v for k, v in draft.items() if k in fields}), user, False)
    audit_record(db, user.id, "vehicle_booking", obj.id, "create", f"Tạo yêu cầu đặt xe {obj.code} (qua AI)")
    return obj.code, obj.id


def _create_seal_request(db: Session, user, draft: dict) -> tuple[str, int]:
    from app.core.audit import record as audit_record
    from app.modules.seal_request import service
    from app.modules.seal_request.schema import SealRequestCreate

    fields = set(SealRequestCreate.model_fields) - {"department_id"}
    obj = service.create_seal_request(db, SealRequestCreate(**{k: v for k, v in draft.items() if k in fields}), user, False)
    audit_record(db, user.id, "seal_request", obj.id, "create", f"Tạo yêu cầu đóng dấu {obj.code} (qua AI)")
    return obj.code, obj.id


def _create_leave_comp(db: Session, user, draft: dict) -> tuple[str, int]:
    """duoc-CR-715 C: phiếu xin nghỉ bù bằng ĐÚNG `comp_request_service.create` của màn web — lưu Nháp; service kiểm lại
    quyền lập hộ (`ensure_can_create_for`), loại nhận ngày bù, ngày đi làm, một ngày một phiếu."""
    from app.core.audit import record as audit_record
    from app.modules.leave import comp_request_service
    from app.modules.leave.comp_request_schema import LeaveCompRequestCreate

    data = LeaveCompRequestCreate(employee_id=int(draft.get("employee_id") or 0),
                                  work_date=date.fromisoformat(str(draft.get("work_date"))),
                                  days=float(draft.get("days") or 1), reason=str(draft.get("reason") or "")[:1000])
    obj = comp_request_service.create(db, data, user)
    audit_record(db, user.id, "leave_comp_request", obj.id, "create", f"Lập phiếu nghỉ bù {obj.code} (qua AI)")
    return obj.code, obj.id


def _draft_periods(draft: dict) -> list:
    """Khoảng ngày của bản nháp (duoc-CR-683) -> `LeavePeriodItem`; nháp cũ không có `periods` -> [] để
    service dựng MỘT khoảng từ from_date/to_date như trước."""
    from app.modules.leave.schema import LeavePeriodItem

    return [LeavePeriodItem(from_date=date.fromisoformat(str(p.get("from_date"))),
                            to_date=date.fromisoformat(str(p.get("to_date") or p.get("from_date"))),
                            from_session=int(p.get("from_session") or 1), to_session=int(p.get("to_session") or 1))
            for p in draft.get("periods") or [] if isinstance(p, dict)]


def _create_leave(db: Session, user, draft: dict) -> tuple[str, int]:
    from app.core.audit import record as audit_record
    from app.modules.leave import request_service
    from app.modules.leave.schema import LeaveLineItem, LeaveRequestCreate

    data = LeaveRequestCreate(
        lines=[LeaveLineItem(leave_type_id=int(ln.get("leave_type_id") or 0), days=float(ln.get("days") or 0))
               for ln in draft.get("lines") or []],
        from_date=date.fromisoformat(str(draft.get("from_date"))),
        to_date=date.fromisoformat(str(draft.get("to_date") or draft.get("from_date"))),
        from_session=int(draft.get("from_session") or 1), to_session=int(draft.get("to_session") or 1),
        periods=_draft_periods(draft),
        from_time=_as_time(draft.get("from_time")), to_time=_as_time(draft.get("to_time")),
        reason=str(draft.get("reason") or "")[:1000], contact_phone=str(draft.get("contact_phone") or "")[:30],
    )
    obj = request_service.create(db, data, user)
    audit_record(db, user.id, "leave_request", obj.id, "create", f"Lập đơn nghỉ phép {obj.code} (qua Telegram)")
    return obj.code, obj.id


def _create_work_task(db: Session, user, draft: dict) -> tuple[str, int]:
    """ai-CR-080: tạo việc bằng ĐÚNG `work.task_service.create_task` của web (kiểm quyền sửa dự án theo thành viên),
    rồi báo CHUÔNG cho từng người phụ trách — chuông tự chuyển sang Telegram của ai đã nối (P-01)."""
    from app.modules.notification.model import Notification
    from app.modules.user.model import User
    from app.modules.work import task_service
    from app.modules.work.membership_service import require_employee, resolve_actor
    from app.modules.work.schema import TaskCreate

    actor = resolve_actor(db, user)
    require_employee(actor)
    pics = [int(p["employee_id"]) for p in draft.get("assignees") or [] if p.get("employee_id")]
    data = TaskCreate(list_id=int(draft.get("list_id") or 0), title=str(draft.get("title") or ""),
                      description=str(draft.get("description") or ""), due_date=str(draft.get("due_date") or ""),
                      start_date=str(draft.get("start_date") or ""), assignee_ids=pics,
                      section_id=int(draft.get("section_id") or 0) or None)      # ai-CR-181: cột kanban đã chọn
    task = task_service.create_task(db, actor, data)
    tid = int(task["id"])
    me = getattr(user, "employee_id", 0) or 0
    due = f" · hạn {draft['due_date']}" if draft.get("due_date") else ""
    for u in db.query(User).filter(User.employee_id.in_([p for p in pics if p != me] or [-1])):
        db.add(Notification(user_id=u.id, title=f"Việc mới: {data.title}"[:255],
                            body=f"Bạn được giao việc \"{data.title}\" ở dự án {draft.get('list_name', '')}{due}.",
                            link=f"/project/tasks/{tid}", is_read=False))
    db.commit()
    return f"việc #{tid}", tid


def _create_ticket(db: Session, user, draft: dict) -> tuple[str, int]:
    from app.core.auth import get_perm_profile
    from app.modules.ticket import service as ticket_service
    from app.modules.ticket.controller import _notify, _support_users
    from app.modules.ticket.schema import TicketCreate

    subject = str(draft.get("subject") or "").strip()
    if not subject:
        raise DraftError("Phiếu hỗ trợ chưa có chủ đề.")
    data = TicketCreate(subject=subject, department=str(draft.get("department") or ""),
                        priority=str(draft.get("priority") or "normal"), body=str(draft.get("body") or ""),
                        company_id=get_perm_profile(db, user).get("company_id") or 0)
    t = ticket_service.create_ticket(db, data, user.id, requester_emp_id=getattr(user, "employee_id", 0) or 0)
    #  Đường API của web báo nhóm hỗ trợ ngay sau khi tạo — thiếu bước này là không ai biết có phiếu.
    _notify(db, _support_users(db), f"{t.code} — Phiếu hỗ trợ mới", f"Có phiếu hỗ trợ mới: {t.subject}",
            f"/tickets/{t.id}", user.id, None, doc_code=t.code)
    return t.code, t.id


def _create_survey(db: Session, user, draft: dict) -> tuple[str, int]:
    from app.core.auth import get_perm_profile
    from app.modules.survey_request import service as sr_service
    from app.modules.survey_request.schema import SurveyRequestCreate, SurveyRequestLineIn

    keys = set(SurveyRequestLineIn.model_fields)
    header = _header(db, user)
    if draft.get("company_id"):
        header["company_id"] = int(draft["company_id"])
    lines = [SurveyRequestLineIn(**{k: v for k, v in ln.items() if k in keys}) for ln in draft.get("lines") or []]
    if not lines:
        raise DraftError("Yêu cầu báo giá chưa có dòng nào.")
    data = SurveyRequestCreate(**header, purpose=str(draft.get("purpose") or ""),
                               note=str(draft.get("note") or ""), lines=lines)
    s = sr_service.create_sr(db, data, user.id, user, get_perm_profile(db, user))
    return s.code, s.id


def _create_purchase(db: Session, user, draft: dict) -> tuple[str, int]:
    from app.core.auth import user_has_permission
    from app.modules.purchase_request import service as pr_service
    from app.modules.purchase_request.schema import PRCreate, PRItemIn

    keys = set(PRItemIn.model_fields)
    items = []
    for ln in draft.get("lines") or []:
        if not str(ln.get("product_name") or "").strip():
            raise DraftError("Có dòng chưa có tên hàng.")
        if not float(ln.get("qty") or 0) > 0:
            raise DraftError(f"Dòng \"{ln.get('product_name')}\" chưa có số lượng.")
        items.append(PRItemIn(**{k: v for k, v in ln.items() if k in keys}))
    if not items:
        raise DraftError("Yêu cầu mua hàng chưa có dòng nào.")
    header = _header(db, user)
    if draft.get("company_id"):
        header["company_id"] = int(draft["company_id"])
    data = PRCreate(**header, purpose=str(draft.get("purpose") or ""), note=str(draft.get("note") or ""),
                    need_date=str(draft.get("need_date") or ""), items=items)
    pr = pr_service.create_pr(db, data, user.id, user_has_permission(db, user, "supplier", "write"))
    return pr.code, pr.id


# ---------------------------------------------------------------------------
# Gửi duyệt ngay sau khi tạo — "tạo và gửi duyệt" (ai-CR-047)
# ---------------------------------------------------------------------------
#  Phiếu hỗ trợ không có bước duyệt (tạo là tới nhóm hỗ trợ) nên không nằm đây.
SUBMITTABLE = ("leave", "survey", "purchase", "vehicle_booking", "leave_comp")   # duyệt dấu cần tệp đính kèm → gửi trên web
#  Quyền mà đường API gửi duyệt của web đòi (`require(...)` ở controller).
_SUBMIT_ACTION = {"leave": "write", "survey": "read", "purchase": "read", "vehicle_booking": "write", "leave_comp": "write"}


def missing_for_submit(kind: str, draft: dict) -> str:
    """Luật "bắt buộc khi GỬI DUYỆT" mà web chỉ kiểm ở giao diện (`procurement/utils/required-fields.ts`):
    backend `submit_pr` / `submit_` không chặn gì, nên bot phải tự kiểm — không thì chat là cửa lách luật.
    Trả câu báo lỗi đầu tiên, rỗng nếu gửi được. Đơn nghỉ phép thì backend tự kiểm (quỹ phép, trùng ngày)."""
    if kind == "purchase":
        lines = [ln for ln in draft.get("lines") or [] if str(ln.get("product_name") or "").strip()]
        codes = [str(ln.get("product_code") or "").strip() for ln in lines if str(ln.get("product_code") or "").strip()]
        dup = sorted({c for c in codes if codes.count(c) > 1})
        if dup:
            return f"Mã hàng bị trùng: {', '.join(dup)}."
        for ln in lines:
            missing = [label for label, ok in (("Số lượng mua", float(ln.get("qty") or 0) > 0),
                                               ("Kho nhận", bool(str(ln.get("warehouse") or "").strip())),
                                               ("Ngày cần hàng", bool(str(ln.get("required_date") or "").strip())))
                       if not ok]
            if missing:
                return f"Sản phẩm **{ln.get('product_name')}** còn thiếu: {', '.join(missing)}."
    if kind == "vehicle_booking":
        #  duoc-CR-681: Công ty + Người phê duyệt bắt buộc khi GỬI DUYỆT (giao diện chặn, backend chỉ kiểm hợp lệ).
        if not int(draft.get("first_approver_id") or 0):
            return "Còn thiếu Người phê duyệt."
        if not int(draft.get("company_id") or 0):
            return "Còn thiếu Công ty."
    if kind == "survey":
        if not str(draft.get("purpose") or "").strip():
            return "Còn thiếu Mục đích khảo sát."
        for i, ln in enumerate(draft.get("lines") or [], 1):
            if not str(ln.get("item_group") or "").strip():
                return f"Dòng {i} còn thiếu: Phân loại."
    return ""


def submit(db: Session, user, kind: str, obj_id: int, source: int = 0) -> None:
    """Gửi duyệt bằng ĐÚNG hàm của đường API web (trình bộ máy duyệt, giữ chỗ quỹ phép, chốt cờ đơn gấp,
    báo trưởng bộ phận…), chạy luôn các tác vụ nền nó xếp (email, đẩy thông báo). Ném DraftError."""
    from fastapi import BackgroundTasks, HTTPException

    from app.core.auth import user_has_permission
    from app.modules.assistant.change_model import ChangeAction

    if kind not in SUBMITTABLE:
        raise DraftError(f"{LABELS.get(kind, kind).capitalize()} không có bước gửi duyệt.")
    if not user_has_permission(db, user, ENTITIES[kind], _SUBMIT_ACTION[kind]):
        raise DraftError(f"Tài khoản này không có quyền gửi duyệt {LABELS[kind]}.")
    doc = _doc_of(db, kind, obj_id)
    before = {"status": str(doc.status)} if doc is not None else None
    code = (getattr(doc, "code", "") or f"#{obj_id}") if doc is not None else f"#{obj_id}"
    tasks = BackgroundTasks()
    try:
        if kind == "leave":
            from app.modules.leave import request_controller
            request_controller.submit_request(obj_id, db=db, user=user)
        elif kind == "survey":
            from app.modules.survey_request import controller as sr_controller
            sr_controller.submit_(obj_id, tasks, db=db, user=user)
        elif kind == "leave_comp":
            from app.modules.leave import comp_request_controller
            comp_request_controller.submit_request(obj_id, db=db, user=user)
        elif kind == "vehicle_booking":
            from app.modules.vehicle_booking import controller as vb_controller
            from app.modules.vehicle_booking.schema import VehicleBookingUpdate
            vb_controller.update_booking(obj_id, VehicleBookingUpdate(), tasks, submit=True, db=db, user=user)
        else:
            from app.modules.purchase_request import controller as pr_controller
            pr_controller.submit_pr(obj_id, tasks, db=db, user=user)
    except HTTPException as e:
        db.rollback()
        raise DraftError(str(e.detail)) from None
    for task in tasks.tasks:
        try:
            task.func(*task.args, **task.kwargs)
        except Exception:  # noqa: BLE001 — email / thông báo đẩy hỏng không làm hỏng phiếu đã gửi duyệt
            import logging
            logging.getLogger("app.agent_hub").exception("agent_hub: tác vụ nền sau gửi duyệt hỏng")
    #  ai-CR-182: ghi sổ (SUBMIT không hoàn tác tự động — chỉ để người dùng thấy bot đã gửi phiếu nào).
    log_change(db, user, kind, obj_id, code, ChangeAction.SUBMIT, f"Gửi duyệt {LABELS[kind]} {code}", before, source)


# ---------------------------------------------------------------------------
# Thông tin phiếu vừa tạo (ai-CR-049) — đọc lại từ CHÍNH bản ghi, không từ bản nháp
# ---------------------------------------------------------------------------
_DOC_STATUS = {"draft": "Nháp", "submitted": "Chờ duyệt", "approved": "Đã duyệt", "rejected": "Bị trả lại",
               "processing": "Đang xử lý", "survey_done": "Đã khảo sát", "cancelled": "Đã hủy"}
_TICKET_STATUS = {"open": "Mới", "in_progress": "Đang xử lý", "answered": "Đã trả lời", "closed": "Đã đóng"}


def _vn_num(value: float) -> str:
    """0.5 -> "0,5": số lẻ viết theo kiểu Việt."""
    return f"{value:g}".replace(".", ",")


def created_details(db: Session, kind: str, oid: int) -> list[str]:
    """Các dòng thông tin của phiếu vừa tạo / vừa gửi duyệt, đọc từ DB (trạng thái thật sau gửi duyệt)."""
    if kind == "po_receipt":
        from app.modules.assistant.tools import po_receipt_tool

        return po_receipt_tool.created_details(db, oid)
    if kind == "supplier_quote":
        from app.modules.assistant.tools import supplier_quote_tool

        return supplier_quote_tool.created_details(db, oid)
    if kind == "stock_doc":
        from app.modules.assistant.tools import stock_draft_tool

        return stock_draft_tool.created_details(db, oid)
    if kind == "product":
        from app.modules.assistant.tools import product_draft_confirm

        return product_draft_confirm.created_details(db, oid)
    if kind in MASTER_KINDS:
        from app.modules.assistant.tools import master_draft_tool

        return master_draft_tool.created_details(db, kind, oid)
    if kind == "work_plan":
        from app.modules.work import plan_service

        return plan_service.details(db, oid)
    if kind == "work_task":
        from app.modules.employee.model import Employee
        from app.modules.work.model import WorkList
        from app.modules.work.task_model import WorkTask, WorkTaskAssignee

        t = db.get(WorkTask, oid)
        if t is None:
            return []
        lst = db.get(WorkList, t.list_id)
        pic_ids = [a.employee_id for a in db.query(WorkTaskAssignee).filter(WorkTaskAssignee.task_id == oid)]
        names = [e.full_name for e in db.query(Employee).filter(Employee.id.in_(pic_ids or [-1]))]
        out = [f"Việc: {t.title}", f"Dự án: {lst.name if lst else '?'}",
               f"Người phụ trách: {', '.join(names) or '(chưa giao ai)'} — đã báo chuông"]
        if t.due_date:
            out.append(f"Hạn: {t.due_date}")
        return out
    if kind == "leave":
        from app.modules.leave.constants import LEAVE_REQUEST_STATUS_LABELS, LEAVE_SESSION_LABELS
        from app.modules.leave.request_model import LeaveRequest, LeaveRequestLine
        from app.modules.leave.request_serializer import names_of, type_names

        obj = db.get(LeaveRequest, oid)
        if obj is None:
            return []
        types = type_names(db)
        lines = db.query(LeaveRequestLine).filter(LeaveRequestLine.request_id == oid).all()
        from app.modules.leave.period_spans import period_text
        from app.modules.leave.request_periods import periods_of

        periods = periods_of(db, obj)
        span = obj.from_date.strftime("%d/%m/%Y")
        if obj.to_date != obj.from_date:
            span += f" → {obj.to_date.strftime('%d/%m/%Y')}"
        sessions = LEAVE_SESSION_LABELS.get(obj.from_session, "")
        if obj.to_session != obj.from_session:
            sessions += f" → {LEAVE_SESSION_LABELS.get(obj.to_session, '')}"
        when = (f"{period_text(periods)} ({len(periods)} khoảng)" if len(periods) > 1
                else f"{span} ({sessions.lower()})")
        return [f"Mã: {obj.code} · Trạng thái: {LEAVE_REQUEST_STATUS_LABELS.get(obj.status, '?')}",
                f"Người nghỉ: {names_of(db, {obj.employee_id}).get(obj.employee_id, '')}",
                f"Ngày nghỉ: {when} · {_vn_num(obj.total_days)} ngày",
                "Loại: " + (", ".join(f"{types.get(ln.leave_type_id, '?')} {_vn_num(ln.days)} ngày" for ln in lines) or "?"),
                f"Lý do: {obj.reason or '(trống)'}"]
    if kind == "leave_comp":
        from app.modules.leave.comp_request_model import LeaveCompRequest
        from app.modules.leave.constants import LEAVE_COMP_STATUS_LABELS
        from app.modules.leave.request_serializer import names_of

        obj = db.get(LeaveCompRequest, oid)
        if obj is None:
            return []
        return [f"Mã: {obj.code} · Trạng thái: {LEAVE_COMP_STATUS_LABELS.get(obj.status, '?')}",
                f"Người đi làm: {names_of(db, {obj.employee_id}).get(obj.employee_id, '')}",
                f"Ngày đi làm: {obj.work_date:%d/%m/%Y} · xin nghỉ bù {_vn_num(obj.days)} ngày",
                f"Lý do: {obj.reason or '(trống)'}"]
    if kind in ("purchase", "survey"):
        if kind == "purchase":
            from app.modules.purchase_request.model import PurchaseRequest as Model
        else:
            from app.modules.survey_request.model import SurveyRequest as Model
        obj = db.get(Model, oid)
        if obj is None:
            return []
        out = [f"Mã: {obj.code} · Trạng thái: {_DOC_STATUS.get(obj.status, obj.status)}",
               f"Người yêu cầu: {obj.requester} · Phòng: {obj.department or '(trống)'}",
               f"Mục đích: {obj.purpose or '(trống)'}"]
        if kind == "purchase" and getattr(obj, "need_date", ""):
            out.append(f"Ngày cần hàng: {obj.need_date}")
        return out
    if kind == "ticket":
        from app.modules.ticket.model import Ticket

        t = db.get(Ticket, oid)
        if t is None:
            return []
        return [f"Mã: {t.code} · Trạng thái: {_TICKET_STATUS.get(t.status, t.status)}",
                f"Chủ đề: {t.subject}", f"Ưu tiên: {t.priority}"]
    return []


# ---------------------------------------------------------------------------
# Đơn nháp của CHÍNH MÌNH: xem · dùng lại · xóa bớt (ai-CR-143 — đại ca 09/10/2026: "tạo nhiều như vậy thì ra nhiều đơn
# nháp lắm đúng không, có thể tận dụng nó, hoặc anh nhắn là xóa bớt đơn nháp đi")
# ---------------------------------------------------------------------------
MINE_MAX = 30


def list_mine(db: Session, user, limit: int = MINE_MAX) -> list[dict]:
    """Phiếu đang NHÁP do chính người này lập: đơn nghỉ phép · YCMH · YCBG. Mới nhất trước."""
    from app.modules.leave.constants import LR_DRAFT
    from app.modules.leave.request_model import LeaveRequest
    from app.modules.purchase_request.model import PurchaseRequest
    from app.modules.survey_request.model import SurveyRequest

    from app.modules.leave.period_spans import header_period, period_text, periods_by_request

    uid = int(getattr(user, "id", 0) or 0)
    out: list[dict] = []
    leaves = (db.query(LeaveRequest).filter(LeaveRequest.created_by == uid, LeaveRequest.status == LR_DRAFT,
                                            LeaveRequest.is_deleted.is_(False))
              .order_by(LeaveRequest.id.desc()).limit(limit).all())
    all_periods = periods_by_request(db, [r.id for r in leaves])   # 1 truy vấn cho cả danh sách
    for r in leaves:
        periods = all_periods.get(r.id) or [header_period(r)]
        if len(periods) > 1:
            span = period_text(periods)
        else:
            span = f"{r.from_date:%d/%m}" + (f"–{r.to_date:%d/%m}" if r.to_date and r.to_date != r.from_date else "")
        out.append({"kind": "leave", "id": r.id, "code": r.code or f"#{r.id}",
                    "title": f"Nghỉ {span} · {(r.reason or '').strip()[:60] or 'chưa có lý do'}",
                    "from_date": r.from_date.isoformat() if r.from_date else "",
                    "to_date": r.to_date.isoformat() if r.to_date else "",
                    #  Từng khoảng thật (bao ngoài `from_date`/`to_date` nuốt cả khe giữa các khoảng).
                    "periods": [{"from_date": p.from_date.isoformat(), "to_date": p.to_date.isoformat()}
                                for p in periods],
                    "created_at": r.created_at})
    for r in (db.query(PurchaseRequest).filter(PurchaseRequest.created_by == uid, PurchaseRequest.status == "draft",
                                               PurchaseRequest.is_deleted.is_(False))
              .order_by(PurchaseRequest.id.desc()).limit(limit)):
        out.append({"kind": "purchase", "id": r.id, "code": r.code or f"#{r.id}",
                    "title": (r.purpose or "").strip()[:80] or "YCMH chưa có mục đích", "created_at": r.created_at})
    for r in (db.query(SurveyRequest).filter(SurveyRequest.created_by == uid, SurveyRequest.status == "draft",
                                             SurveyRequest.is_deleted.is_(False))     # ai-CR-170
              .order_by(SurveyRequest.id.desc()).limit(limit)):
        out.append({"kind": "survey", "id": r.id, "code": r.code or f"#{r.id}",
                    "title": (r.purpose or "").strip()[:80] or "YCBG chưa có mục đích", "created_at": r.created_at})
    out.sort(key=lambda x: (x["created_at"] is not None, x["created_at"]), reverse=True)
    for x in out:
        x["created_at"] = x["created_at"].isoformat() if x["created_at"] else ""
    return out[:limit]


def same_days_leave(mine: list[dict], draft: dict) -> dict | None:
    """Đơn nghỉ NHÁP của mình trùng khoảng ngày với bản nháp mới → dùng lại đơn đó thay vì lập đơn thứ hai."""
    spans = [(str(p.get("from_date") or ""), str(p.get("to_date") or p.get("from_date") or ""))
             for p in draft.get("periods") or [] if isinstance(p, dict)]
    if not spans:
        spans = [(str(draft.get("from_date") or ""), str(draft.get("to_date") or draft.get("from_date") or ""))]
    for x in mine:
        if x["kind"] != "leave" or not x.get("from_date"):
            continue
        theirs = [(p["from_date"], p["to_date"]) for p in x.get("periods") or []] or [(x["from_date"], x.get("to_date") or "")]
        #  Khe giữa hai khoảng KHÔNG tính trùng: so từng khoảng với từng khoảng.
        if any(a <= d_hi and d_lo <= b for d_lo, d_hi in spans for a, b in theirs):
            return x
    return None


def update_leave(db: Session, user, oid: int, draft: dict, source: int = 0) -> str:
    """Ghi bản nháp mới ĐÈ lên đơn nghỉ nháp cũ của chính mình (bằng đúng `request_service.update` của web)."""
    from fastapi import HTTPException

    from app.core.audit import record as audit_record
    from app.modules.assistant import change_service
    from app.modules.leave import request_service
    from app.modules.leave.constants import LR_DRAFT
    from app.modules.leave.request_model import LeaveRequest
    from app.modules.leave.schema import LeaveLineItem, LeaveRequestUpdate

    obj = db.get(LeaveRequest, int(oid))
    if obj is None or obj.is_deleted or obj.created_by != int(user.id) or obj.status != LR_DRAFT:
        raise DraftError("Đơn nháp đó không còn (đã gửi duyệt hoặc đã xóa).")
    _check_permission(db, user, "leave")
    before = change_service.snapshot(db, "leave_request", obj)
    try:
        data = LeaveRequestUpdate(
            lines=[LeaveLineItem(leave_type_id=int(ln.get("leave_type_id") or 0), days=float(ln.get("days") or 0))
                   for ln in draft.get("lines") or []],
            from_date=date.fromisoformat(str(draft.get("from_date"))),
            to_date=date.fromisoformat(str(draft.get("to_date") or draft.get("from_date"))),
            from_session=int(draft.get("from_session") or 1), to_session=int(draft.get("to_session") or 1),
            periods=_draft_periods(draft) or None,
            from_time=_as_time(draft.get("from_time")), to_time=_as_time(draft.get("to_time")),
            reason=str(draft.get("reason") or "")[:1000], contact_phone=str(draft.get("contact_phone") or "")[:30],
        )
        obj = request_service.update(db, obj, data, user)
    except (ValueError, TypeError) as e:
        db.rollback()
        raise DraftError(f"Bản nháp có khoảng ngày không hợp lệ: {e}") from None
    except HTTPException as e:
        db.rollback()
        raise DraftError(str(e.detail)) from None
    audit_record(db, user.id, "leave_request", obj.id, "update", f"Sửa đơn nghỉ phép nháp {obj.code} (qua Telegram)")
    log_change(db, user, "leave", obj.id, obj.code, change_service.ChangeAction.REUSE,
               f"Sửa đè đơn nghỉ phép nháp {obj.code} (trùng ngày)", before, source)
    return obj.code


REUSE_KINDS = ("purchase", "survey")
REUSE_MODES = ("append", "replace")
REUSE_OFFER_MAX = 5


def same_kind_drafts(mine: list[dict], kind: str) -> list[dict]:
    """ai-CR-156: phiếu nháp CÙNG LOẠI của mình (YCMH / YCBG) để đưa lên thẻ nháp mới — mới nhất trước."""
    if kind not in REUSE_KINDS:
        return []
    return [x for x in mine if x.get("kind") == kind][:REUSE_OFFER_MAX]


def _line_key(kind: str, ln) -> tuple:
    get = (lambda k: ln.get(k)) if isinstance(ln, dict) else (lambda k: getattr(ln, k, None))
    name = get("product_name") if kind == "purchase" else get("requirement_detail")
    qty = get("qty") if kind == "purchase" else get("request_qty")
    unit = get("unit") if kind == "purchase" else get("uom")
    return (" ".join(str(name or "").lower().split()), float(qty or 0), str(unit or "").strip().lower())


def update_doc_draft(db: Session, user, kind: str, oid: int, draft: dict, mode: str, source: int = 0) -> dict:
    """ai-CR-156: dùng lại phiếu NHÁP YCMH / YCBG của chính mình thay vì lập phiếu mới.

    `append` = thêm các dòng của bản nháp mới vào phiếu cũ (dòng y hệt tên + số lượng + đơn vị thì bỏ qua, tránh nhắn
    lại một yêu cầu thành hai dòng), đầu phiếu giữ nguyên, chỉ điền ô đang trống. `replace` = thay cả đầu phiếu lẫn
    dòng hàng bằng bản mới (phiếu giữ mã cũ). Ghi bằng đúng `update_pr` / `update_sr` của form. Trả {code, skipped}."""
    from fastapi import HTTPException

    from app.core.audit import record as audit_record
    from app.core.auth import get_perm_profile, user_has_permission
    from app.modules.assistant import change_service
    from app.modules.assistant.tools.update_tool import _row_to_input

    if kind not in REUSE_KINDS or mode not in REUSE_MODES:
        raise DraftError("Chỉ dùng lại được phiếu nháp YCMH hoặc YCBG.")
    if kind == "purchase":
        from app.modules.purchase_request import service as svc
        from app.modules.purchase_request.model import PurchaseRequest as model
        from app.modules.purchase_request.schema import PRItemIn as line_cls
        from app.modules.purchase_request.schema import PRUpdate as update_cls
    else:
        from app.modules.survey_request import service as svc
        from app.modules.survey_request.model import SurveyRequest as model
        from app.modules.survey_request.schema import SurveyRequestLineIn as line_cls
        from app.modules.survey_request.schema import SurveyRequestUpdate as update_cls
    obj = db.get(model, int(oid))
    if obj is None or getattr(obj, "is_deleted", False) or obj.created_by != int(user.id) or obj.status != "draft":
        raise DraftError("Phiếu nháp đó không còn (đã gửi duyệt hoặc đã xóa).")
    if not user_has_permission(db, user, ENTITIES[kind], "write"):
        raise DraftError(f"Tài khoản này không có quyền sửa {LABELS[kind]}.")
    keys = set(line_cls.model_fields) - {"id"}
    new_lines = [line_cls(**{k: v for k, v in ln.items() if k in keys}) for ln in draft.get("lines") or []]
    if not new_lines:
        raise DraftError(f"{LABELS[kind]} nháp mới chưa có dòng nào.")
    if kind == "purchase":
        old_rows = svc.items_of(db, obj.id)
    else:
        old_rows = svc.lines_of(db, obj.id)
    before = change_service.snapshot(db, ENTITIES[kind], obj)       # ai-CR-182: đầu phiếu + dòng trước khi dùng lại
    skipped = 0
    if mode == "append":
        lines = [_row_to_input(line_cls, r) for r in old_rows]
        seen = {_line_key(kind, r) for r in old_rows}
        for ln in new_lines:
            if _line_key(kind, ln) in seen:
                skipped += 1
                continue
            lines.append(ln)
        header = {k: str(draft.get(k) or "") for k in ("purpose", "note") if not (getattr(obj, k, "") or "").strip()
                  and str(draft.get(k) or "").strip()}
    else:
        lines = new_lines
        header = {k: str(draft.get(k) or "") for k in ("purpose", "note") if k in draft}
        if kind == "purchase" and draft.get("need_date"):
            header["need_date"] = str(draft["need_date"])
    try:
        if kind == "purchase":
            svc.update_pr(db, obj.id, update_cls(**header, items=lines), user.id)
        else:
            svc.update_sr(db, obj.id, update_cls(**header, lines=lines), user.id, user=user,
                          profile=get_perm_profile(db, user))
    except HTTPException as e:
        db.rollback()
        raise DraftError(str(e.detail)) from None
    how = "thêm dòng vào" if mode == "append" else "ghi đè"
    audit_record(db, user.id, ENTITIES[kind], obj.id, "update", f"{how.capitalize()} {LABELS[kind]} nháp {obj.code} (qua Telegram)")
    db.commit()
    log_change(db, user, kind, obj.id, obj.code, change_service.ChangeAction.REUSE,
               f"{how.capitalize()} {LABELS[kind]} nháp {obj.code}", before, source)
    return {"code": obj.code, "skipped": skipped}


def delete_mine(db: Session, user, items: list[dict], source: int = 0) -> dict:
    """Xóa các phiếu NHÁP do chính mình lập, bằng đúng hàm xóa của web. Phiếu không phải của mình / không còn nháp /
    thiếu quyền xóa thì bỏ qua và kể lại. Trả {deleted: [mã], skipped: [câu]}."""
    from fastapi import HTTPException

    from app.core.audit import record as audit_record
    from app.core.auth import user_has_permission
    from app.modules.assistant import change_service
    from app.modules.leave import request_service
    from app.modules.leave.constants import LR_DRAFT
    from app.modules.leave.request_model import LeaveRequest
    from app.modules.purchase_request import service as pr_service
    from app.modules.purchase_request.model import PurchaseRequest
    from app.modules.survey_request import service as sr_service
    from app.modules.survey_request.model import SurveyRequest

    uid = int(user.id)
    deleted, skipped = [], []
    for it in items[:MINE_MAX]:
        kind, oid = str(it.get("kind") or ""), int(it.get("id") or 0)
        model, ok_status = {"leave": (LeaveRequest, LR_DRAFT), "purchase": (PurchaseRequest, "draft"),
                            "survey": (SurveyRequest, "draft")}.get(kind, (None, None))
        obj = db.get(model, oid) if model is not None else None
        if obj is None or getattr(obj, "is_deleted", False) or obj.created_by != uid or obj.status != ok_status:
            skipped.append(f"{kind} #{oid}: không phải phiếu nháp của anh/chị")
            continue
        if not user_has_permission(db, user, ENTITIES[kind], "delete"):
            skipped.append(f"{obj.code}: tài khoản không có quyền xóa {LABELS[kind]}")
            continue
        code = obj.code or f"#{oid}"
        before = change_service.snapshot(db, ENTITIES[kind], obj)   # ai-CR-182: ảnh để hoàn tác xóa
        try:
            if kind == "leave":
                request_service.soft_delete(db, obj, user)
            elif kind == "purchase":
                pr_service.delete_pr(db, oid, uid)
            else:
                sr_service.delete_sr(db, oid, uid)
        except HTTPException as e:
            db.rollback()
            skipped.append(f"{code}: {e.detail}")
            continue
        audit_record(db, uid, ENTITIES[kind], oid, "delete", f"Xóa {LABELS[kind]} nháp {code} (qua Telegram)")
        log_change(db, user, kind, oid, code, change_service.ChangeAction.DELETE, f"Xóa {LABELS[kind]} nháp {code}",
                   before, source)
        deleted.append(code)
    db.commit()
    return {"deleted": deleted, "skipped": skipped}
