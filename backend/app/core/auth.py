"""Xác thực (JWT) + phân quyền (RBAC) dùng chung — giống AuthMiddleware."""
import logging
import time
from datetime import datetime, timedelta, timezone

from fastapi import Depends, Header, HTTPException
import jwt
from jwt import PyJWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.hr_concurrent_codes import ConcurrentKind

#  Cùng tên logger với `core/scoping` — dòng cảnh báo dữ liệu kiêm nhiệm trôi nằm chung chỗ với `scope chan`.
log = logging.getLogger("app.scoping")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(raw: str) -> str:
    return pwd_context.hash(raw)


def verify_password(raw: str, hashed: str) -> bool:
    if not hashed:
        return False
    return pwd_context.verify(raw, hashed)


def _create_token(user_id: int, kind: str, minutes: int,
                  token_id: str = "", token_version: int = 0) -> str:
    payload = {
        "sub": str(user_id), "type": kind,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=minutes),
    }
    #  bao-CR-360: hai claim nối vé với PHIÊN phía máy chủ. Chỉ nhét khi người
    #  gọi đưa `token_id` — vé đặt lại mật khẩu không thuộc phiên nào, mà gắn
    #  bừa `jti` vào đó thì `get_current_user` sẽ đi tra một phiên không có thật.
    if token_id:
        payload["jti"] = token_id
        payload["ver"] = int(token_version or 1)
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)


def create_access_token(user_id: int, token_id: str = "", token_version: int = 0) -> str:
    return _create_token(user_id, "access", settings.ACCESS_EXPIRE_MIN,
                         token_id, token_version)


def create_refresh_token(user_id: int, token_id: str = "", token_version: int = 0) -> str:
    return _create_token(user_id, "refresh", settings.REFRESH_EXPIRE_DAYS * 24 * 60,
                         token_id, token_version)

def create_reset_token(user_id: int) -> str:
    return _create_token(user_id, "reset_password", 24 * 60)


def decode_token_claims(token: str, expected_type: str) -> dict:
    """Giải mã token, kiểm tra đúng loại. Trả **nguyên bộ claim**.

    `decode_token` cũ chỉ trả `user_id`, nên nơi gọi không thấy `jti` / `ver` —
    hai thứ P3a cần để tra phiên. Giữ cả hai hàm: chỗ chỉ cần biết "vé này của
    ai" (đặt lại mật khẩu) không phải đổi gì.
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
        if payload.get("type") != expected_type:
            raise HTTPException(401, "Sai loại token")
        int(payload["sub"])   # thiếu `sub` / `sub` không phải số cũng là vé hỏng
        return payload
    except (PyJWTError, KeyError, ValueError):
        raise HTTPException(401, "Token không hợp lệ hoặc đã hết hạn") from None


def decode_token(token: str, expected_type: str) -> int:
    """Giải mã token, kiểm tra đúng loại (access/refresh). Trả user_id."""
    return int(decode_token_claims(token, expected_type)["sub"])


#  Câu chặn cố ý CHUNG cho cả ba lý do (thiếu `jti`, sai `ver`, phiên đã thu
#  hồi). Người dùng chỉ cần biết một việc — đăng nhập lại; còn phân biệt được ba
#  ca này là thông tin cho kẻ đang cầm vé cắp được, không phải cho chủ tài khoản.
#  Muốn biết ca nào thì đọc `tab_request_log` + `tab_audit_log`.
SESSION_EXPIRED_MESSAGE = "Phiên đăng nhập đã kết thúc, vui lòng đăng nhập lại"


def _check_session(db: Session, user, claims: dict) -> None:
    """Cửa chặn của phiên đăng nhập (QĐ-D) — ném 401 nếu vé không còn hiệu lực.

    Đặt ở đây chứ không ở middleware vì **chỉ chỗ này biết lượt gọi có cần đăng
    nhập hay không**: `Depends(get_current_user)` là nguồn sự thật duy nhất của
    điều đó. Middleware muốn chặn thì phải nuôi một danh sách "đường công khai"
    song song, mà danh sách đó lệch theo hai chiều đều hỏng — lệch thiếu thì
    khóa luôn `/login`, lệch thừa thì endpoint mới lặng lẽ không được gác.

    Nửa GHI (`last_seen_*`) thì ngược lại, nằm ở middleware — xem `service.py`.
    """
    from app.core.request_context import get_context
    from app.modules.login_session.service import resolve_session

    token_id = str(claims.get("jti") or "")
    #  Vé phát trước bao-CR-360 không có `jti`. Đó chính là lý do deploy P3a thì
    #  MỌI NGƯỜI bị đăng xuất một lần — đã báo trước trong dòng change-log.
    if not token_id:
        raise HTTPException(401, SESSION_EXPIRED_MESSAGE)
    #  So `ver` với `tab_user` — KHÔNG qua đệm nào, nên "đăng xuất mọi thiết bị"
    #  và "khóa tài khoản" có hiệu lực ngay lượt gọi kế tiếp. Dòng `db.get` ở
    #  `get_current_user` đằng nào cũng chạy, nên phép so này tốn 0 truy vấn.
    if int(claims.get("ver") or 0) != int(getattr(user, "token_version", 1) or 1):
        raise HTTPException(401, SESSION_EXPIRED_MESSAGE)
    session_id = resolve_session(db, token_id, user.id)
    if not session_id:
        raise HTTPException(401, SESSION_EXPIRED_MESSAGE)
    ctx = get_context()
    if ctx:
        #  Sợi chỉ nối hai nửa của QĐ-D: từ đây middleware biết dập dòng phiên
        #  nào, và `core/audit.record` biết điền `session_id` cho dấu vết.
        ctx.session_id = session_id


def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)):
    from app.modules.user.model import User

    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "Thiếu token đăng nhập")
    claims = decode_token_claims(authorization.split(" ", 1)[1], "access")
    user = db.get(User, int(claims["sub"]))
    if not user or not user.is_active:
        raise HTTPException(401, "Tài khoản không tồn tại hoặc đã bị khóa")
    _check_session(db, user, claims)
    return user


# ===== Hồ sơ quyền + cache in-process (xem doc/Thiet_Ke_Phan_Quyen.md mục 9) =====
_PERM_CACHE: dict = {}   # {user_id: (profile, expires_at)}
_PERM_TTL = 60           # giây


def perm_cache_clear(user_id: int | None = None):
    """Xóa cache quyền khi admin sửa vai trò/quyền/gán vai trò."""
    if user_id is None:
        _PERM_CACHE.clear()
    else:
        _PERM_CACHE.pop(user_id, None)


def _dept_ref_map(db: Session, values) -> tuple[dict, dict]:
    """Tra một lượt các phòng ban được nhắc trong `tab_user_scope` → (id→tên, tên→id).

    Giá trị lưu có thể là ID (CR-086) hoặc TÊN (dòng cũ / FE cũ), nên tra cả hai chiều trong
    MỘT câu truy vấn. Trả về map rỗng nếu không có dòng phòng ban nào.
    """
    from sqlalchemy import or_

    from app.modules.department.model import Department
    vals = [(v or "").strip() for v in values]
    ids = {int(v) for v in vals if v.isdigit()}
    names = {v for v in vals if v and not v.isdigit()}
    if not ids and not names:
        return {}, {}
    conds = []
    if ids:
        conds.append(Department.id.in_(ids))
    if names:
        conds.append(Department.name.in_(names))
    rows = db.query(Department.id, Department.name).filter(or_(*conds)).all()
    return {r[0]: r[1] for r in rows}, {r[1]: r[0] for r in rows}


def get_perm_profile(db: Session, user) -> dict:
    """Hồ sơ quyền (cache in-process) theo mô hình GRANT — mỗi vai trò của user là 1 grant
    (quyền hành động + phạm vi RIÊNG). Trả:
      { grants: [ {role_id, perms:{entity:{action:bool,scope}}, scope:{inc,exc}} ],
        perms_union: {entity:{action:bool}}, company_id, dept_name }.
    """
    now = time.time()
    hit = _PERM_CACHE.get(user.id)
    if hit and hit[1] > now:
        return hit[0]

    from app.core.permissions import ACTIONS
    from app.modules.role.model import Permission
    from app.modules.user.model import UserRole, UserScope, User

    from app.core.item_role_limit import ITEM_ROLE_DIM, parse_role_limit
    from app.core.permissions import parse_source_limit
    from app.modules.role.model import Role
    #  Mã vai và cờ giới hạn nguồn của vai (plan Sản xuất điều 52, 55: `tab_role.source_limit`) trong CÙNG câu, không thêm truy vấn.
    role_rows = (db.query(UserRole.role_id, Role.code, Role.source_limit, Role.item_role_limit).outerjoin(Role, Role.id == UserRole.role_id)
                 .filter(UserRole.user_id == user.id).all())
    role_ids = [row[0] for row in role_rows]
    role_codes = {rid: code or "" for rid, code, _limit, _items in role_rows}
    role_limits = {rid: parse_source_limit(limit) for rid, _code, limit, _items in role_rows}
    item_limits = {rid: parse_role_limit(items) for rid, _code, _limit, items in role_rows}   # duoc-CR-944

    # Quyền theo từng vai trò
    role_perms: dict = {}
    if role_ids:
        for p in db.query(Permission).filter(Permission.role_id.in_(role_ids)).all():
            rp = role_perms.setdefault(p.role_id, {})
            ent = rp.setdefault(p.entity, {**dict.fromkeys(ACTIONS, False), "scope": "own"})
            for a in ACTIONS:
                if getattr(p, f"can_{a}", False):
                    ent[a] = True
            ent["scope"] = p.scope

    # Phạm vi cụ thể theo (user, vai trò); chiều nhân sự → đổi employee_id thành user_id (created_by)
    scope_rows = db.query(UserScope).filter(UserScope.user_id == user.id).all()
    emp_ids = {int(s.value) for s in scope_rows if s.dim == "employee" and (s.value or "").isdigit()}
    emp_to_user = {}
    if emp_ids:
        emp_to_user = {u.employee_id: u.id for u in db.query(User).filter(User.employee_id.in_(emp_ids)).all()}
    # CR-086: chiều phòng ban lưu ID. Dòng cũ (và FE cũ) còn ghi TÊN → đọc được cả hai và dựng
    # song song 2 khóa: `department` = id (để khớp `department_id` trên phiếu) và
    # `department_name` = tên (chỉ để lùi cho phiếu chưa điền lùi được id — xem scoping._dept_match).
    dep_by_id, dep_by_name = _dept_ref_map(db, [s.value for s in scope_rows if s.dim == "department"])
    scope_by_role: dict = {}
    for s in scope_rows:
        b = scope_by_role.setdefault(s.role_id, {"inc": {}, "exc": {}})
        kind = "exc" if s.is_exclude else "inc"
        if s.dim == "employee":
            uid = emp_to_user.get(int(s.value)) if (s.value or "").isdigit() else None
            if uid is not None:
                b[kind].setdefault("employee", []).append(uid)
        elif s.dim == "company":
            b[kind].setdefault("company", []).append(int(s.value) if (s.value or "").isdigit() else s.value)
        elif s.dim == ITEM_ROLE_DIM:
            b[kind].setdefault(ITEM_ROLE_DIM, []).append(int(s.value) if (s.value or "").isdigit() else s.value)
        else:
            v = (s.value or "").strip()
            did = int(v) if v.isdigit() else dep_by_name.get(v, 0)
            name = dep_by_id.get(did, "") if v.isdigit() else v
            if did:
                b[kind].setdefault("department", []).append(did)
            if name:
                b[kind].setdefault("department_name", []).append(name)

    grants = [{"role_id": rid, "role_code": role_codes.get(rid, ""), "source_limit": role_limits.get(rid, ()),
               "item_role_limit": item_limits.get(rid), "perms": role_perms.get(rid, {}),
               "scope": scope_by_role.get(rid, {"inc": {}, "exc": {}})} for rid in role_ids]

    perms_union: dict = {}
    for g in grants:
        for ent, p in g["perms"].items():
            u = perms_union.setdefault(ent, dict.fromkeys(ACTIONS, False))
            for a in ACTIONS:
                if p.get(a):
                    u[a] = True

    # Cờ tổng hợp cho FE: "process" = là nhân sự thu mua (được xem/xử lý khảo sát, thấy NCC).
    # = có grant survey_request read với scope proc|dept_proc|all (người YC own / trưởng BP dept → False).
    # bao-CR-414: `dept_proc` = thu mua của phòng tự mua, cũng là người thu mua.
    is_purchaser = any(
        g["perms"].get("survey_request", {}).get("read") and
        g["perms"].get("survey_request", {}).get("scope") in ("proc", "dept_proc", "all")
        for g in grants
    )
    if is_purchaser:
        perms_union.setdefault("survey_request", dict.fromkeys(ACTIONS, False))["process"] = True

    company_id, dept_name, emp_code, dept_id, emp_name = 0, "", "", 0, ""
    dept_ids: list[int] = []
    dept_names: list[str] = []
    concurrent_companies: list[int] = []
    if getattr(user, "employee_id", 0):
        from app.modules.department.model import Department
        from app.modules.employee.concurrent_service import active_concurrent_rows
        from app.modules.employee.model import Employee
        emp = db.get(Employee, user.employee_id)
        if emp:
            company_id = emp.company_id or 0
            emp_code = emp.code or ""
            emp_name = emp.full_name or ""   # dùng khớp NSPT (ĐMH lưu theo tên)
            dept_id = emp.department_id or 0

            #  KIÊM NHIỆM (CR-167, duoc-CR-755, mô hình hai loại dòng ở duoc-CR-756) — người này có chân ở
            #  những phòng nào và ở những công ty nào. Phòng CHÍNH (`tab_employee.department_id`) đứng đầu;
            #  `dept_id` / `dept_name` số ít vẫn là phòng chính, giữ nguyên cho những nơi chỉ dùng được một phòng.
            #
            #  Lấy từ `tab_employee_concurrent`: dòng CÒN HIỆU LỰC hôm nay (giờ VN) + bật công tắc "Tính vào
            #  phạm vi quyền". MỘT truy vấn, số truy vấn không đổi theo số dòng. Hai loại:
            #    · Phòng ban (`kind = 1`, phòng của công ty CHÍNH) → nối vào `dept_ids` (hành vi y CR-167);
            #    · Công ty (`kind = 2`, công ty KHÁC, không phòng) → khóa `concurrent_companies`. `company_id`
            #      vẫn là MỘT số; `core/scoping` cộng các công ty này THEO BẬC (bậc `company` / `dept` mới
            #      tính công ty B như công ty của họ, `own` / `all` không đổi).
            dept_ids = [dept_id] if dept_id else []
            companies: set[int] = set()
            for row in active_concurrent_rows(db, user.employee_id, counts_scope_only=True):
                if row.kind == ConcurrentKind.COMPANY:
                    if row.company_id and row.company_id != company_id:
                        companies.add(int(row.company_id))
                    continue
                if not row.department_id:
                    continue
                if (row.company_id or company_id) != company_id:
                    #  Dòng phòng ban lệch công ty chính = dữ liệu trôi (đổi pháp nhân mà dòng không kết thúc).
                    #  Nối vào `dept_ids` là mở phòng đó ở công ty CHÍNH → bỏ qua, để lại dấu vết.
                    log.warning("kiem nhiem phong ban lech cong ty chinh: employee=%s row=%s — bo qua",
                                user.employee_id, row.id)
                    continue
                if row.department_id not in dept_ids:
                    dept_ids.append(row.department_id)
            concurrent_companies = sorted(companies)
            if dept_ids:
                department_names = dict(db.query(Department.id, Department.name)
                                 .filter(Department.id.in_(dept_ids)).all())
                dept_names = [department_names[i] for i in dept_ids if department_names.get(i)]
                dept_name = department_names.get(dept_id, "")

    profile = {"grants": grants, "perms_union": perms_union, "company_id": company_id,
               "dept_name": dept_name, "dept_id": dept_id, "emp_code": emp_code, "emp_name": emp_name,
               #  Danh sách ĐẦY ĐỦ cho phạm vi dữ liệu — xem `core/scoping._dept_match`.
               "dept_ids": dept_ids, "dept_names": dept_names,
               #  Công ty kiêm nhiệm (loại Công ty) KHÁC công ty chính — xem chú thích ở trên.
               "concurrent_companies": concurrent_companies,
               "employee_id": getattr(user, "employee_id", 0) or 0}
    _PERM_CACHE[user.id] = (profile, now + _PERM_TTL)
    return profile


def get_user_permissions(db: Session, user) -> dict:
    """Map { entity: {action: bool} } — dùng cho /api/auth/me (FE ẩn menu/nút)."""
    return get_perm_profile(db, user)["perms_union"]


def user_has_permission(db: Session, user, entity: str, action: str) -> bool:
    if settings.agent_is_service:
        #  ai-CR-119: dịch vụ AI không có bảng quyền — hỏi cổng B của ERP (bộ đệm 60 giây).
        from app.modules.agent_hub import erp

        return erp.can(db, user, entity, action)
    return bool(get_perm_profile(db, user)["perms_union"].get(entity, {}).get(action, False))


def require(entity: str, action: str):
    """Dependency: chặn nếu user không có quyền `action` trên `entity`."""

    def dep(user=Depends(get_current_user), db: Session = Depends(get_db)):
        if not user_has_permission(db, user, entity, action):
            raise HTTPException(403, f"Không có quyền: {action} {entity}")
        return user

    return dep


def require_any(*pairs: tuple[str, str]):
    """Dependency: qua khi có ÍT NHẤT MỘT cặp `(entity, action)` (bao-CR-792).

    Cho đường API DÙNG CHUNG nhiều màn mà mỗi màn một khóa (vd ô chọn mã của cụm Giá NVL sản xuất). Chỉ là cổng hành
    động — phạm vi dữ liệu nơi gọi tự lấy HỢP theo các khóa người đó giữ.
    """

    def dep(user=Depends(get_current_user), db: Session = Depends(get_db)):
        if not any(user_has_permission(db, user, entity, action) for entity, action in pairs):
            raise HTTPException(403, "Không có quyền: " + " / ".join(f"{action} {entity}" for entity, action in pairs))
        return user

    return dep
