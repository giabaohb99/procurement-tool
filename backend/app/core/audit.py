"""Ghi & đọc nhật ký thao tác (audit log) dùng chung."""
from sqlalchemy.orm import Session

from app.core.action_catalog import group_of_action
from app.core.logging_codes import ACTOR_KIND_SYSTEM
from app.core.request_context import bump_audit_count, current_ai_channel, get_context


def _build_audit_row(user_id: int, entity: str, entity_id: int, action: str, message: str = "",
                     doc_code: str = "", parent: tuple[str, int] | None = None, on_behalf_of: int = 0):
    """Dựng (chưa thêm vào phiên) một dòng `AuditLog` với ngữ cảnh lượt gọi — dùng chung cho `record` và `record_many`."""
    from app.modules.audit.model import AuditLog

    ctx = get_context()
    parent_entity, parent_id = (parent or ("", 0))
    return AuditLog(
        entity=entity, entity_id=entity_id, action=action, message=message,
        created_by=user_id, updated_by=user_id,
        actor_kind=ctx.actor_kind if ctx else ACTOR_KIND_SYSTEM,
        session_id=ctx.session_id if ctx else None,
        request_id=ctx.request_id if ctx else None,
        ip=(ctx.ip if ctx else "")[:45],
        on_behalf_of=on_behalf_of,
        doc_code=(doc_code or "")[:50],
        parent_entity=(parent_entity or "")[:50],
        parent_id=int(parent_id or 0),
        action_group=group_of_action(action),
        ai_channel=current_ai_channel(),       # ai-CR-230: AI làm hộ thì mang số kênh
    )


def record_many(db: Session, user_id: int, entity: str, entity_ids: list[int], action: str,
                message_of=None) -> int:
    """Ghi NHIỀU dòng nhật ký cùng hành động bằng MỘT câu chèn (duoc-CR-816). KHÔNG commit: nơi gọi commit.

    `message_of(entity_id) -> str` dựng câu từng dòng (bỏ trống thì câu rỗng). Trả số dòng đã thêm.
    Mã hành động phải là hằng ở lời gọi (bài canh nhật ký đọc được vị trí 4 như `record`)."""
    ids = list(entity_ids)
    if not ids:
        return 0
    from sqlalchemy import inspect as sa_inspect, insert

    from app.modules.audit.model import AuditLog

    rows = [_build_audit_row(user_id, entity, int(i), action, message_of(i) if message_of else "") for i in ids]
    #  Chèn LÔ bằng `insert(Model)` + danh sách dict (executemany): MỘT câu `INSERT ... VALUES (...), (...)`. Đi qua `session.add_all`
    #  thì MySQL (không có RETURNING) chèn từng dòng để lấy khóa chính: 100 dòng = 100 câu. Không cần khóa chính trả về ở đây.
    keys = [c.key for c in sa_inspect(AuditLog).column_attrs if getattr(rows[0], c.key) is not None]
    db.execute(insert(AuditLog), [{k: getattr(r, k) for k in keys} for r in rows])
    bump_audit_count(len(rows))
    return len(rows)


def record(db: Session, user_id: int, entity: str, entity_id: int, action: str, message: str = "",
           doc_code: str = "", parent: tuple[str, int] | None = None, on_behalf_of: int = 0,
           *, commit: bool = True):
    """Ghi một dòng nhật ký thao tác.

    Sáu tham số đầu **giữ nguyên thứ tự và ý nghĩa** của bản cũ — 273 lời gọi
    đang gọi theo vị trí, đụng vào là hỏng hết. Ba tham số cuối là tùy chọn,
    bổ sung dần ở những chỗ có gì để nói thêm (bao-CR-312 P1):

    - `doc_code`: số phiếu tại thời điểm đó, cho phiếu sau này bị xóa;
    - `parent`: `("purchase_order", 129)` khi dấu vết ghi trên DÒNG chứ không
      trên phiếu — dòng đứng một mình thì đọc ra mồ côi;
    - `on_behalf_of`: hành chính bấm hộ ai.

    Phần ngữ cảnh còn lại (`request_id`, `ip`, `session_id`, `actor_kind`) do
    middleware đặt trong `ContextVar`, hàm này tự đọc — cố ý KHÔNG nhận qua
    tham số, nếu không thì mỗi lời gọi lại phải nhớ truyền.

    ⚠️ **Vẫn `db.commit()` như bản cũ, và P4 cố ý KHÔNG gỡ** (BM-013). Bỏ dòng
    đó là đổi nhịp commit của 273 lời gọi ở 62 tệp, và bản đo ở bao-CR-402 tìm
    ra hai chỗ hỏng ngay:

    * `document/file_access_log.py` **đọc lại `tab_audit_log` trong cùng lượt
      gọi** — nó đếm số lần mở tệp (kể cả dòng vừa ghi) để so ngưỡng cảnh báo,
      và tra dòng `file_alert` để khỏi báo trùng. Không commit là bộ đếm lệch.
    * `_raise_alert` của chính tệp đó `db.add(Notification(...))` rồi trông vào
      `record(...)` commit hộ — cả chuỗi hàm gọi nó không có `commit` nào, và
      lời gọi ngoài cùng nằm trong một `except` nuốt lỗi. Gỡ ra là thư cảnh
      báo mất **trong im lặng**.

    96 lời gọi khác không có `commit` nào trong cùng hàm; phần lớn nhờ hàm con
    commit trước, nhưng "phần lớn" không đủ để đổi một nhịp đang chạy thật.
    P4 vì thế đóng lỗ dấu-vết-ma ở **lớp thay đổi** (`core/change_tracker.py`
    chỉ ghi thứ đã commit) chứ không đụng lớp này. BM-013 còn mở, đường đi đã
    ghi ở `doc/tai-lieu-ky-thuat/van-hanh/so-ghi-nhan-loi-bao-mat.md`.
    """
    log = _build_audit_row(user_id, entity, entity_id, action, message, doc_code, parent, on_behalf_of)
    db.add(log)
    #  `commit=False` (duoc-CR-653): dong nhat ky di CUNG giao dich voi thay doi kich hoat no
    #  (tu cap quyen theo chuc vu) — rollback thi dong nhat ky cung mat, khong ghi ma.
    if commit:
        db.commit()
    else:
        db.flush()
    bump_audit_count()
    #  Trả về dòng vừa ghi để nơi gọi lấy `log.id` khi cần (vd nối một thao tác
    #  hoàn tác vào đúng dòng lịch sử). Đúng MỘT lời gọi trong 273 chỗ dùng tới
    #  nó (`survey_request/report_controller.py::delete_report_`), số còn lại bỏ.
    return log


def resolve_actor(db: Session, user_id: int) -> str:
    from app.modules.employee.model import Employee
    from app.modules.user.model import User

    if not user_id:
        return "Hệ thống"
    user = db.get(User, user_id)
    if not user:
        return f"User #{user_id}"
    emp = db.get(Employee, user.employee_id) if user.employee_id else None
    return emp.full_name if emp else (user.email or f"User #{user_id}")


def resolve_actors(db: Session, user_ids) -> dict[int, str]:
    """Tên người thao tác cho NHIỀU tài khoản trong một câu, cùng luật với `resolve_actor` (đo H12 phiếu kiểm Sản xuất 9.4:
    nhật ký 100 dòng từng tra người từng dòng, 300 câu). Id không có trong kết quả thì gọi `resolve_actor` như cũ."""
    from app.modules.employee.model import Employee
    from app.modules.user.model import User

    ids = {int(i) for i in user_ids if i}
    names: dict[int, str] = {0: "Hệ thống"}
    if not ids:
        return names
    rows = (db.query(User.id, User.email, User.employee_id, Employee.id, Employee.full_name)
            .outerjoin(Employee, Employee.id == User.employee_id).filter(User.id.in_(ids)).all())
    for uid, email, employee_id, found_employee, full_name in rows:
        names[uid] = full_name if (employee_id and found_employee) else (email or f"User #{uid}")
    for uid in ids - set(names):
        names[uid] = f"User #{uid}"
    return names


def resolve_signature_by_employee(db: Session, employee_id: int) -> str:
    """URL ảnh chữ ký của một NHÂN SỰ (qua tài khoản đăng nhập gắn với nhân sự đó).
    Trả "" nếu nhân sự chưa có tài khoản hoặc tài khoản chưa tải chữ ký lên.
    Dùng cho phiếu in: chữ ký phải khớp đúng TÊN đang in, nên tra theo nhân sự chứ không theo
    người bấm nút."""
    from app.modules.user.model import User

    if not employee_id:
        return ""
    user = (db.query(User)
            .filter(User.employee_id == employee_id, User.is_active == True)  # noqa: E712
            .order_by(User.id).first())
    return (user.signature or "") if user else ""


def resolve_signature(db: Session, user_id: int) -> str:
    """URL ảnh chữ ký của một TÀI KHOẢN. Trả "" nếu chưa tải chữ ký lên."""
    from app.modules.user.model import User

    user = db.get(User, user_id) if user_id else None
    return (user.signature or "") if user else ""


def resolve_actor_profile(db: Session, user_id: int) -> dict:
    """Thông tin nhân sự của người dùng để in phiếu: họ tên, chức vụ, bộ phận, trưởng BP."""
    from app.modules.department.model import Department
    from app.modules.employee.model import Employee
    from app.modules.user.model import User

    out = {"name": resolve_actor(db, user_id), "position": "", "department": "", "manager": ""}
    user = db.get(User, user_id) if user_id else None
    emp = db.get(Employee, user.employee_id) if (user and user.employee_id) else None
    if not emp:
        return out
    out["position"] = emp.position or ""
    dept = db.get(Department, emp.department_id) if emp.department_id else None
    if dept:
        out["department"] = dept.name or ""
        out["manager"] = dept.manager_name or ""
    return out
