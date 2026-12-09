"""Nghiệp vụ Duyệt dấu (Yêu cầu đóng dấu).

Luồng 2 cổng: người tạo gửi duyệt → Trưởng bộ phận duyệt/trả/từ chối → Văn thư đóng
dấu (Hoàn thành) / trả / từ chối. Gác quyền + phạm vi ở controller; ở đây là máy trạng
thái + kiểm dữ liệu + nối nhãn hiển thị. Khuôn theo `vehicle_booking/service.py`.
"""
import re
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.attachment.model import FileLink
from app.modules.company.model import Company
from app.modules.employee.model import Employee
from app.modules.user.model import User

from .notify import notify

from .model import (
    EDITABLE_STATUSES,
    SEAL_APPROVED,
    SEAL_COMPLETED,
    SEAL_DRAFT,
    SEAL_PENDING,
    SEAL_REJECTED,
    SEAL_RETURNED,
    SEAL_STATUS_LABELS,
    SealRequest,
    SealRequestCompany,
)
from .schema import (
    CompanyRef,
    CompleteSealIn,
    ReasonIn,
    SealRequestCreate,
    SealRequestResponse,
    SealRequestUpdate,
)

FILTERABLE = ["status", "seal_type_id", "company_id", "department_id", "requester_id"]


def apply_keyword_search(query, keyword: str | None):
    """Tìm nhanh theo mã / mục đích / tên chứng từ / người tạo / ghi chú."""
    kw = (keyword or "").strip()
    if not kw:
        return query
    like = f"%{kw}%"
    return query.filter(
        SealRequest.code.like(like)
        | SealRequest.purpose.like(like)
        | SealRequest.title.like(like)
        | SealRequest.requester.like(like)
        | SealRequest.note.like(like)
    )


def _requester_context(db: Session, user):
    """Chụp thông tin người tạo từ hồ sơ nhân sự → SimpleNamespace.

    company mặc định = công ty người tạo, nhưng người dùng CÓ THỂ chọn công ty con
    dấu khác ở form (không đè khi client đã gửi company_id). `role` = "chức danh · phòng ban".
    """
    from types import SimpleNamespace

    from app.modules.department.model import Department
    emp = db.get(Employee, user.employee_id) if getattr(user, "employee_id", 0) else None
    name = (emp.full_name if emp and emp.full_name else "") or getattr(user, "email", "") or ""
    dept_id = (emp.department_id if emp else 0) or 0
    company_id = (emp.company_id if emp else 0) or 0
    email = (emp.email if emp and emp.email else "") or getattr(user, "email", "") or ""
    phone = (emp.phone if emp and getattr(emp, "phone", "") else "")
    dept = db.get(Department, dept_id) if dept_id else None
    role = " · ".join(x for x in [(emp.position if emp else ""), (dept.name if dept else "")] if x)
    return SimpleNamespace(name=name, dept_id=dept_id, company_id=company_id,
                           email=email, phone=phone, role=role)


def approver_options(db: Session, user) -> dict:
    """Danh sách TRƯỞNG BỘ PHẬN có quyền phê duyệt để đổ vào ô chọn, kèm mặc định.

    Chỉ người có `seal_request.approve`. Mặc định = trưởng bộ phận của CHÍNH người
    tạo (phòng ban của họ). `id` là id TÀI KHOẢN (khớp `first_approver_id`).
    """
    from app.modules.department.model import Department
    from app.modules.notification.service import (
        get_approvers_for_entity,
        get_dept_approver_recipients,
    )
    eligible = get_approvers_for_entity(db, "seal_request")
    dept_id = _requester_context(db, user).dept_id
    dept_head_ids = {u.id for u in get_dept_approver_recipients(db, "", dept_id)} if dept_id else set()
    #  Ai đang là TRƯỞNG BỘ PHẬN (quản lý một phòng ban) — để ưu tiên đưa họ lên đầu.
    manager_emp_ids = {d.manager_id for d in db.query(Department).filter(Department.manager_id != 0).all()}
    items = []
    default_id = 0
    for u in eligible:
        emp_id = getattr(u, "employee_id", 0)
        emp = db.get(Employee, emp_id) if emp_id else None
        is_default = u.id in dept_head_ids
        if is_default and not default_id:
            default_id = u.id
        items.append({
            "id": u.id,
            "name": (emp.full_name if emp and emp.full_name else "") or (u.email or ""),
            "email": u.email or "",
            "avatar": u.avatar or "",  # ảnh đại diện để hiện cạnh tên
            "department_id": emp.department_id if emp else 0,
            #  Là trưởng bộ phận thật → đưa lên đầu danh sách (options gọn, đúng vai trò).
            "is_dept_head": bool(emp_id and emp_id in manager_emp_ids),
            "is_default": is_default,
        })
    #  Sắp: trưởng bộ phận trước, rồi mặc định, rồi theo tên.
    items.sort(key=lambda x: (not x["is_dept_head"], not x["is_default"], x["name"]))
    return {"items": items, "default_id": default_id}


def _next_seal_code(db: Session) -> str:
    """Sinh mã DD kế tiếp — chỉ xét mã đúng dạng `DD<số>`, lấy max+1, nhảy nếu đụng.

    Không dùng `count()` hay sắp chuỗi: dữ liệu có mã kèm chữ sẽ làm `int()` vỡ và
    rơi về DD001 trùng khóa (đúng lỗi Đặt xe từng gặp).
    """
    rows = db.query(SealRequest.code).filter(SealRequest.code.like("DD%")).all()
    existing = {code for (code,) in rows if code}
    max_num = 0
    for code in existing:
        m = re.fullmatch(r"DD(\d+)", code)
        if m:
            max_num = max(max_num, int(m.group(1)))
    num = max_num + 1
    while f"DD{num:03d}" in existing:
        num += 1
    return f"DD{num:03d}"


def _now() -> str:
    return datetime.now().isoformat(timespec="minutes")


def get_company_ids(db: Session, req_id: int) -> list[int]:
    """Danh sách công ty của phiếu (theo thứ tự thêm).

    ⚠️ **Cho MỘT phiếu thôi.** Cần cả một trang thì gọi `get_company_ids_map` —
    đặt hàm này vào vòng lặp là mỗi dòng danh sách một lượt vào cơ sở dữ liệu.
    """
    return [c for (c,) in db.query(SealRequestCompany.company_id)
            .filter(SealRequestCompany.seal_request_id == req_id)
            .order_by(SealRequestCompany.id).all()]


def get_company_ids_map(db: Session, req_ids: list[int]) -> dict[int, list[int]]:
    """Danh sách công ty của NHIỀU phiếu, MỘT lượt truy vấn. Khóa = id phiếu.

    Phiếu không có công ty nào thì vẫn có khóa, giá trị rỗng — chỗ gọi khỏi phải
    phân biệt "chưa gắn công ty" với "quên hỏi".

    Sắp theo `id` của chính bảng nối để GIỮ THỨ TỰ THÊM, y như bản một phiếu: thứ
    tự đó đi thẳng ra bản in và ra ô công ty trên màn hình, nên đổi nó là đổi thứ
    người dùng nhìn thấy.
    """
    ids = [i for i in dict.fromkeys(req_ids) if i]
    if not ids:
        return {}
    result: dict[int, list[int]] = {i: [] for i in ids}
    rows = (db.query(SealRequestCompany.seal_request_id, SealRequestCompany.company_id)
            .filter(SealRequestCompany.seal_request_id.in_(ids))
            .order_by(SealRequestCompany.id).all())
    for req_id, company_id in rows:
        result[req_id].append(company_id)
    return result


def is_assigned_clerk(db: Session, user, req: SealRequest) -> bool:
    """Người dùng có phải VĂN THƯ đang hoạt động được phân công công ty của phiếu?

    Khớp ĐÚNG luật định tuyến ở `core/scoping.py` và `notify._clerks`: phiếu ĐA công ty
    → chỉ VĂN THƯ TỔNG (`is_head`); phiếu MỘT công ty → văn thư của công ty đó. Dùng để
    khóa cổng-2 (đóng dấu / trả / từ chối) CHỈ cho văn thư — dù ai khác có `write`."""
    from app.modules.seal_clerk.model import CLERK_ACTIVE, SealClerk

    emp_id = getattr(user, "employee_id", 0) or 0
    if not emp_id:
        return False
    company_ids = set(get_company_ids(db, req.id))
    if not company_ids:
        return False
    q = db.query(SealClerk.id).filter(
        SealClerk.employee_id == emp_id, SealClerk.status == CLERK_ACTIVE)
    if len(company_ids) > 1:
        q = q.filter(SealClerk.is_head.is_(True))
    else:
        q = q.filter(SealClerk.is_head.is_(False), SealClerk.company_id.in_(company_ids))
    return db.query(q.exists()).scalar()


def set_companies(db: Session, req_id: int, company_ids) -> list[int]:
    """Ghi lại danh sách công ty (xóa cũ, thêm mới, bỏ trùng, giữ thứ tự)."""
    db.query(SealRequestCompany).filter(
        SealRequestCompany.seal_request_id == req_id).delete(synchronize_session=False)
    seen: list[int] = []
    for cid in (company_ids or []):
        cid = int(cid or 0)
        if cid and cid not in seen:
            seen.append(cid)
            db.add(SealRequestCompany(seal_request_id=req_id, company_id=cid))
    db.flush()
    return seen


def count_attachments(db: Session, req_id: int) -> int:
    """Số tệp chứng từ đã đính kèm phiếu (mọi loại).

    NSYC đính kèm chứng từ có CHỮ KÝ SỐNG để Văn thư đối chiếu; cổng gửi duyệt đòi
    ≥1 tệp. Không lọc theo `doc_type` vì bộ đính kèm dùng chung (`DocumentAttachmentsCard`)
    không gắn nhãn `signed_doc` cố định — có tệp là coi như đã có chứng từ.
    """
    return (
        db.query(FileLink)
        .filter(FileLink.entity == "seal_request", FileLink.entity_id == req_id)
        .count()
    )


def _validate_for_submit(db: Session, req: SealRequest) -> None:
    """Điều kiện gửi duyệt (KHÔNG chặn lúc lưu nháp)."""
    if not (req.purpose or "").strip():
        raise HTTPException(400, "Vui lòng nhập mục đích sử dụng")
    if not get_company_ids(db, req.id):
        raise HTTPException(400, "Vui lòng chọn ít nhất 1 công ty cần đóng dấu")
    if not req.first_approver_id:
        raise HTTPException(400, "Vui lòng chọn trưởng bộ phận phê duyệt")
    if count_attachments(db, req.id) < 1:
        raise HTTPException(400, "Cần đính kèm ít nhất 1 chứng từ có chữ ký sống để gửi duyệt")


def create_seal_request(db: Session, data: SealRequestCreate, user, submit: bool,
                        background_tasks=None) -> SealRequest:
    """Tạo phiếu. submit=True → gửi duyệt ngay (kiểm dữ liệu + tệp); ngược lại lưu Nháp.

    ⚠️ Tệp chứng từ được upload RIÊNG qua /api/attachments sau khi có id phiếu; vì vậy
    submit lúc TẠO chỉ pass khi client đã upload trước rồi mới gọi tạo-kèm-submit — trên
    thực tế FE tạo nháp → upload → mới gửi duyệt (endpoint /submit).
    """
    ctx = _requester_context(db, user)
    company_ids = [int(c) for c in (data.company_ids or []) if c]
    req = SealRequest(
        purpose=(data.purpose or "").strip(),
        company_id=(company_ids[0] if company_ids else 0),  # công ty CHÍNH (hiển thị nhanh)
        department_id=data.department_id or ctx.dept_id,
        first_approver_id=data.first_approver_id or 0,
        note=data.note or "",
        requester=ctx.name,
        requester_id=getattr(user, "id", 0),
        requester_email=ctx.email,
        requester_phone=ctx.phone,
        requester_role=ctx.role,
        status=SEAL_DRAFT,
        created_by=getattr(user, "id", 0),
        updated_by=getattr(user, "id", 0),
    )
    db.add(req)
    db.flush()
    req.code = _next_seal_code(db)
    set_companies(db, req.id, company_ids)
    db.commit()
    db.refresh(req)
    if submit:
        submit_seal_request(db, req, user, background_tasks)
    return req


def update_seal_request(db: Session, req: SealRequest, data: SealRequestUpdate,
                        user, submit: bool, background_tasks=None) -> SealRequest:
    """Sửa phiếu Nháp / Yêu cầu chỉnh sửa; hoặc phiếu Chờ duyệt (duoc-CR-806).

    Chờ duyệt: chỉ người yêu cầu, chỉ khi chưa ai duyệt, và lưu xong là trình duyệt
    lại từ đầu (bỏ qua cờ `submit`) — luật ở `pending_edit.py`.
    """
    from . import pending_edit

    if req.status == SEAL_PENDING:
        #  Đọc lại có khóa: TBP có thể vừa duyệt giữa lúc nạp phiếu và lúc lưu.
        req = pending_edit.lock_request(db, req)
    editing_pending = req.status == SEAL_PENDING
    if editing_pending:
        pending_edit.ensure_can_edit_pending(db, req, user)
    elif req.status not in EDITABLE_STATUSES:
        raise HTTPException(400, "Phiếu đã vào luồng duyệt — không sửa được nữa")
    patch = data.model_dump(exclude_unset=True)
    #  company_ids KHÔNG phải cột trên phiếu — đi qua bảng nối.
    if "company_ids" in patch:
        ids = set_companies(db, req.id, patch.pop("company_ids"))
        req.company_id = ids[0] if ids else 0
    for field, value in patch.items():
        setattr(req, field, value)
    req.updated_by = getattr(user, "id", 0)
    if editing_pending:
        #  Kiểm TRƯỚC khi rút phiên: hỏng ở đây thì phiên giữ nguyên, nội dung không lưu.
        _validate_for_submit(db, req)
        pending_edit.restart_approval(db, req, user, background_tasks)
        return req
    db.commit()
    db.refresh(req)
    if submit:
        submit_seal_request(db, req, user, background_tasks)
    return req


def _after_submit(db: Session, req: SealRequest, user, background_tasks) -> None:
    """Sau khi phiếu sang Chờ duyệt.

    Bộ máy duyệt nhiều bước BẬT và có luồng khớp → mở một phiên (bộ máy tự báo người
    duyệt). Cờ TẮT / chưa khai luồng → đường cũ: báo thẳng TBP bằng `dd_submitted`.
    """
    from .approval_bridge import is_enabled, submit_for_approval

    if is_enabled(db):
        instance = submit_for_approval(db, req, getattr(user, "id", 0))
        if instance is not None:
            return  # bộ máy nhiều bước lo tiếp + tự báo người duyệt
    notify(db, "dd_submitted", req, background_tasks, actor=user)  # báo TBP


def submit_seal_request(db: Session, req: SealRequest, user, background_tasks=None) -> SealRequest:
    """Gửi duyệt: Nháp / Yêu cầu chỉnh sửa → Chờ duyệt (kiểm dữ liệu + tệp)."""
    if req.status not in EDITABLE_STATUSES:
        raise HTTPException(400, "Chỉ gửi duyệt được phiếu Nháp hoặc bị Yêu cầu chỉnh sửa")
    _validate_for_submit(db, req)
    req.status = SEAL_PENDING
    req.updated_by = getattr(user, "id", 0)
    db.commit()
    db.refresh(req)
    _after_submit(db, req, user, background_tasks)
    return req


# --- Cổng 1: Trưởng bộ phận (quyền approve) --------------------------------

def approve_seal(db: Session, req: SealRequest, user, background_tasks=None) -> SealRequest:
    """TBP DUYỆT: Chờ duyệt → Đã duyệt (chờ Văn thư đóng dấu)."""
    if req.status != SEAL_PENDING:
        raise HTTPException(400, "Chỉ duyệt được phiếu đang Chờ duyệt")
    req.status = SEAL_APPROVED
    req.approved_by = getattr(user, "id", 0)   # NGƯỜI bấm Duyệt (có thể khác người được chọn)
    req.approved_at = datetime.now().isoformat(timespec="seconds")
    req.updated_by = getattr(user, "id", 0)
    db.commit()
    db.refresh(req)
    notify(db, "dd_approved", req, background_tasks, actor=user)  # báo NSYC + Văn thư + Giám đốc
    return req


#  duoc-CR-806: lý do Từ chối / Yêu cầu chỉnh sửa (TBP và Văn thư) tối thiểu 10 ký tự —
#  người nhận phiếu phải đọc ra được vì sao. Khớp `DECISION_REASON_MIN_LENGTH` ở
#  `frontend-v2/.../seal-workflow-actions.tsx`.
DECISION_REASON_MIN_LENGTH = 10


def _ensure_decision_reason(data: ReasonIn) -> None:
    if len((data.reason or "").strip()) < DECISION_REASON_MIN_LENGTH:
        raise HTTPException(400, f"Lý do tối thiểu {DECISION_REASON_MIN_LENGTH} ký tự")


def return_seal(db: Session, req: SealRequest, data: ReasonIn, user,
                background_tasks=None) -> SealRequest:
    """YÊU CẦU CHỈNH SỬA — từ Chờ duyệt (TBP) hoặc Đã duyệt (Văn thư) → trả người tạo."""
    if req.status not in (SEAL_PENDING, SEAL_APPROVED):
        raise HTTPException(400, "Chỉ yêu cầu chỉnh sửa khi phiếu Chờ duyệt hoặc Đã duyệt")
    _ensure_decision_reason(data)
    req.status = SEAL_RETURNED
    #  KHÔNG ghi lý do vào ô Ghi chú — Ghi chú chỉ giữ nội dung người tạo nhập. Lý do
    #  trả/từ chối/đóng dấu nằm ở nhật ký thao tác (audit) + thông báo.
    req.updated_by = getattr(user, "id", 0)
    db.commit()
    db.refresh(req)
    notify(db, "dd_returned", req, background_tasks, actor=user, reason=data.reason)
    return req


def reject_seal(db: Session, req: SealRequest, data: ReasonIn, user,
                background_tasks=None) -> SealRequest:
    """TỪ CHỐI — từ Chờ duyệt (TBP) hoặc Đã duyệt (Văn thư) → khóa."""
    if req.status not in (SEAL_PENDING, SEAL_APPROVED):
        raise HTTPException(400, "Chỉ từ chối khi phiếu Chờ duyệt hoặc Đã duyệt")
    _ensure_decision_reason(data)
    req.status = SEAL_REJECTED
    req.updated_by = getattr(user, "id", 0)
    db.commit()
    db.refresh(req)
    notify(db, "dd_rejected", req, background_tasks, actor=user, reason=data.reason)
    return req


# --- Cổng 2: Văn thư (quyền write, phạm vi company) ------------------------

def complete_seal(db: Session, req: SealRequest, data: CompleteSealIn, user,
                  background_tasks=None) -> SealRequest:
    """Văn thư HOÀN THÀNH: Đã duyệt → Hoàn thành (đã đóng dấu ngoài thực tế)."""
    if req.status != SEAL_APPROVED:
        raise HTTPException(400, "Chỉ hoàn thành được phiếu đã được duyệt")
    req.status = SEAL_COMPLETED
    req.completed_at = datetime.now().isoformat(timespec="seconds")
    req.completed_by = getattr(user, "id", 0)   # tài khoản Văn thư đóng dấu
    #  KHÔNG ghi "Đã đóng dấu xong" vào Ghi chú — Ghi chú chỉ giữ nội dung người tạo.
    req.updated_by = getattr(user, "id", 0)
    db.commit()
    db.refresh(req)
    notify(db, "dd_completed", req, background_tasks, actor=user)  # báo NSYC
    return req


# --- Serialize -------------------------------------------------------------

def _emp_of_user(db: Session, user_id: int) -> Employee | None:
    if not user_id:
        return None
    u = db.get(User, user_id)
    return db.get(Employee, u.employee_id) if u and u.employee_id else None


def _company_refs(db: Session, company_ids: list[int], *, logo_map=None, company_map=None) -> list["CompanyRef"]:
    """[CompanyRef] cho danh sách công ty (giữ thứ tự)."""
    if not company_ids:
        return []
    if company_map is None:
        company_map = {c.id: c for c in
                       db.query(Company).filter(Company.id.in_(set(company_ids))).all()}
    if logo_map is None:
        from app.modules.company.service import get_company_logo_map
        logo_map = get_company_logo_map(db, list(set(company_ids)))
    out = []
    for cid in company_ids:
        co = company_map.get(cid)
        if co:
            out.append(CompanyRef(
                id=cid,
                name=co.name or "",
                tax_code=co.tax_code or "",
                logo=logo_map.get(cid, ""),
            ))
    return out


def serialize_seal_request(db: Session, req: SealRequest) -> dict:
    """Một phiếu → dict, nối công ty (tên/MST/logo) + thông tin người tạo + TBP."""
    out = SealRequestResponse.model_validate(req)   # created_at datetime→ISO qua validator
    out.status_label = SEAL_STATUS_LABELS.get(req.status, "")
    cids = get_company_ids(db, req.id)
    out.company_ids = cids
    out.companies = _company_refs(db, cids)
    #  Ưu tiên bản CHỤP lúc tạo (cột requester_*); phiếu cũ chưa chụp thì lùi về join hồ sơ.
    if not (out.requester_email or out.requester_phone or out.requester_role):
        emp = _emp_of_user(db, req.requester_id)
        if emp:
            out.requester_email = emp.email or ""
            out.requester_phone = emp.phone or ""
            out.requester_role = emp.position or ""
    #  "Người phê duyệt" = người THẬT đã bấm Duyệt (approved_by); chưa duyệt / phiếu cũ thì
    #  lùi về người được CHỌN duyệt (first_approver_id).
    approver = _emp_of_user(db, req.approved_by or req.first_approver_id)
    if approver:
        out.approver_name = approver.full_name or ""
    #  Văn thư đã đóng dấu (khối "Thông tin phê duyệt") — tên từ tài khoản completed_by.
    clerk = _emp_of_user(db, req.completed_by)
    out.completed_by_name = (clerk.full_name if clerk else "") or ""
    #  Phiên duyệt nhiều bước gần nhất. Còn mở → FE ẩn nút duyệt cổng-1 trực tiếp;
    #  đã đóng → FE vẫn cần ID để vẽ thẻ Lịch sử phê duyệt. Một câu truy vấn trả
    #  cả hai: bộ máy chỉ mở phiên mới khi không còn phiên nào mở, nên phiên còn
    #  mở (nếu có) luôn là phiên mới nhất.
    from app.modules.approval.instance_model import INSTANCE_OPEN_STATUSES

    from .approval_bridge import latest_instance
    instance = latest_instance(db, req.id)
    out.approval_instance_id = instance.id if instance else None
    out.approval_running = instance is not None and instance.status in INSTANCE_OPEN_STATUSES
    out.approval_summary = _approval_summaries(db, [req.id]).get(req.id, "")
    out.approval_steps = _approval_steps(db, req.id) if instance else []
    if req.status in (SEAL_PENDING, SEAL_APPROVED):
        out.stamp_clerk_names = stamp_clerk_names(db, req)
    return out.model_dump()


def _approval_steps(db: Session, req_id: int) -> list[dict]:
    """Các chặng của phiên duyệt mới nhất, gọn cho thẻ Tiến trình (duoc-CR-806).

    Đọc qua `steps_service.steps_of_entities` (bảng việc + bản chụp luồng) — đúng thứ
    phiếu THỰC SỰ đã đi qua, kể cả ủy quyền / chuyển người. Không tự dựng lại luật.
    """
    from app.modules.approval import steps_service

    from .approval_bridge import ENTITY
    from app.modules.approval.instance_model import INSTANCE_APPROVED, TASK_APPROVED

    data = steps_service.steps_of_entities(db, ENTITY, [req_id]).get(req_id) or {}
    out = []
    for step in data.get("steps", []):
        people = step.get("assignees") or []
        #  Chặng đã ký: chỉ người ĐÃ ký (nhóm "bất kỳ ai" có người khác không cần ký).
        signed = [p for p in people if p.get("status") == TASK_APPROVED]
        state = step["state"]
        #  ⚠️ Chặng giao NHIỀU người mà chỉ cần MỘT người ký: ký xong thì việc của những
        #  người còn lại bị hủy, và `steps_service` thấy có việc "đã hủy" nên kết luận cả
        #  chặng "cancelled". Gặp thật ở DD869 trên deverp (Pháp lý kiểm tra: Đào Trúc Nhi ký,
        #  việc của Hồ Quyền bị hủy) — thẻ Tiến trình vẽ chặng đó như chưa ai duyệt. Có người
        #  ký VÀ phiếu đã qua chặng đó thì chặng là ĐÃ XONG.
        passed = (data.get("status") == INSTANCE_APPROVED
                  or step["seq"] < (data.get("current_seq") or 0))
        if state == steps_service.STEP_CANCELLED and signed and passed:
            state = steps_service.STEP_DONE
        shown = signed if state == steps_service.STEP_DONE and signed else people
        decided = max((p["decided_at"] for p in signed if p.get("decided_at")), default=None)
        out.append({
            "seq": step["seq"],
            "name": step.get("name") or f"Chặng {step['seq']}",
            "state": state,
            "assignee_names": [p["name"] for p in shown if p.get("name")],
            "decided_at": decided.isoformat(timespec="seconds") if decided else "",
        })
    return out


def stamp_clerk_names(db: Session, req: SealRequest) -> list[str]:
    """Tên văn thư sẽ đóng dấu phiếu này — cùng luật chọn với thông báo (`notify._clerks`)."""
    from .notify import _clerks

    users = _clerks(db, req)
    emp_ids = [u.employee_id for u in users if u.employee_id]
    if not emp_ids:
        return []
    rows = db.query(Employee.id, Employee.full_name).filter(Employee.id.in_(emp_ids)).all()
    names = dict(rows)
    return [names[e] for e in dict.fromkeys(emp_ids) if names.get(e)]


def _approval_summaries(db: Session, req_ids: list[int]) -> dict[int, str]:
    """Câu tóm tắt luồng duyệt của từng phiếu. Khóa = id phiếu, thiếu = chưa có luồng."""
    from app.modules.approval import steps_service

    from .approval_bridge import ENTITY
    return steps_service.summaries_of_entities(db, ENTITY, req_ids)


def serialize_seal_requests(db: Session, reqs: list[SealRequest]) -> list[dict]:
    """Danh sách phiếu → list dict, nối công ty theo LÔ (tránh N+1)."""
    ids_map = get_company_ids_map(db, [r.id for r in reqs])
    all_cids = {c for cids in ids_map.values() for c in cids}
    company_map = ({c.id: c for c in db.query(Company).filter(Company.id.in_(all_cids)).all()}
                   if all_cids else {})
    logo_map = {}
    if all_cids:
        from app.modules.company.service import get_company_logo_map
        logo_map = get_company_logo_map(db, list(all_cids))
    summaries = _approval_summaries(db, [r.id for r in reqs])
    result = []
    for r in reqs:
        out = SealRequestResponse.model_validate(r)
        out.status_label = SEAL_STATUS_LABELS.get(r.status, "")
        cids = ids_map.get(r.id, [])
        out.company_ids = cids
        out.companies = _company_refs(db, cids, logo_map=logo_map, company_map=company_map)
        out.approval_summary = summaries.get(r.id, "")
        result.append(out.model_dump())
    return result
