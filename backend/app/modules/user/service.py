from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import reference_guard
from app.core.audit import record
from app.core.auth import hash_password, perm_cache_clear
from app.core.item_role_limit import ITEM_ROLE_DIM
from app.core.password_policy import validate_password
from app.modules.employee.model import Employee

from . import references  # noqa: F401  — ai-CR-190: đăng ký chỗ tham chiếu lúc khởi động
from .model import User, UserRole, UserScope
from .schema import RoleAssign, ScopeUpdate, UserProvision


# Vai trò mặc định của MỌI tài khoản mới (khách chốt): có tài khoản là có quyền 'Nhân sự'
# — tự tạo phiếu đề xuất / yêu cầu khảo sát của mình. Quyền khác vẫn phải gán tay.
DEFAULT_ROLE_CODE = "employee"

# Bảng KHÔNG tính là "dữ liệu nghiệp vụ" khi kiểm tra trước lúc xóa tài khoản:
# nhật ký giữ nguyên (lịch sử), còn thông báo/đăng ký push là của riêng tài khoản -> xóa theo.
_SKIP_REF_TABLES = {"tab_audit_log", "tab_user", "tab_user_role", "tab_user_scope",
                    "tab_notification", "tab_push_subscription"}


def set_user_avatar(db: Session, user: User, *, fileobj, filename: str, actor_id: int) -> str:
    """Đổi ảnh đại diện: tải file mới lên storage, trỏ avatar_file_id sang nó, rồi XÓA
    file cũ (hết ảnh mồ côi). Trả về URL để phản hồi cho client. Commit tại đây.

    Không còn nhận `content_type` từ bên gọi: `create_stored_file` suy nó từ nội dung
    tệp và từ chối tệp không phải ảnh thật (bao-CR-408 — BM-026/027/028)."""
    from app.modules.attachment.service import create_stored_file, delete_stored_file
    old = user.avatar_file_id
    # Avatar vẽ tối đa 144px (retina ~288) — thumb 320 là dư nét, nhẹ hơn cả trăm lần.
    sf = create_stored_file(db, fileobj=fileobj, filename=filename,
                            kind="avatar", category="avatar", actor_id=actor_id,
                            thumb_max_edge=320)
    user.avatar_file_id = sf.id
    db.flush()
    if old and old != sf.id:
        delete_stored_file(db, old)
    db.commit()
    return sf.url


def sync_google_avatar(db: Session, user: User, picture_url: str):
    """Lần đầu đăng nhập Google mà chưa có ảnh: TẢI ảnh Google về storage của mình để
    chỉ còn một nguồn (không giữ URL Google ngoài). KHÔNG commit — người gọi commit.
    Lỗi tải tuyệt đối không được làm hỏng đăng nhập → nuốt mọi ngoại lệ."""
    if user.avatar_file_id or not picture_url:
        return
    try:
        from io import BytesIO

        import requests as _http

        from app.core.upload_guard import sniff_family
        from app.modules.attachment.service import create_stored_file
        r = _http.get(picture_url, timeout=5)
        if r.status_code != 200 or not r.content:
            return
        #  Đuôi suy từ BYTE ĐẦU chứ không từ header `content-type` của Google: chốt
        #  kiểm trong `create_stored_file` đối chiếu đuôi với nội dung, khai lệch một
        #  cái là ảnh bị từ chối và người dùng mất avatar mà không ai biết vì sao.
        fam = sniff_family(r.content[:32])
        if fam not in ("jpeg", "png", "webp"):
            return
        ext = {"jpeg": "jpg", "png": "png", "webp": "webp"}[fam]
        sf = create_stored_file(db, fileobj=BytesIO(r.content),
                                filename=f"google-{user.id}.{ext}",
                                kind="avatar", category="avatar", actor_id=user.id)
        user.avatar_file_id = sf.id
        db.flush()
    except Exception:
        pass


#  ⚠️ CẢ PHÂN HỆ NÀY TỪNG KHÔNG CÓ MỘT LỜI GỌI `record(...)` NÀO (bao-CR-346).
#  Cấp tài khoản, đặt lại mật khẩu cho người khác, gán vai trò, nới phạm vi dữ
#  liệu, khóa/mở tài khoản, xóa tài khoản — sáu thao tác nhạy cảm nhất hệ thống
#  đi qua đây, và không thao tác nào để lại dòng nào ở lớp kể chuyện.
def user_label(db: Session, user_id: int) -> str:
    """Tên gọi được của một tài khoản, để câu nhật ký đọc ra người chứ ra số.

    Ưu tiên họ tên nhân sự — `#12` thì không ai nhớ, mà email công ty lắm khi
    trùng dạng viết tắt.
    """
    user = db.get(User, user_id)
    if not user:
        return f"#{user_id}"
    emp = db.get(Employee, user.employee_id) if user.employee_id else None
    return (emp.full_name if emp else "") or (user.email or "") or f"#{user_id}"


def _role_names(db: Session, role_ids) -> list[str]:
    from app.modules.role.model import Role
    ids = [int(r) for r in role_ids]
    if not ids:
        return []
    rows = db.query(Role.id, Role.name, Role.code).filter(Role.id.in_(ids)).all()
    by_id = {rid: (name or code or f"#{rid}") for rid, name, code in rows}
    return [by_id.get(rid, f"#{rid}") for rid in ids]


def _role_ids(db: Session, user_id: int) -> list[int]:
    #  SẮP XẾP để hai lần đọc cùng một dữ liệu ra cùng một mảng. Không sắp thì thứ
    #  tự chạy theo thứ tự chèn — mà `assign_roles` xóa sạch rồi chèn lại theo thứ
    #  tự người dùng tick, nên cùng một bộ vai trò vẫn ra mảng khác nhau. React
    #  Query so sánh theo nội dung để giữ nguyên danh tính object; mảng đổi thứ tự
    #  là object đổi danh tính, và mọi state cục bộ bám theo nó bị dựng lại.
    return sorted(
        ur.role_id for ur in db.query(UserRole).filter(UserRole.user_id == user_id).all())


def default_role_ids(db: Session) -> list[int]:
    from app.modules.role.model import Role
    r = db.query(Role).filter(Role.code == DEFAULT_ROLE_CODE).first()
    return [r.id] if r else []


def orphan_user_ids(db: Session) -> list[int]:
    """Tài khoản MỒ CÔI = không gắn hồ sơ nhân sự, hoặc gắn vào hồ sơ đã bị xóa."""
    alive = {eid for (eid,) in db.query(Employee.id).all()}
    return [u.id for u in db.query(User).all()
            if not u.employee_id or u.employee_id not in alive]


def list_users(db: Session, pg: dict, search: str = "", department: str = "", role_id: int = 0,
               sort: str = "", employee_id: int = 0, no_role: bool = False, orphan: bool = False,
               scope_cond=None):
    """`scope_cond` — điều kiện phạm vi controller dựng sẵn (B-07), `None` = thấy tất."""
    query = db.query(User)
    if scope_cond is not None:
        query = query.filter(scope_cond)
    if employee_id:   # tra CHÍNH XÁC tài khoản của 1 nhân sự (dùng cho nút "Phân quyền tài khoản")
        query = query.filter(User.employee_id == employee_id)
    if no_role:       # chưa được gán vai trò nào -> vào hệ thống nhưng chưa dùng được gì
        assigned = [uid for (uid,) in db.query(UserRole.user_id).distinct().all()]
        query = query.filter(User.id.notin_(assigned or [-1]))
    if orphan:        # mồ côi: không còn hồ sơ nhân sự
        query = query.filter(User.id.in_(orphan_user_ids(db) or [-1]))
    if search:
        like = f"%{search.strip()}%"
        emp_ids = [e.id for e in db.query(Employee).filter(
            (Employee.full_name.ilike(like)) | (Employee.code.ilike(like))
            | (Employee.email.ilike(like)) | (Employee.phone.ilike(like))  # tìm theo SĐT (chọn tài xế nội bộ)
        ).all()]
        cond = User.email.ilike(like)
        if emp_ids:
            cond = cond | User.employee_id.in_(emp_ids)
        query = query.filter(cond)
    if department:
        # CR-086: nhận cả id lẫn tên phòng ban (giao diện cũ còn lọc bằng tên)
        from app.modules.department.service import dept_id_by_name
        dep_id = int(department) if str(department).isdigit() else dept_id_by_name(db, department)
        emp_ids = [e.id for e in db.query(Employee).filter(Employee.department_id == (dep_id or -1)).all()]
        query = query.filter(User.employee_id.in_(emp_ids or [-1]))
    if role_id:
        uids = [ur.user_id for ur in db.query(UserRole).filter(UserRole.role_id == role_id).all()]
        query = query.filter(User.id.in_(uids or [-1]))
    total = query.count()
    if sort in ("name_asc", "name_desc"):
        query = query.outerjoin(Employee, User.employee_id == Employee.id)
        query = query.order_by(Employee.full_name.asc() if sort == "name_asc" else Employee.full_name.desc())
    else:
        query = query.order_by(User.id.desc())
    items = query.offset(pg["offset"]).limit(pg["limit"]).all()
    return total, items


def provision_user(db: Session, data: UserProvision, actor_id: int) -> User:
    emp = db.get(Employee, data.employee_id)
    if not emp:
        raise HTTPException(404, "Không tìm thấy nhân viên")
    if db.query(User).filter(User.employee_id == data.employee_id).first():
        raise HTTPException(400, "Nhân viên này đã có tài khoản")
    email = (data.email or emp.email or "").strip()
    # CR-023: 2 tài khoản đang hoạt động trùng email = đăng nhập nhập nhằng (cái nào cũng có thể
    # được chọn trước). Chặn ngay từ lúc tạo. Tài khoản đã khoá thì không tính.
    if email and db.query(User).filter(User.email == email, User.is_active.is_(True)).first():
        raise HTTPException(400, f"Email {email} đã được một tài khoản khác sử dụng")
    #  bao-CR-405 (BM-016): kiểm TRƯỚC khi dựng `User` — tên đăng nhập của tài khoản này
    #  chính là `emp.code`, nên đây là chỗ duy nhất biết đủ ngữ cảnh để cấm trùng.
    validate_password(data.password, username=emp.code, email=email)
    user = User(
        email=email,
        employee_id=data.employee_id,
        password_hash=hash_password(data.password),
        created_by=actor_id,
        updated_by=actor_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    record(db, actor_id, "user", user.id, "create",
           f"Cấp tài khoản cho {emp.full_name or email or user.id}")
    # Không chọn vai trò nào -> mặc định 'Nhân sự' để tài khoản mới dùng được ngay
    assign_roles(db, user.id, RoleAssign(role_ids=data.role_ids or default_role_ids(db)), actor_id)
    #  duoc-CR-653: chức vụ của nhân sự có gói quyền mặc định thì cấp luôn (đủ điều kiện mới cấp).
    from app.modules.employee.position_role_service import grant_on_account_creation
    if grant_on_account_creation(db, emp, user.id, actor_id):
        db.commit()
    return user


def user_data_refs(db: Session, user_id: int) -> list[str]:
    """Các bảng nghiệp vụ còn ghi nhận tài khoản này là người tạo — dùng để chặn xóa nhầm."""
    from app.core import all_models  # noqa: F401  (nạp đủ model)
    from app.core.base_model import Base

    out = []
    for mapper in Base.registry.mappers:
        table = mapper.local_table
        if table is None or table.name in _SKIP_REF_TABLES or "created_by" not in table.c:
            continue
        n = db.query(mapper.class_).filter(mapper.class_.created_by == user_id).count()
        if n:
            out.append(f"{table.name} ({n})")
    return sorted(out)


def delete_user(db: Session, user_id: int, actor_id: int) -> None:
    """Xóa hẳn tài khoản (dùng cho tài khoản mồ côi / tạo nhầm).

    Nhật ký thao tác GIỮ NGUYÊN — lịch sử không được sửa; chỗ nào hiển thị tên sẽ ghi "User #id".
    """
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "Không tìm thấy tài khoản")
    if user_id == actor_id:
        raise HTTPException(400, "Không thể xóa tài khoản đang đăng nhập")

    # Còn gắn hồ sơ nhân sự -> KHÔNG phải tài khoản mồ côi, không cho xóa (kể cả khi đã khóa):
    # xóa đi thì nhân sự đó mất đường đăng nhập mà hồ sơ vẫn nằm đó, không ai biết vì sao.
    # Muốn ngưng dùng thì KHÓA; muốn bỏ hẳn thì xóa hồ sơ nhân sự trước (CR-023 tự khóa tài khoản,
    # lúc đó tài khoản mới thành mồ côi và xóa được).
    emp = db.get(Employee, user.employee_id) if user.employee_id else None
    if emp:
        name = " ".join(x for x in [emp.code, emp.full_name] if x)
        raise HTTPException(400, f"Tài khoản này thuộc hồ sơ nhân sự {name}"
                                 f"{'' if user.is_active else ' (tài khoản đã khóa)'} — "
                                 "chỉ xóa được tài khoản mồ côi. Hãy khóa tài khoản, "
                                 "hoặc xóa hồ sơ nhân sự trước rồi xóa tài khoản.")

    #  bao-CR-523: đếm quản trị ĐANG HOẠT ĐỘNG còn lại, không đếm cả tài khoản đã
    #  khóa — xóa người cuối cùng còn mở khóa là hệ mất đường vào màn Phân quyền.
    from app.core.privilege_escalation import block_last_admin_loss
    block_last_admin_loss(db, user_id)

    refs = user_data_refs(db, user_id)
    if refs:
        raise HTTPException(400, "Tài khoản đã tạo dữ liệu trên hệ thống (" + ", ".join(refs[:5])
                                 + ") — hãy khóa tài khoản thay vì xóa.")
    #  ai-CR-190: tài khoản còn được TRỎ TỚI (phiếu hỗ trợ đang xử lý, tài xế liên kết…) → chỉ khóa, không xóa.
    reference_guard.ensure_deletable(db, "user", user)

    from app.modules.login_session.model import LoginSession
    from app.modules.notification.model import Notification
    from app.modules.push.model import PushSubscription

    #  Lấy nhãn TRƯỚC khi xóa — sau `commit` thì `user` hết hạn, mà đây lại đúng
    #  là dòng nhật ký duy nhất còn nói được tài khoản đó là ai.
    label = (user.email or "") or f"#{user_id}"
    db.query(UserRole).filter(UserRole.user_id == user_id).delete()
    db.query(UserScope).filter(UserScope.user_id == user_id).delete()
    db.query(Notification).filter(Notification.user_id == user_id).delete()
    db.query(PushSubscription).filter(PushSubscription.user_id == user_id).delete()
    #  Phiên đăng nhập là vé, không phải dữ liệu nghiệp vụ — xóa cứng kèm (ai-CR-190, Giả định ghi ở references.py).
    db.query(LoginSession).filter(LoginSession.user_id == user_id).delete()
    db.delete(user)
    db.commit()
    perm_cache_clear(user_id)
    record(db, actor_id, "user", user_id, "delete", f"Xóa tài khoản {label}")


def reset_password(db: Session, user_id: int, new_password: str, actor_id: int) -> None:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "Không tìm thấy tài khoản")
    #  bao-CR-405 (BM-016): mã nhân viên lấy từ hồ sơ gắn với tài khoản — tài khoản mồ côi
    #  (không còn `employee_id`) thì chỉ còn luật email, các luật khác vẫn nguyên.
    emp = db.get(Employee, user.employee_id) if user.employee_id else None
    validate_password(new_password, username=(emp.code if emp else ""), email=user.email or "")
    user.password_hash = hash_password(new_password)
    user.updated_by = actor_id
    db.commit()
    #  Chỉ ghi việc "đã đặt lại", TUYỆT ĐỐI không ghi mật khẩu mới dù đã băm —
    #  cột `message` là chữ thường, `mask_payload` không soi vào đó.
    record(db, actor_id, "user", user_id, "reset_password",
           f"Đặt lại mật khẩu cho {user_label(db, user_id)}")


def auto_grants_of(db: Session, user_id: int) -> list[dict]:
    """duoc-CR-653: các vai trò do HỆ THỐNG tự cấp theo chức vụ — để màn Phân quyền hiện huy hiệu
    "Theo chức vụ: <tên>"."""
    from app.modules.employee.position_model import JobPosition
    rows = db.query(UserRole.role_id, UserRole.granted_by_position_id).filter(
        UserRole.user_id == user_id, UserRole.granted_by_position_id > 0).all()
    names = dict(db.query(JobPosition.id, JobPosition.name).filter(
        JobPosition.id.in_({p for _, p in rows})).all()) if rows else {}
    return [{"role_id": r, "position_id": p, "position_name": names.get(p, f"#{p}")}
            for r, p in sorted(rows)]


def assign_roles(db: Session, user_id: int, data: RoleAssign, actor_id: int) -> None:
    before = set(_role_ids(db, user_id))
    #  duoc-CR-653: ĐỐI CHIẾU thay vì xóa sạch rồi chèn lại — dòng vai trò còn trong danh sách giữ
    #  nguyên (kể cả nhãn "tự cấp theo chức vụ"), chỉ dòng bị bỏ mới xóa.
    wanted = set(data.role_ids)
    seen: set[int] = set()
    #  M1: trùng (user, role) thì GIỮ dòng GÁN TAY (marker 0) trước, rồi mới tới id thấp nhất — không để
    #  dòng hệ thống đè mất dòng tay. Vai trò hệ thống đang có mà admin lưu lại danh sách: giữ nguyên nhãn
    #  "tự cấp" (muốn bỏ riêng một người thì đổi gói hoặc chức vụ của họ).
    for row in sorted(db.query(UserRole).filter(UserRole.user_id == user_id).all(),
                      key=lambda r: (1 if r.granted_by_position_id else 0, r.id)):
        if row.role_id not in wanted or row.role_id in seen:
            db.delete(row)
        else:
            seen.add(row.role_id)
    db.flush()
    for rid in dict.fromkeys(data.role_ids):
        if rid in seen:
            continue
        try:
            with db.begin_nested():     # M2: ghi đồng thời gặp unique (user, role) → coi như đã có
                db.add(UserRole(user_id=user_id, role_id=rid, created_by=actor_id, updated_by=actor_id))
        except IntegrityError:
            pass
    db.commit()
    perm_cache_clear(user_id)

    after = set(data.role_ids)
    added, removed = _role_names(db, sorted(after - before)), _role_names(db, sorted(before - after))
    parts = []
    if added:
        parts.append("thêm " + ", ".join(added))
    if removed:
        parts.append("bỏ " + ", ".join(removed))
    record(db, actor_id, "user", user_id, "assign_roles",
           f"Gán vai trò cho {user_label(db, user_id)}"
           + (": " + "; ".join(parts) if parts else " (không đổi)"))


def get_user_scope(db: Session, user_id: int, role_id: int) -> dict:
    """CR-086: phòng ban LƯU bằng id nhưng API vẫn trả TÊN — giao diện phân quyền (cả bản cũ lẫn
    v2) chọn phòng theo tên. Đổi tên phòng thì id đứng yên, tên trả ra tự chạy theo."""
    out = {"companies": [], "departments": [], "employees": [],
           "exclude_companies": [], "exclude_departments": [], "exclude_employees": [], "item_roles": []}
    rows = db.query(UserScope).filter(UserScope.user_id == user_id, UserScope.role_id == role_id).all()
    from app.modules.department.model import Department
    ids = [int(r.value) for r in rows if r.dim == "department" and (r.value or "").isdigit()]
    dep_by_id = dict(db.query(Department.id, Department.name).filter(
        Department.id.in_(ids)).all()) if ids else {}
    for r in rows:
        v = int(r.value) if (r.value or "").isdigit() else r.value
        if r.dim == "company":
            out["exclude_companies" if r.is_exclude else "companies"].append(v)
        elif r.dim == "employee":
            out["exclude_employees" if r.is_exclude else "employees"].append(v)
        elif r.dim == ITEM_ROLE_DIM:
            out["item_roles"].append(v)
        else:
            # id → tên hiện hành; dòng chưa đổi được (tên không suy ra id) thì giữ nguyên tên
            name = dep_by_id.get(v, r.value) if isinstance(v, int) else r.value
            out["exclude_departments" if r.is_exclude else "departments"].append(name)
    return out


def set_user_scope(db: Session, user_id: int, role_id: int, data: ScopeUpdate, actor_id: int) -> None:
    replaced = db.query(UserScope).filter(UserScope.user_id == user_id, UserScope.role_id == role_id)
    if data.item_roles is None:          # giao diện cũ không biết ô này: đừng xóa giới hạn người khác đã khai
        replaced = replaced.filter(UserScope.dim != ITEM_ROLE_DIM)
    replaced.delete()

    def add(dim, value, exc):
        db.add(UserScope(user_id=user_id, role_id=role_id, entity="", dim=dim, value=str(value),
                         is_exclude=exc, created_by=actor_id, updated_by=actor_id))

    def add_dept(name, exc):
        """CR-086: giao diện gửi TÊN phòng → quy về id trước khi lưu. Tên không suy ra được id
        (trùng tên / phòng đã xóa) thì giữ nguyên tên: `core/auth.py` đọc được cả hai kiểu."""
        from app.modules.department.service import dept_id_by_name
        add("department", dept_id_by_name(db, str(name)) or name, exc)
    for c in data.companies:
        add("company", c, False)
    for c in data.exclude_companies:
        add("company", c, True)
    for d in data.departments:
        add_dept(d, False)
    for d in data.exclude_departments:
        add_dept(d, True)
    for e in data.employees:
        add("employee", e, False)
    for e in data.exclude_employees:
        add("employee", e, True)
    for item_role in dict.fromkeys(data.item_roles or []):
        add(ITEM_ROLE_DIM, int(item_role), False)
    db.commit()
    perm_cache_clear(user_id)
    #  Đếm chứ không liệt kê: một phạm vi rộng có thể là hàng trăm mã phòng ban.
    #  Con số cho biết ĐỘ RỘNG vừa đổi — chi tiết thì tra `tab_request_log` cùng
    #  `request_id`, ở đó có nguyên thân request.
    kept = len(data.companies) + len(data.departments) + len(data.employees) + len(data.item_roles or [])
    excluded = (len(data.exclude_companies) + len(data.exclude_departments)
                + len(data.exclude_employees))
    role_name = (_role_names(db, [role_id]) or [f"#{role_id}"])[0]
    record(db, actor_id, "user", user_id, "set_scope",
           f"Đặt phạm vi dữ liệu cho {user_label(db, user_id)} ở vai trò {role_name}: "
           f"{kept} mục được thấy, {excluded} mục loại trừ")


def set_active(db: Session, user_id: int, active: bool, actor_id: int) -> None:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "Không tìm thấy tài khoản")
    email = (user.email or "").strip()
    # CR-023: mở khoá lại mà email trùng một tài khoản đang hoạt động thì lại nhập nhằng đăng nhập
    if active and not user.is_active and email:
        dup = db.query(User).filter(User.email == email, User.id != user.id,
                                    User.is_active.is_(True)).first()
        if dup:
            raise HTTPException(400, f"Email {email} đang được tài khoản #{dup.id} sử dụng. "
                                     "Hãy sửa email trước khi mở khoá tài khoản này.")
    user.is_active = active
    user.updated_by = actor_id
    if active and user.employee_id:
        #  duoc-CR-653: mở khóa → đối chiếu lại phần tự cấp (lúc khóa đã bị bỏ qua).
        from app.modules.employee.position_role_service import sync_employee_roles
        emp = db.get(Employee, user.employee_id)
        if emp:
            sync_employee_roles(db, emp, actor_id, "mở khóa tài khoản")
    db.commit()
    record(db, actor_id, "user", user_id, "activate" if active else "deactivate",
           ("Mở khóa tài khoản " if active else "Khóa tài khoản ") + user_label(db, user_id))
    if not active:
        #  bao-CR-395: khóa tài khoản là cắt MỌI thiết bị đang đăng nhập, tức thì.
        #  Trước đó `get_current_user` đã chặn người bị khóa ở mỗi lượt gọi, nên
        #  đây không phải cơ chế chặn — nó để màn Phiên đăng nhập / tab hồ sơ nói
        #  đúng là "bị khóa" chứ không hiện phiên vẫn "còn hiệu lực" suốt 7 ngày.
        from app.modules.login_session.constants import RevokeReason
        from app.modules.login_session.service import force_relogin
        force_relogin(db, user, RevokeReason.ACCOUNT_LOCKED, actor_id)


def set_notify_email(db: Session, user_id: int, on: bool, actor_id: int) -> None:
    """Bật/tắt email thông báo luồng duyệt của một tài khoản (bao-CR-349)."""
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "Không tìm thấy tài khoản")
    user.notify_email = on
    user.updated_by = actor_id
    db.commit()
