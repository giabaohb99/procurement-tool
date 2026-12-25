"""ĐMH — tạo, sửa, sao chép, xóa đơn; khóa sửa sau duyệt; đổi trạng thái, bỏ duyệt, mở lại (bao-CR-715 tách từ
service.py).
"""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.base_model import mark_deleted
from app.core.central_purchasing import normalize_handler_dept_id
from app.core.status_codes import PO_DOCUMENT_STATUS
from app.modules.department.service import sync_department_ref
from app.modules.employee.service import sync_employee_ref
from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine

from .model import DEFAULT_CURRENCY, OrderType, POItem, PurchaseOrder
from .schema import POCreate, POUpdate
from app.modules.product_price.ledger_sync_service import sync_po_price_ledger   # duoc-CR-784: sổ giá
from app.modules.purchase_history.service import sync_po_history_safe   # bao-CR-790: lịch sử mua hàng từ lúc nhận hàng
from .base_service import (ENTITY, PROG_CANCELLED, PROG_COMPLETED, _sync_pr, get_po, items_of, rate_of,
                           sync_urgent_group)
from .item_service import _save_items, fill_blank_invoice_name
from .delivery_service import recompute_effects
from .import_cost_service import block_delete_paid_import_cost, import_costs_of, sync_import_cost_payables
from .cost_save_service import _save_import_costs
from .progress_service import PROGRESS_ORDER, apply_auto_progress


# Các cột dòng hàng được sao chép khi Nhân bản (KHÔNG copy số đã nhận / lần giao / trạng thái;
# KHÔNG copy Số hóa đơn / Ngày hóa đơn — chứng từ riêng từng đơn, phải nhập lại ở bản sao)
_ITEM_COPY_FIELDS = ["product_code", "product_name", "invoice_name", "item_group", "spec",
                     "fg_code", "fg_name", "supplier_ready", "required_date", "unit",
                     "qty_request", "qty_order", "price", "vat", "warehouse_code", "note",
                     "currency", "exchange_rate", "weight_kg", "dimension"]


def copy_po(db: Session, pid: int, user_id: int) -> PurchaseOrder:
    """Nhân bản đơn thành 1 đơn Nháp mới: giữ dòng hàng, bỏ lần giao/số đã nhận, reset mã/MISA/trạng thái."""
    src = get_po(db, pid)
    po = PurchaseOrder(
        code="", misa_code="", pr_code=src.pr_code, survey_code=src.survey_code,
        company_id=src.company_id, supplier_code=src.supplier_code, supplier_name=src.supplier_name,
        department=src.department, department_id=src.department_id,
        # bao-CR-414: bản sao giữ phòng được nhờ; bao-CR-524: `0` cũ → phòng thu mua mặc định
        handler_dept_id=normalize_handler_dept_id(db, src.handler_dept_id),
        nspt=src.nspt, nspt_id=src.nspt_id, order_date=src.order_date, vat_rate=src.vat_rate,
        payment_terms=src.payment_terms, is_urgent=src.is_urgent, note=src.note,
        status="draft", created_by=user_id, updated_by=user_id,
        # bao-CR-319: nhân bản giữ loại đơn + tiền tệ; KHÔNG chép số tờ khai hải quan,
        # cũng KHÔNG chép bảng chi phí nhập khẩu (mỗi lô hàng một tờ khai và một bộ hóa
        # đơn cước riêng — chép sang là gán chứng từ của lô này cho lô khác).
        order_type=src.order_type or int(OrderType.DOMESTIC),
        currency=(src.currency or "").strip() or DEFAULT_CURRENCY,
        exchange_rate=rate_of(src),
        # bao-CR-321: điều khoản in đi theo NCC nên nhân bản giữ nguyên
        inspection_days=src.inspection_days or 0, return_days=src.return_days or 0,
        invoice_deadline=src.invoice_deadline or "",
    )
    sync_department_ref(db, po)     # CR-086
    sync_employee_ref(db, po, "nspt_id", "nspt")    # CR-087
    db.add(po)
    db.flush()
    po.code = f"PO{po.id:05d}"
    inv_cache: dict = {}
    for it in items_of(db, src.id):
        data = {k: getattr(it, k) for k in _ITEM_COPY_FIELDS}
        fill_blank_invoice_name(db, data, inv_cache)   # duoc-CR-663
        #  Thành tiền dòng tính theo SỐ ĐÃ NHẬN (`delivery_service._fill_item_totals`); bản sao chưa nhận gì nên 0. Trước đây ghi
        #  theo số đặt, màn đơn mua in *Đã nhận: <cả tiền đơn>* cho tới lần lưu đầu (L8-9, A1 chốt 25/12).
        data["amount"] = 0
        data["base_amount"] = 0
        db.add(POItem(po_id=po.id, created_by=user_id, updated_by=user_id, **data))
    db.commit()
    db.refresh(po)
    record(db, user_id, ENTITY, po.id, "create", f"Nhân bản từ {src.code}")
    return po


def _default_nspt(db: Session, data: POCreate, user_id: int) -> tuple[str, int]:
    """NSPT mặc định khi tạo ĐMH — trả về `(tên, id nhân sự)`:
    - Tạo TỪ YCMH (pr_code): lấy người phụ trách (assignee) của dòng trong đơn.
    - Không qua YCMH: người tạo đơn.

    CR-087: ở đây đã cầm sẵn bản ghi nhân sự nên trả luôn id, khỏi tra ngược lại theo tên
    (tra theo tên là chỗ trùng tên gây sai).
    """
    from app.modules.employee.model import Employee
    from app.modules.user.model import User
    from app.modules.purchase_request.model import PurchaseRequest, PurchaseRequestItem
    if data.pr_code:
        pr = db.query(PurchaseRequest).filter(PurchaseRequest.code == data.pr_code).first()
        if pr:
            po_codes = {(it.product_code or "").strip() for it in (data.items or []) if (it.product_code or "").strip()}
            rows = db.query(PurchaseRequestItem).filter(PurchaseRequestItem.pr_id == pr.id).all()
            emp_code = ""
            for r in rows:   # ưu tiên dòng khớp sản phẩm trong đơn
                if (r.assignee or "").strip() and (not po_codes or (r.product_code or "").strip() in po_codes):
                    emp_code = r.assignee.strip(); break
            if not emp_code:   # fallback: bất kỳ dòng nào có người phụ trách
                for r in rows:
                    if (r.assignee or "").strip():
                        emp_code = r.assignee.strip(); break
            if emp_code:
                emp = db.query(Employee).filter(Employee.code == emp_code).first()
                if emp:
                    return emp.full_name, emp.id
    u = db.query(User).filter(User.id == user_id).first()   # người tạo
    if u and u.employee_id:
        emp = db.query(Employee).filter(Employee.id == u.employee_id).first()
        if emp:
            return emp.full_name, emp.id
    return "", 0


def _ensure_pr_dispatched(db: Session, pr_code: str) -> None:
    """CR-034 — chỉ tạo được ĐMH từ YCMH ĐÃ ĐIỀU PHỐI trở đi.
    Chặn ở đây chứ không chỉ ẩn nút bên giao diện: form ĐMH cho gõ thẳng mã YCMH.
    Mã không khớp phiếu nào (dữ liệu cũ / nhập tay) thì bỏ qua, không chặn."""
    if not pr_code:
        return
    from app.modules.purchase_request.model import PurchaseRequest
    pr = db.query(PurchaseRequest).filter(PurchaseRequest.code == pr_code,
                                          PurchaseRequest.is_deleted == False).first()
    if not pr:
        return
    # Công tắc điều phối TẮT → không còn bước duyệt lần 2, phiếu "Đã duyệt" (phiếu cũ còn kẹt lại
    # từ lúc công tắc còn bật) coi như làm việc được, nếu không sẽ không ai gỡ được cho nó.
    from app.modules.purchase_request.service import dispatch_enabled
    not_actionable_statuses = ["draft", "submitted", "rejected"]
    if dispatch_enabled():
        not_actionable_statuses.append("approved")
    if pr.status in not_actionable_statuses:
        raise HTTPException(400, f"YCMH {pr_code} chưa được điều phối (chưa có nhân sự phụ trách) "
                                 f"— chưa tạo được đơn mua hàng.")
    if pr.status == "cancelled":
        raise HTTPException(400, f"YCMH {pr_code} đã bị từ chối — không tạo được đơn mua hàng.")


def _handler_dept_of_pr(db: Session, pr_code: str) -> int:
    """bao-CR-414: phòng được nhờ trên YCMH nguồn (0 nếu không có / mã không khớp phiếu nào)."""
    if not pr_code:
        return 0
    from app.modules.purchase_request.model import PurchaseRequest
    pr = db.query(PurchaseRequest).filter(PurchaseRequest.code == pr_code,
                                          PurchaseRequest.is_deleted == False).first()
    return (pr.handler_dept_id or 0) if pr else 0


def _creator_dept_id(db: Session, data: POCreate, user_id: int) -> int:
    """Phòng của người lập đơn: ô phòng ban trên form, trống thì theo hồ sơ nhân sự của tài khoản."""
    if int(data.department_id or 0):
        return int(data.department_id)
    from app.modules.employee.model import Employee
    from app.modules.user.model import User
    user = db.get(User, user_id)
    emp = db.get(Employee, int(user.employee_id or 0)) if user and user.employee_id else None
    return int(emp.department_id or 0) if emp else 0


def default_po_approver_id(db: Session, department_id: int, user_id: int) -> int:
    """bao-CR-786 — người duyệt mặc định của đơn tạo thẳng: trưởng phòng (Department.manager_id) của phòng người
    lập; 0 khi phòng chưa gán trưởng phòng hoặc chính người lập là trưởng phòng (không tự duyệt đơn mình)."""
    from app.core.approver_candidates import get_department_head_id
    from app.modules.user.model import User
    head = get_department_head_id(db, int(department_id or 0))
    user = db.get(User, user_id)
    if not head or (user and int(user.employee_id or 0) == head):
        return 0
    return head


def creator_order_defaults(db: Session, user_id: int, department_id: int = 0) -> dict:
    """bao-CR-787 — mặc định của đơn TẠO THẲNG theo người lập, dùng chung cho lúc tạo và cho màn tạo (điền sẵn):
    phòng (ô form, trống thì hồ sơ), công ty (hồ sơ, trống thì công ty của phòng), phòng xử lý (luật YCMH)."""
    from app.modules.department.model import Department
    from app.modules.employee.model import Employee
    from app.modules.purchase_request.department_service import default_handler_dept_id
    from app.modules.user.model import User
    user = db.get(User, user_id)
    emp = db.get(Employee, int(user.employee_id or 0)) if user and user.employee_id else None
    dept_id = int(department_id or 0) or (int(emp.department_id or 0) if emp else 0)
    dept = db.get(Department, dept_id) if dept_id else None
    company_id = (int(emp.company_id or 0) if emp else 0) or (int(dept.company_id or 0) if dept else 0)
    if not company_id:
        # bao-CR-788: prod 20/11/2026 cả phòng Dego Organic (28 người) và phòng của nó đều chưa gán công ty — lùi về
        # công ty của đơn mua hàng gần nhất chính người này lập (NSU012: 79/79 đơn là DEGO HOLDING).
        last = (db.query(PurchaseOrder.company_id)
                .filter(PurchaseOrder.created_by == user_id, PurchaseOrder.company_id > 0)
                .order_by(PurchaseOrder.id.desc()).first())
        company_id = int(last[0]) if last else 0
    handler = normalize_handler_dept_id(db, default_handler_dept_id(db, dept_id))
    handler_dept = db.get(Department, handler) if handler else None
    return {"department_id": dept_id, "company_id": company_id, "handler_dept_id": handler,
            "handler_dept_name": handler_dept.name if handler_dept else ""}


def _pick_handler_dept(db: Session, data: POCreate, user_id: int) -> int:
    """Phòng xử lý lúc TẠO đơn (chưa chuẩn hóa `0`).

    bao-CR-786 (đại ca chốt 20/11/2026): đơn tạo thẳng (không YCMH nguồn) mà người lập không chọn phòng thì theo
    đúng luật YCMH — người của phòng tự mua → chính phòng đó, còn lại → phòng thu mua mặc định. Chọn rõ (kể cả
    `0`) thì giữ lựa chọn.
    """
    if data.handler_dept_id:
        return int(data.handler_dept_id)
    pr_code = (data.pr_code or "").strip()
    if pr_code:
        return _handler_dept_of_pr(db, pr_code)
    if data.handler_dept_id is None:
        from app.modules.purchase_request.department_service import default_handler_dept_id
        return default_handler_dept_id(db, _creator_dept_id(db, data, user_id))
    return 0


def create_po(db: Session, data: POCreate, user_id: int) -> PurchaseOrder:
    _ensure_pr_dispatched(db, (data.pr_code or "").strip())
    nspt, nspt_id = (data.nspt or "").strip(), data.nspt_id
    if not nspt and not nspt_id:
        nspt, nspt_id = _default_nspt(db, data, user_id)
    # bao-CR-414: đơn lập từ YCMH thừa kế phòng được nhờ, trừ khi form gửi rõ.
    # bao-CR-524: không có phòng nào (đơn lẻ / YCMH cũ còn `0`) → phòng thu mua mặc định.
    handler_dept_id = normalize_handler_dept_id(db, _pick_handler_dept(db, data, user_id))
    department, department_id, approver_id = data.department, data.department_id, int(data.approver_employee_id or 0)
    company_id = data.company_id
    if not (data.pr_code or "").strip():
        # bao-CR-786: đơn tạo thẳng — bộ phận trống thì theo phòng người lập, chưa chọn người duyệt thì
        # mặc định trưởng phòng của phòng đó (trừ khi chính người lập là trưởng phòng).
        if not int(department_id or 0) and not (department or "").strip():
            department_id = _creator_dept_id(db, data, user_id)
        if not approver_id:
            approver_id = default_po_approver_id(db, int(department_id or 0), user_id)
        # bao-CR-787: công ty nhận hóa đơn trống → công ty của người lập (hồ sơ trống thì theo công ty của phòng).
        if not int(company_id or 0):
            company_id = creator_order_defaults(db, user_id, int(department_id or 0))["company_id"]
    po = PurchaseOrder(
        code=data.code or "", misa_code=data.misa_code, pr_code=data.pr_code,
        survey_code=data.survey_code, company_id=company_id, supplier_code=data.supplier_code,
        supplier_name=data.supplier_name, department=department,
        department_id=department_id, handler_dept_id=handler_dept_id, nspt=nspt, nspt_id=nspt_id,
        order_date=data.order_date, vat_rate=data.vat_rate, payment_terms=data.payment_terms,
        is_urgent=data.is_urgent, note=data.note, status="draft", created_by=user_id, updated_by=user_id,
        # bao-CR-758: người lập chọn "Trưởng phòng phê duyệt" ngay ở form TẠO (bao-CR-499) — trước đây ô
        # này bị bỏ rơi lúc tạo, mở đơn vừa tạo ra lại trống, phải chọn lại rồi Lưu thêm một lần.
        approver_employee_id=approver_id,
        order_type=data.order_type or int(OrderType.DOMESTIC),
        currency=(data.currency or "").strip() or DEFAULT_CURRENCY,
        exchange_rate=float(data.exchange_rate or 0) or 1,
        customs_decl_no=data.customs_decl_no, customs_decl_date=data.customs_decl_date,
        inspection_days=data.inspection_days or 0, return_days=data.return_days or 0,
        invoice_deadline=(data.invoice_deadline or "").strip(),
    )
    sync_department_ref(db, po)     # CR-086: neo phòng ban bằng id ngay từ lúc lập đơn
    sync_employee_ref(db, po, "nspt_id", "nspt")    # CR-087: NSPT cũng neo bằng id
    db.add(po)
    db.flush()
    if not po.code:
        po.code = f"PO{po.id:05d}"
    _save_items(db, po, data.items, user_id)
    _save_import_costs(db, po, data.import_costs, user_id)
    recompute_effects(db, po, user_id)
    db.commit()
    db.refresh(po)
    # CR-074: dòng YCMH phải đổi sang `not_ordered` NGAY khi đơn vừa được lập, kể cả đơn Nháp.
    _sync_pr(db, po.pr_code)
    #  duoc-CR-784: KHÔNG gắn hook sổ giá ở đây — đơn mới luôn ở Nháp nên chưa thể có dòng sổ giá; thêm một lượt truy vấn
    #  vào mỗi lần sinh đơn là phí (`test_moc_dong_bo_so_gia_cr784` khai miễn trừ này kèm lý do).
    record(db, user_id, ENTITY, po.id, "create")
    return po


# ───────────────────── Đơn ĐÃ DUYỆT: khóa phần đã được duyệt ─────────────────────
# CR-108 (phiếu hỗ trợ TK19082604): 'approved' không nằm trong danh sách khóa nên duyệt
# xong vẫn đổi được mã hàng, số lượng, đơn giá — trưởng phòng ký một đằng, đơn gửi nhà
# cung cấp một nẻo mà không để lại dấu vết nào. Từ nay đơn đã duyệt chỉ còn sửa được các
# ô PHÁT SINH SAU KHI DUYỆT; muốn đổi phần đã duyệt thì bấm "Hủy duyệt" (đơn về Nháp)
# rồi gửi duyệt lại — đi qua đúng cổng kiểm tra CR-095 một lần nữa.
APPROVED_STATUSES = ("approved", "partial", "received")

# Ô của DÒNG HÀNG còn sửa được sau khi duyệt (đúng các ô khoanh đỏ trong phiếu hỗ trợ).
LINE_FIELDS_EDITABLE_AFTER_APPROVAL = {
    "invoice_name",            # Tên trên hóa đơn — kế toán chốt sau khi có hóa đơn thật
    "expected_date",           # Ngày dự kiến có hàng — NCC hẹn lại liên tục
    "warehouse_code",          # Kho nhận mặc định
    "note",                    # Ghi chú
    # Ngày giao chứng từ cho KT: KHÔNG có trong phiếu hỗ trợ nhưng bắt buộc phải để mở.
    # Nó là điều kiện của bước tiến độ `doc_sent` (xem _step_ok) mà bước đó chỉ
    # xảy ra SAU khi duyệt — khóa lại thì mọi dòng đều kẹt tiến độ, không đơn nào xong.
    "document_delivery_date",
}

# Nhãn tiếng Việt để câu báo lỗi gọi đúng tên ô người dùng nhìn thấy trên màn hình.
LINE_FIELD_LABELS = {
    "product_code": "Mã hàng", "product_name": "Tên hàng", "item_group": "Phân loại",
    "spec": "Xuất xứ / TSKT / chất liệu", "fg_code": "Mã HH (thành phẩm)",
    "fg_name": "Tên HH (thành phẩm)", "invoice_no": "Số hóa đơn", "invoice_date": "Ngày hóa đơn",
    "supplier_ready": "NCC có sẵn hàng", "required_date": "Ngày yêu cầu có hàng",
    "unit": "ĐVT", "qty_request": "SL yêu cầu", "qty_order": "SL đặt NCC",
    "price": "Đơn giá", "vat": "VAT (%)",
    "currency": "Đồng tiền", "exchange_rate": "Tỷ giá",
    "weight_kg": "Khối lượng (kg)", "dimension": "Quy cách / kích thước",
}
ORDER_FIELD_LABELS = {
    "misa_code": "Số hóa đơn (MISA)", "pr_code": "Mã YCMH nguồn", "survey_code": "Mã YCBG nguồn",
    "company_id": "Pháp nhân", "supplier_code": "Nhà cung cấp", "supplier_name": "Tên NCC",
    "department": "Bộ phận", "nspt": "NSPT phụ trách", "order_date": "Ngày đặt hàng",
    "vat_rate": "VAT chung", "payment_terms": "Điều khoản thanh toán", "is_urgent": "Đơn gấp",
    "note": "Ghi chú đơn",
    "order_type": "Loại đơn", "currency": "Đồng tiền đơn hàng", "exchange_rate": "Tỷ giá",
    "customs_decl_no": "Số tờ khai hải quan", "customs_decl_date": "Ngày tờ khai",
    # bao-CR-321 — điều khoản in; là nội dung đã duyệt nên KHÔNG nằm trong danh sách sửa sau duyệt
    "inspection_days": "Số ngày kiểm tra hàng", "return_days": "Số ngày đổi trả",
    "invoice_deadline": "Hạn xuất hóa đơn",
}
# Ô của ĐƠN còn sửa được sau khi duyệt: hồ sơ chứng từ (đã có endpoint riêng, cập nhật
# được cả khi đơn Hoàn thành) và mã đơn MISA (kế toán nhập/sửa sau khi đã duyệt trên phần
# mềm MISA) — mọi ô còn lại là nội dung đã được duyệt.
# bao-CR-319: tờ khai hải quan cũng nằm ở đây — tờ khai chỉ có SAU khi hàng thông quan,
# mà lúc đó đơn đã duyệt từ lâu. Khóa lại thì không đơn nhập khẩu nào ghi được số tờ khai.
# bao-CR-471: cờ Đơn gấp cũng nằm ở đây. Nó là cờ VẬN HÀNH (ưu tiên xử lý), không phải nội
# dung thương mại đã duyệt; khóa nó thì một phép tính lại ở giao diện làm hỏng cả lượt lưu
# của một ô không liên quan (khách gặp 23/09 khi sửa "Ngày giao chứng từ cho KT").
ORDER_FIELDS_EDITABLE_AFTER_APPROVAL = {"document_status", "misa_code",
                            "customs_decl_no", "customs_decl_date", "is_urgent"}

_EDIT_HINT = "Bấm 'Hủy duyệt' để đưa đơn về Nháp, chỉnh rồi gửi duyệt lại."


def _differs(old, new) -> bool:
    """So sánh giá trị cũ (DB) với giá trị gửi lên, bỏ qua khác biệt kiểu Decimal/float
    và None/chuỗi rỗng — nếu không thì lần lưu nào cũng báo 'đã sửa' dù không ai chạm vào."""
    if isinstance(old, bool) or isinstance(new, bool):
        return bool(old) != bool(new)
    if isinstance(old, (int, float, Decimal)) or isinstance(new, (int, float, Decimal)):
        try:
            return abs(float(old or 0) - float(new or 0)) > 1e-6
        except (TypeError, ValueError):
            pass
    return (str(old or "").strip()) != (str(new or "").strip())


def block_edit_approved_order(db: Session, po: PurchaseOrder, data: POUpdate) -> None:
    """Chặn mọi thay đổi ngoài danh sách cho phép khi đơn đã duyệt. So theo GIÁ TRỊ chứ
    không theo 'có gửi lên hay không': màn hình luôn gửi nguyên cả đơn mỗi lần Lưu."""
    if po.status not in APPROVED_STATUSES:
        return
    payload = data.model_dump(exclude_unset=True)
    for k, v in payload.items():
        # bao-CR-319 P3: bảng chi phí nhập khẩu KHÔNG bị khóa sau khi duyệt — hóa đơn cước,
        # tờ khai thuế, phí lưu bãi đều về sau ngày duyệt đơn hàng cả tháng. Khóa lại thì
        # không đơn nhập khẩu nào ghi được chi phí thật.
        if k in ("items", "import_costs") or k in ORDER_FIELDS_EDITABLE_AFTER_APPROVAL:
            continue
        if _differs(getattr(po, k, None), v):
            raise HTTPException(400, f"Đơn đã duyệt — không sửa được '{ORDER_FIELD_LABELS.get(k, k)}'. {_EDIT_HINT}")

    rows = payload.get("items")
    if rows is None:
        return
    existing = {it.id: it for it in items_of(db, po.id)}
    if any(not r.get("id") for r in rows):
        raise HTTPException(400, f"Đơn đã duyệt — không thêm dòng hàng mới. {_EDIT_HINT}")
    submitted_ids = {r.get("id") for r in rows}
    if set(existing) - submitted_ids:
        raise HTTPException(400, f"Đơn đã duyệt — không xóa dòng hàng. {_EDIT_HINT}")
    for r in rows:
        it = existing.get(r.get("id"))
        if it is None:
            raise HTTPException(400, "Dòng hàng không thuộc đơn này.")
        # Dòng Hoàn thành / Hủy đơn: _save_items đã bỏ qua nguyên dòng, không cần chặn thêm.
        if (it.progress_status or "") in (PROG_COMPLETED, PROG_CANCELLED):
            continue
        line_name = (it.product_name or "").strip() or (it.product_code or "").strip() or f"#{it.id}"
        for k, v in r.items():
            if k in ("id", "deliveries", "delete_delivery_ids") or k in LINE_FIELDS_EDITABLE_AFTER_APPROVAL:
                continue
            if _differs(getattr(it, k, None), v):
                label = LINE_FIELD_LABELS.get(k, k)
                raise HTTPException(400, f"Đơn đã duyệt — dòng '{line_name}' không sửa được '{label}'. {_EDIT_HINT}")


def block_clear_misa_in_use(db: Session, po: PurchaseOrder, data: POUpdate) -> None:
    """Chặn XÓA TRẮNG Mã đơn MISA khi đã có dòng tiến qua bước cần mã đó.

    Bước 1 của máy trạng thái tiến độ dòng đòi đơn phải có mã MISA (xem `_step_ok`), mà
    `auto_advance_line` chỉ TIẾN chứ không bao giờ lùi. Nên xóa trắng ô này xong là dòng
    kẹt lại ở bậc cao trong khi điều kiện của bậc đó đã hết đúng — trên màn hiện ra cảnh
    "chưa có mã MISA mà đã Chưa gửi ĐMH cho KT".

    Sửa mã thành mã KHÁC thì vẫn cho: điều kiện "có mã" vẫn thỏa, gõ nhầm phải sửa được.
    """
    payload = data.model_dump(exclude_unset=True)
    if "misa_code" not in payload:
        return
    if (payload.get("misa_code") or "").strip():
        return
    if not (po.misa_code or "").strip():
        return

    def advanced(item: POItem) -> bool:
        #  Dòng Tạm ngưng giữ bậc cũ ở `status_before_pause` và sẽ quay lại đó khi tiếp tục.
        for value in (item.progress_status or "", item.status_before_pause or ""):
            if value in PROGRESS_ORDER and PROGRESS_ORDER.index(value) >= 1:
                return True
        return False

    stuck = [it for it in items_of(db, po.id) if advanced(it)]
    if stuck:
        names = ", ".join((it.product_code or it.product_name or f"#{it.id}") for it in stuck[:3])
        more = f" và {len(stuck) - 3} dòng nữa" if len(stuck) > 3 else ""
        raise HTTPException(400, f"Không xóa trắng được Mã đơn MISA: {len(stuck)} dòng đã tiến qua bước "
                                 f"cần mã này ({names}{more}). Nhập mã khác thì được.")


def update_misa_code_only(db: Session, pid: int, data: POUpdate, user_id: int) -> PurchaseOrder:
    """Đơn đang khóa theo YCMH trả về sửa công ty (duoc-CR-803): chỉ ghi Mã đơn MISA, mọi trường khác bỏ qua.

    Đổi công ty nhận hóa đơn thường kéo theo lập lại đơn trên MISA dưới pháp nhân mới, nên mã MISA phải sửa
    được ngay cả khi đơn đang khóa. Bỏ qua chứ không báo lỗi vì cả hai giao diện gửi nguyên đơn mỗi lần Lưu.
    Luật chặn xóa trắng mã khi dòng đã tiến qua bước cần mã vẫn áp như thường. Chỉ màn Sửa ĐMH gọi hàm này."""
    po = get_po(db, pid)
    if data.misa_code is None or not _differs(po.misa_code, data.misa_code):
        return po
    block_clear_misa_in_use(db, po, POUpdate(misa_code=data.misa_code))
    old = po.misa_code or ""
    po.misa_code = (data.misa_code or "").strip()
    po.updated_by = user_id
    db.commit()
    record(db, user_id, ENTITY, po.id, "update", f"Nhập lại Mã đơn MISA khi đơn đang khóa: {old} -> {po.misa_code}")
    db.refresh(po)
    return po


def unapprove_po(db: Session, pid: int, user_id: int, reason: str = "") -> PurchaseOrder:
    """Hủy duyệt: đưa đơn ĐÃ DUYỆT về Nháp để sửa rồi gửi duyệt lại (CR-108).

    Về Nháp chứ không về Chờ duyệt: ở Nháp màn hình mở khóa sẵn theo luồng đang có, và
    lần Gửi duyệt sau sẽ chạy lại cổng kiểm tra đủ trường (CR-095) — sửa xong mà thiếu ô
    thì không lọt lên người duyệt được.
    """
    po = get_po(db, pid)
    if po.status not in APPROVED_STATUSES:
        raise HTTPException(400, "Chỉ hủy duyệt được đơn đang ở trạng thái Đã duyệt / Nhận một phần / Đã nhận.")
    items = items_of(db, pid)
    if any(float(i.qty_received or 0) > 0 for i in items):
        raise HTTPException(400, "Đơn đã nhận hàng — không hủy duyệt được. Hàng đã vào kho và đã sinh công nợ; "
                                 "muốn dừng thì hủy từng dòng ở cột Trạng thái.")
    if any((i.progress_status or "") == PROG_COMPLETED for i in items):
        raise HTTPException(400, "Đơn có dòng đã Hoàn thành — không hủy duyệt được.")
    linked_payment_lines = db.query(PaymentRequestLine.id).join(
        PaymentRequest, PaymentRequest.id == PaymentRequestLine.request_id
    ).filter(
        PaymentRequestLine.po_code == (po.code or ""),
        PaymentRequest.status != "cancelled",
        PaymentRequest.is_deleted.is_(False),   # ai-CR-176: YCTT đã xóa mềm không còn chặn
    ).first()
    if linked_payment_lines:
        raise HTTPException(400, "Đơn đã có yêu cầu thanh toán — không hủy duyệt được. "
                                 "Hủy phiếu thanh toán liên quan trước.")
    return set_status(db, pid, "draft", user_id, reason)


def lock_po(db: Session, pid: int) -> PurchaseOrder:
    """Mở giao dịch mới rồi khóa đơn, đọc lại bản mới nhất (bao-CR-810, luật khóa mục 7.1 tài liệu Kho 03).

    Không commit trước khi khóa thì MySQL đọc lại ảnh chụp cũ của giao dịch, phần chênh số nhận tính sai.
    """
    db.commit()
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == pid).with_for_update().populate_existing().first()
    if not po or po.is_deleted:
        raise HTTPException(404, "Không tìm thấy đơn mua hàng")
    return po


def after_receipt_saved(db: Session, po: PurchaseOrder, user_id: int) -> None:
    """Việc phụ của ĐMH sau mỗi lần số nhận đổi, chạy SAU commit (bao-CR-810, tách từ đuôi `update_po`).

    Tự tiến trạng thái dòng, đồng bộ YCMH, sổ giá, lịch sử mua hàng. Lỗi ở tự tiến trạng thái không làm hỏng việc chính.
    """
    try:
        apply_auto_progress(db, po, user_id)   # tự tiến trạng thái dòng + đồng bộ YCMH (chỉ khi có đổi)
    except Exception:
        db.rollback()   # auto-progress không được phép làm hỏng thao tác chính (đã commit)
    # LUÔN đồng bộ lại YCMH sau khi lưu ĐMH — kể cả khi trạng thái dòng KHÔNG đổi nhưng
    # SL đặt/nhận thay đổi (vd sửa SL nhận 1800→1900). apply_auto_progress chỉ sync khi có
    # đổi trạng thái nên nếu thiếu bước này, tiến độ SL bên YCMH sẽ bị cũ.
    _sync_pr(db, po.pr_code)
    sync_po_price_ledger(db, po)   # duoc-CR-784: giá / SL / VAT / dòng bị xóa đổi → cập nhật sổ giá
    sync_po_history_safe(db, po)   # bao-CR-790: hàng về kho là có lịch sử; giá / SL đổi thì bản ghi chưa chốt đổi theo


def update_po(db: Session, pid: int, data: POUpdate, user_id: int) -> PurchaseOrder:
    """Lưu cả đơn. bao-CR-810: khóa đơn trên giao dịch mới, chụp số nhận, bắt phần chênh trước commit, đồng bộ sổ kho sau commit.

    Cảnh báo của luật số gốc (mục 7.3) nằm ở `db.info["po_receipt_warnings"]` cho nơi gọi ghép vào câu báo.
    """
    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.stock import po_receipt_sync, receipt_delta

    db.info.pop("po_receipt_warnings", None)
    po = lock_po(db, pid)
    if po.status in ("completed", "cancelled"):
        raise HTTPException(400, "Đơn đã hoàn thành/đã hủy — không sửa được. Dùng 'Nhân bản' để tạo đơn mới.")
    # duoc-CR-803: YCMH nguồn đang trả về sửa công ty nhận hóa đơn → chặn cứng. Màn Sửa ĐMH gọi
    # `update_misa_code_only` trước khi tới đây; đường AI / nhập liệu gọi thẳng hàm này nên phải ăn lỗi,
    # đừng lặng lẽ bỏ qua thay đổi rồi báo đã ghi.
    from app.modules.purchase_request.invoice_company_return_service import ensure_po_not_locked
    ensure_po_not_locked(db, po)
    block_edit_approved_order(db, po, data)
    block_clear_misa_in_use(db, po, data)
    _new_pr_code = (data.model_dump(exclude_unset=True).get("pr_code") or "").strip()
    if _new_pr_code and _new_pr_code != (po.pr_code or ""):
        _ensure_pr_dispatched(db, _new_pr_code)   # CR-034: đổi sang YCMH khác cũng phải đã điều phối
    old_urgent = bool(po.is_urgent)
    for k, v in data.model_dump(exclude_unset=True, exclude={"items", "import_costs"}).items():
        setattr(po, k, v)
    if data.handler_dept_id is not None:   # bao-CR-524: 0 → phòng thu mua mặc định
        po.handler_dept_id = normalize_handler_dept_id(db, data.handler_dept_id)
    # CR-086: FE cũ chỉ gửi TÊN phòng → bỏ id cũ rồi tra lại từ tên; gửi kèm id thì id thắng.
    if data.department is not None or data.department_id is not None:
        if data.department_id is None:
            po.department_id = 0
        sync_department_ref(db, po)
    # CR-087: y hệt vậy cho ô NSPT.
    if data.nspt is not None or data.nspt_id is not None:
        if data.nspt_id is None:
            po.nspt_id = 0
        sync_employee_ref(db, po, "nspt_id", "nspt")
    po.updated_by = user_id
    before = receipt_delta.snapshot(db, po)
    warnings = list(db.info.get("po_receipt_warnings", []))
    _save_items(db, po, data.items, user_id)
    _save_import_costs(db, po, data.import_costs, user_id)
    recompute_effects(db, po, user_id)
    receipt_delta.capture(db, po, before, user_id, ReceiptDeltaCause.PO_SAVE)
    warnings = list(db.info.get("po_receipt_warnings", warnings))
    db.commit()
    db.refresh(po)
    from sqlalchemy.exc import OperationalError
    try:
        # Cờ Đơn gấp đổi → đồng bộ ngược về YCMH + các ĐMH anh em cùng pr_code (hai chiều)
        if bool(po.is_urgent) != old_urgent and po.pr_code:
            sync_urgent_group(db, po.pr_code, bool(po.is_urgent), exclude_po_id=po.id)
        record(db, user_id, ENTITY, pid, "update")
        after_receipt_saved(db, po, user_id)
        po_receipt_sync.sync_po(db, po.id, user_id)    # bao-CR-810: phần chênh số nhận ghi sang sổ kho
    except OperationalError as exc:
        #  bao-CR-810: đơn ĐÃ lưu ở commit trên; kẹt khóa ở bước sau thì không báo lỗi lưu (người dùng lưu lại sẽ ghi đôi ý định),
        #  chỉ cảnh báo. Dòng chờ đồng bộ còn nguyên, bấm *Thử ghi lại* hoặc lần lưu sau chạy tiếp.
        if not po_receipt_sync.is_lock_error(exc):
            raise
        db.rollback()
        warnings.append("Đã lưu đơn nhưng bước cập nhật sau khi lưu (YCMH, sổ kho) bị kẹt khóa; mở lại đơn kiểm tra, "
                        "còn dòng chờ ghi sổ kho thì bấm Thử ghi lại")
    db.info["po_receipt_warnings"] = warnings
    db.refresh(po)
    return po


# B-06: mã cố định, xem PO_DOCUMENT_STATUS. Trước đây là ba chuỗi tiếng Việt VIẾT THƯỜNG gõ tay.
DOCUMENT_STATUSES = tuple(PO_DOCUMENT_STATUS.ordered_values)


def set_document_status(db: Session, pid: int, value: str, user_id: int) -> PurchaseOrder:
    """Task 10b: cập nhật TAY trạng thái hồ sơ chứng từ. Cho phép cả khi đơn đã hoàn thành
    (chứng từ có thể bổ sung sau khi đơn xong)."""
    value = (value or "").strip()
    if value not in DOCUMENT_STATUSES:
        raise HTTPException(400, "Trạng thái hồ sơ chứng từ không hợp lệ")
    po = get_po(db, pid)
    po.document_status = value
    po.updated_by = user_id
    db.commit()
    record(db, user_id, ENTITY, pid, "document_status", value)
    db.refresh(po)
    return po


def delete_po(db: Session, pid: int, user_id: int):
    """Xóa MỀM đơn (ai-CR-176): chỉ đánh dấu `is_deleted` + thời điểm + người xóa.

    Dòng hàng / lần giao / chi phí nhập khẩu / đính kèm GIỮ NGUYÊN, không dọn phiếu nhập – tồn –
    công nợ kế tiếp nữa (đơn Nháp / Bị từ chối chưa sinh gì; có sót mà đã chi thì vẫn chặn như cũ
    ở `block_delete_paid_import_cost`). Luật trạng thái giữ như cũ."""
    po = get_po(db, pid)
    if po.status not in ("draft", "rejected"):
        raise HTTPException(400, "Chỉ xóa được đơn ở trạng thái Nháp hoặc Bị từ chối. Đơn đã duyệt/xử lý hãy dùng Hủy đơn.")
    from app.modules.purchase_request.invoice_company_return_service import ensure_po_not_locked
    ensure_po_not_locked(db, po)   # duoc-CR-803: YCMH nguồn đang trả về sửa công ty nhận hóa đơn
    for row in import_costs_of(db, pid):
        block_delete_paid_import_cost(db, row)
    mark_deleted(po, user_id)
    db.commit()
    # CR-074: xóa đơn xong thì dòng YCMH phải quay lại `no_po` nếu không còn đơn nào khác —
    # `sync_from_purchase_orders` đã bỏ đơn xóa mềm nên đồng bộ lại là đủ.
    _sync_pr(db, po.pr_code)
    sync_po_price_ledger(db, po)   # duoc-CR-784: đơn xóa mềm thôi tính vào sổ giá
    sync_po_history_safe(db, po)   # bao-CR-790: đơn xóa mềm thì bỏ bản ghi lịch sử chưa chốt
    record(db, user_id, ENTITY, pid, "delete", f"Xóa mềm đơn {po.code}")


def reopen_po(db: Session, pid: int, user_id: int) -> PurchaseOrder:
    """Mở lại đơn (từ Hoàn thành) để xử lý tiếp — trả về trạng thái theo TIẾN ĐỘ NHẬN,
    KHÔNG hạ về Nháp (giữ 'đã duyệt' để sửa/nhập Số HĐ + cập nhật tiến độ dòng ngay)."""
    po = get_po(db, pid)
    if po.status != "completed":
        raise HTTPException(400, "Chỉ mở lại đơn đã Hoàn thành.")
    items = items_of(db, pid)
    total_order = sum(float(i.qty_order or 0) for i in items)
    total_recv = sum(float(i.qty_received or 0) for i in items)
    if total_order > 0 and total_recv + 0.001 >= total_order:
        st = "received"
    elif total_recv > 0:
        st = "partial"
    else:
        st = "approved"
    return set_status(db, pid, st, user_id)


def set_status(db: Session, pid: int, status: str, user_id: int, message: str = "") -> PurchaseOrder:
    po = get_po(db, pid)
    po.status = status
    if message:
        po.approve_note = message
    po.updated_by = user_id
    # bao-CR-319 P5 — duyệt xong thì chi phí đã khai lúc lập đơn thành nợ; hủy/từ chối thì gỡ.
    sync_import_cost_payables(db, po, user_id)
    db.commit()
    record(db, user_id, ENTITY, pid, status, message)
    # Mọi đổi trạng thái ĐƠN đều ảnh hưởng việc đơn có được TÍNH vào YCMH hay không
    # (duyệt → bắt đầu tính; hủy/từ chối → thôi tính) nên luôn đồng bộ lại tiến độ dòng YCMH.
    _sync_pr(db, po.pr_code)
    sync_po_price_ledger(db, po)   # duoc-CR-784: duyệt → vào sổ giá; hủy / từ chối / bỏ duyệt → ra khỏi sổ giá
    sync_po_history_safe(db, po)   # bao-CR-790: cùng luật cho bản ghi lịch sử chưa chốt
    db.refresh(po)
    return po
