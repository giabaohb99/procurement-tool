"""Tool lập BỘ TÀI KHOẢN thu mua qua Trợ lý AI (bao-CR-435) — tầng GHI có xác nhận.

Ra đời từ hướng dẫn `doc/erp/thu-mua/chuc-nang/20-hdsd-lap-bo-tai-khoan-phong-tu-mua-hang.md`:
mỗi tài khoản đi qua bốn bước bấm tay, bộ B còn phải mở hộp Phạm vi tìm đúng ô "Loại trừ
phòng ban". Tool này gom Bước 3 (gán vai trò) + Bước 4 (phạm vi) thành MỘT đề xuất:

  · DÒ TRƯỚC: hồ sơ nhân sự có chưa · đã có tài khoản đăng nhập chưa · đang giữ vai trò
    gì · ô phạm vi của từng vai trò đang ghi gì;
  · ĐỀ XUẤT từng dòng "thêm / bỏ / không đổi" — chạy lại y nguyên thì mọi dòng "không đổi";
  · NGƯỜI bấm *Xác nhận* thì `confirm_account_setup` mới ghi, qua ĐÚNG hai service của màn
    Phân quyền tài khoản (`assign_roles` + `set_user_scope`) nên nhật ký, xóa cache quyền và
    ba chốt chống tự nâng quyền (`core/privilege_escalation`) ăn nguyên.

Tool KHÔNG làm — cố ý, đừng nới:
  · không tạo hồ sơ nhân sự, không tạo tài khoản đăng nhập, không đụng mật khẩu (Bước 1-2 vẫn
    bấm tay; chưa có tài khoản thì đề xuất DỪNG và nói rõ);
  · không tạo vai trò mới — chỉ gán vai trò CÓ SẴN trong bộ mẫu `TEMPLATE_ROLE_CODES`
    (tạo vai trò theo yêu cầu khách là đợt 2, chưa làm);
  · không khai "Chỉ trong công ty" (bao-CR-434: pháp nhân trên hồ sơ chỉ là chuyện pháp lý,
    phòng nhà máy mua cho nhiều pháp nhân). Ngược lại có thể GỠ dòng đó khi được bảo.

Quyền: chạy dưới danh tính người hỏi, đòi `user.write` (cửa ghi thật của màn Phân quyền)
+ `role.read` + `employee.read`; kiểm ở cả hai bước, tài khoản đích phải nằm trong phạm vi
`user` của người hỏi (B-07), và L1/L2 của `privilege_escalation` áp y như bấm trên màn.
Quản trị hệ thống được miễn L1 (bao-CR-523) nhưng tool TỪ CHỐI HẲN việc bỏ vai trò Quản trị
của chính người hỏi (màn Phân quyền thì cho, sau một hộp xác nhận) — xem `_block_admin_removal`.
"""
import hashlib
import json

from cryptography.fernet import InvalidToken
from fastapi import HTTPException
from sqlalchemy import func

from app.core import privilege_escalation
from app.core.auth import get_perm_profile, user_has_permission
from app.core.scoping import apply_scope, get_scoped
from app.modules.department.model import Department
from app.modules.employee.model import Employee
from app.modules.role.model import Role
from app.modules.user import service as user_service
from app.modules.user.model import User
from app.modules.user.schema import RoleAssign, ScopeUpdate

from .base import ToolContext, ToolSpec
from .update_tool import CONFIRM_TTL_SECONDS, STATUS_EXPIRED, _fernet

PROPOSAL_KIND = "account_setup_proposal"

#  Bộ vai trò mẫu của hướng dẫn 20 — tool chỉ gán trong tập này. Quản trị hệ thống, kế toán,
#  HR... không gán qua chat: một câu gõ nhầm không được thành một cú phong quyền.
#  bao-CR-526: thêm `pur_dept_staff` — nhân viên thu mua của phòng, cặp với `pur_dept_manager`.
#  bao-CR-545: thêm `pur_dept_admin` — admin thu mua của phòng, đủ bộ ba theo phòng.
TEMPLATE_ROLE_CODES = ("employee", "dept_head", "pur_staff", "pur_manager",
                       "pur_dept_manager", "pur_dept_staff", "pur_dept_admin", "pur_admin")
PURCHASING_ROLE_CODES = frozenset({"pur_staff", "pur_manager", "pur_dept_manager",
                                   "pur_dept_staff", "pur_dept_admin", "pur_admin"})

REQUIRED_PERMS = (("user", "write"), ("role", "read"), ("employee", "read"))

MAX_CANDIDATES = 6
USER_PERMISSION_URL = "/system/permissions/users/{user_id}"

_DESC = (
    "Lập / chỉnh BỘ TÀI KHOẢN thu mua cho MỘT nhân sự: gán vai trò có sẵn (employee, "
    "dept_head, pur_staff, pur_manager, pur_dept_manager, pur_dept_staff, pur_admin) và khai ô **Loại trừ "
    "phòng ban** (ví dụ bộ Thu mua trừ nhà máy: loại trừ Dego Organic). Tool CHỈ ĐỀ XUẤT: dò "
    "hồ sơ, tài khoản, vai trò và phạm vi hiện có rồi trả bảng từng dòng thêm / bỏ / không "
    "đổi kèm nút Xác nhận — hệ thống chỉ ghi khi NGƯỜI DÙNG bấm nút. KHÔNG tạo hồ sơ nhân "
    "sự, KHÔNG tạo tài khoản đăng nhập, KHÔNG đụng mật khẩu, KHÔNG tạo vai trò mới. Chạy "
    "lại cùng yêu cầu thì mọi dòng **không đổi**. Chưa có tài khoản đăng nhập thì trả blocked "
    "kèm hướng dẫn tạo tay."
)

_PARAMS = {
    "type": "object",
    "properties": {
        "employee": {
            "type": "string",
            "description": "Mã nhân viên, họ tên hoặc email đăng nhập của người cần lập tài khoản.",
        },
        "role_codes": {
            "type": "array",
            "items": {"type": "string", "enum": list(TEMPLATE_ROLE_CODES)},
            "description": "Mã vai trò cần có. employee = nhân sự lập phiếu; dept_head = trưởng "
                           "phòng duyệt; pur_staff = nhân viên thu mua; pur_manager = quản lý thu "
                           "mua toàn quyền; pur_dept_manager = quản lý thu mua CỦA PHÒNG (phòng tự "
                           "mua hàng); pur_dept_staff = nhân viên thu mua CỦA PHÒNG (thấy mọi phiếu "
                           "đã duyệt của phòng mình); pur_admin = admin thu mua.",
        },
        "replace_roles": {
            "type": "boolean",
            "description": "true = tài khoản chỉ còn đúng các vai trò trong role_codes (bỏ vai trò "
                           "khác đang giữ); false (mặc định) = chỉ THÊM, giữ vai trò đang có.",
        },
        "exclude_departments": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Tên phòng ban cần LOẠI TRỪ khỏi phạm vi của các vai trò trong role_codes "
                           "(bộ Thu mua trừ nhà máy: [\"Dego Organic\"]). Bộ Nhà máy để trống.",
        },
        "remove_company_include": {
            "type": "boolean",
            "description": "true = gỡ dòng **Chỉ trong công ty** đang có ở các vai trò trong role_codes "
                           "(bao-CR-434: bộ thu mua KHÔNG nên nhốt theo pháp nhân). Mặc định false: "
                           "chỉ cảnh báo nếu đang có.",
        },
    },
    "required": ["employee", "role_codes"],
}


# ── Dò trước ──────────────────────────────────────────────────────────────────────────────

def _denied(reason: str) -> dict:
    """`base.denied` nói "không có quyền XEM" — đây là cửa GHI nên câu phải nói cho đúng."""
    return {"denied": True, "reason": reason}


def _clean(value) -> str:
    return " ".join(str(value or "").split())


def _find_employees(ctx: ToolContext, needle: str) -> list[Employee]:
    """Hồ sơ khớp mã (chính xác) → email tài khoản (chính xác) → họ tên (chứa). Lọc theo phạm vi
    `employee` của người hỏi: ngoài phạm vi thì với tool này cũng như không có."""
    base = apply_scope(ctx.db.query(Employee), Employee, "employee", ctx.user, ctx.profile)
    lowered = needle.lower()
    by_code = base.filter(func.lower(Employee.code) == lowered).all()
    if by_code:
        return by_code
    acct = ctx.db.query(User).filter(func.lower(User.email) == lowered, User.employee_id > 0).first()
    if acct:
        by_email = base.filter(Employee.id == acct.employee_id).all()
        if by_email:
            return by_email
    return (base.filter(Employee.full_name.ilike(f"%{needle}%"))
            .order_by(Employee.full_name).limit(MAX_CANDIDATES + 1).all())


def _employee_brief(db, emp: Employee) -> dict:
    dept = db.get(Department, emp.department_id) if emp.department_id else None
    account = db.query(User).filter(User.employee_id == emp.id).first()
    return {
        "code": emp.code, "full_name": emp.full_name,
        "department": dept.name if dept else "",
        "position": emp.position or "",
        "has_account": account is not None,
        "account_active": bool(account.is_active) if account else False,
    }


def _roles_by_code(db, codes) -> dict[str, Role]:
    rows = db.query(Role).filter(Role.code.in_(list(codes))).all() if codes else []
    return {r.code: r for r in rows}


def _resolve_departments(db, names: list[str]) -> tuple[dict[str, str], list[str]]:
    """Tên phòng gõ vào → tên CHÍNH THỨC trong danh mục (so không phân biệt hoa thường).
    Trả (map tên gõ → tên chuẩn, danh sách tên không tìm thấy)."""
    resolved, missing = {}, []
    for raw in names:
        name = _clean(raw)
        if not name:
            continue
        row = db.query(Department).filter(func.lower(Department.name) == name.lower()).first()
        if row is None:
            missing.append(name)
        else:
            resolved[name] = row.name
    return resolved, missing


# ── Tính đề xuất ──────────────────────────────────────────────────────────────────────────

def _plan_roles(db, target: User, requested: list[Role], replace: bool) -> tuple[list[int], list[dict]]:
    """Tập vai trò SAU khi xác nhận + từng dòng thêm / bỏ / không đổi."""
    current_ids = user_service._role_ids(db, target.id)
    requested_ids = [r.id for r in requested]
    final_ids = sorted(set(requested_ids)) if replace else sorted(set(current_ids) | set(requested_ids))
    seen = sorted(set(current_ids) | set(final_ids))
    roles = {r.id: r for r in db.query(Role).filter(Role.id.in_(seen)).all()} if seen else {}
    lines = []
    for rid in seen:
        role = roles.get(rid)
        if rid in final_ids and rid not in current_ids:
            status = "thêm"
        elif rid in current_ids and rid not in final_ids:
            status = "bỏ"
        else:
            status = "không đổi"
        lines.append({"kind": "role", "role_code": role.code if role else f"#{rid}",
                      "label": role.name if role else f"Vai trò #{rid}", "status": status})
    return final_ids, lines


def _plan_scope(db, target: User, role: Role, exclude_names: list[str],
                remove_company_include: bool) -> tuple[dict, list[dict], list[str]]:
    """Phạm vi MỚI của (tài khoản, vai trò) = phạm vi hiện có + loại trừ thêm (− "Chỉ trong công
    ty" nếu được bảo). Trả (ScopeUpdate dạng dict, dòng đề xuất, cảnh báo)."""
    current = user_service.get_user_scope(db, target.id, role.id)
    new = {k: list(v) for k, v in current.items()}
    lines, warnings = [], []
    for name in exclude_names:
        if name in current["exclude_departments"]:
            status = "không đổi"
        else:
            new["exclude_departments"].append(name)
            status = "thêm"
        lines.append({"kind": "scope", "role_code": role.code,
                      "label": f"{role.name}: loại trừ phòng **{name}**", "status": status})
    if current["companies"]:
        if remove_company_include:
            new["companies"] = []
            lines.append({"kind": "scope", "role_code": role.code,
                          "label": f"{role.name}: **Chỉ trong công ty** ({len(current['companies'])} dòng)",
                          "status": "bỏ"})
        elif role.code in PURCHASING_ROLE_CODES:
            warnings.append(
                f"Vai trò {role.name} đang có **Chỉ trong công ty** ({len(current['companies'])} pháp "
                "nhân) — bao-CR-434: bộ thu mua thường KHÔNG nên nhốt theo pháp nhân. Muốn gỡ thì "
                "gọi lại với remove_company_include = true.")
    return new, lines, warnings


#  bao-CR-523: màn Phân quyền cho quản trị TỰ bỏ vai trò Quản trị của mình sau một hộp
#  xác nhận (409 → gửi lại kèm cờ). Tool thì KHÔNG cho hẳn — một câu chat mơ hồ kiểu
#  "chỉ để tôi làm nhân viên thu mua" + `replace_roles` là tự tước quyền quản trị mà
#  người gõ có khi không nhận ra; việc hệ trọng đó phải bấm tay trên màn.
SELF_ADMIN_REMOVAL_REFUSED = ("Trợ lý AI không tự bỏ vai trò Quản trị hệ thống của chính bạn. "
                              "Muốn bỏ thì làm tay ở Quản trị › Phân quyền tài khoản.")


def _block_admin_removal(db, actor, target_id: int, final_ids: list[int]) -> None:
    """Tự bỏ `admin` của chính mình → từ chối hẳn (403). Bỏ `admin` của người khác → chỉ
    còn chốt "hệ phải còn ít nhất một quản trị đang hoạt động" (400)."""
    if target_id == actor.id and privilege_escalation.removes_system_admin(db, target_id, final_ids):
        raise HTTPException(403, SELF_ADMIN_REMOVAL_REFUSED)
    privilege_escalation.block_admin_role_removal(db, target_id, actor, final_ids,
                                                  confirm_self_removal=False)


# ── Bước 1: đề xuất ───────────────────────────────────────────────────────────────────────

def _run_propose(ctx: ToolContext, args: dict) -> dict:
    for entity, action in REQUIRED_PERMS:
        if not ctx.can(entity, action):
            return _denied(f"Bạn không có quyền lập bộ tài khoản (thiếu {entity}.{action}).")

    needle = _clean(args.get("employee"))
    if not needle:
        return {"error": "Cần mã nhân viên, họ tên hoặc email của người cần lập tài khoản."}

    codes = [_clean(c) for c in (args.get("role_codes") or []) if _clean(c)]
    unknown = sorted({c for c in codes if c not in TEMPLATE_ROLE_CODES})
    if not codes or unknown:
        return {"error": "role_codes chỉ nhận vai trò trong bộ mẫu: " + ", ".join(TEMPLATE_ROLE_CODES)
                + (f". Không nhận: {', '.join(unknown)}." if unknown else ".")}
    roles_map = _roles_by_code(ctx.db, codes)
    absent = [c for c in codes if c not in roles_map]
    if absent:
        return {"error": f"Hệ chưa có vai trò {', '.join(absent)} — chạy seed sau CR-414 rồi thử lại. "
                         "Tool không tự tạo vai trò."}
    requested = [roles_map[c] for c in dict.fromkeys(codes)]

    exclude_map, missing = _resolve_departments(ctx.db, args.get("exclude_departments") or [])
    if missing:
        return {"error": "Không tìm thấy phòng ban để loại trừ: " + ", ".join(f"**{m}**" for m in missing)
                + ". Kiểm tên ở Nhân sự › Phòng ban rồi gọi lại."}
    exclude_names = list(dict.fromkeys(exclude_map.values()))
    replace = bool(args.get("replace_roles"))
    remove_company = bool(args.get("remove_company_include"))

    found = _find_employees(ctx, needle)
    if not found:
        return {"status": "blocked", "reason": "not_found",
                "message": f"Không thấy hồ sơ nhân sự khớp **{needle}** trong phạm vi của bạn. Bước 1 "
                           "của hướng dẫn (tạo hồ sơ nhân sự) vẫn làm tay ở Nhân sự › Nhân viên."}
    if len(found) > 1:
        return {"status": "ambiguous",
                "candidates": [_employee_brief(ctx.db, e) for e in found[:MAX_CANDIDATES]],
                "message": "Nhiều hồ sơ khớp — hỏi lại người dùng đúng MÃ nhân viên rồi gọi lại."}
    emp = found[0]
    brief = _employee_brief(ctx.db, emp)

    target = ctx.db.query(User).filter(User.employee_id == emp.id).first()
    if target is None:
        return {"status": "blocked", "reason": "no_account", "employee": brief,
                "message": f"{emp.full_name} ({emp.code}) chưa có tài khoản đăng nhập. Tool không tạo "
                           "tài khoản và không đặt mật khẩu — làm Bước 2 của hướng dẫn ở Quản trị › "
                           "Phân quyền tài khoản › Thêm tài khoản, rồi gọi lại tool này."}
    try:
        #  L1 — Quản trị hệ thống được miễn (bao-CR-523), người khác vẫn bị chặn.
        privilege_escalation.block_edit_own_permissions(target.id, ctx.user, ctx.db)
    except HTTPException as e:
        return _denied(str(e.detail))
    if get_scoped(ctx.db, User, "user", target.id, ctx.user, ctx.profile, "write") is None:
        return _denied(f"Tài khoản của {emp.full_name} nằm ngoài phạm vi tài khoản bạn được sửa.")

    #  BM-037: dấu trạng thái tính TRƯỚC `final_ids` và phạm vi mới: dữ liệu đổi giữa hai bước thì dấu lệch (an toàn).
    requested_ids = [role.id for role in requested]
    state_sig = _account_sig(ctx.db, target.id, requested_ids)
    final_ids, role_lines = _plan_roles(ctx.db, target, requested, replace)
    try:
        privilege_escalation.block_role_escalation(ctx.db, ctx.user, final_ids)
        _block_admin_removal(ctx.db, ctx.user, target.id, final_ids)
    except HTTPException as e:
        return {"denied": True, "reason": str(e.detail)}

    scopes, scope_lines, warnings = {}, [], []
    for role in requested:
        new_scope, lines, warns = _plan_scope(ctx.db, target, role, exclude_names, remove_company)
        if lines:
            scopes[str(role.id)] = new_scope
        scope_lines.extend(lines)
        warnings.extend(warns)
    if not brief["account_active"]:
        warnings.append("Tài khoản đang KHÓA — gán xong vẫn chưa đăng nhập được, mở khóa ở màn "
                        "Phân quyền tài khoản.")

    lines = role_lines + scope_lines
    changed = sum(1 for line in lines if line["status"] != "không đổi")
    payload = {"k": PROPOSAL_KIND, "u": ctx.user.id, "t": target.id,
               "roles": final_ids, "scopes": scopes, "s": state_sig, "req": requested_ids}
    token = _fernet().encrypt(json.dumps(payload, ensure_ascii=False).encode()).decode()
    return {
        "status": "ready",
        "proposal": {
            "kind": PROPOSAL_KIND,
            "target_label": f"{emp.full_name} ({emp.code})",
            "employee": brief,
            "lines": lines,
            "warnings": warnings,
            "changed": changed,
            "confirm_token": token,
            "url": USER_PERMISSION_URL.format(user_id=target.id),
        },
        "total": changed,
        "reminder": ("Mọi dòng đều **không đổi** — tài khoản đã đúng bộ, không cần xác nhận."
                     if changed == 0 else
                     "CHƯA ghi gì. Giao diện đang hiện thẻ đề xuất; chỉ khi người dùng bấm "
                     "'Xác nhận' hệ thống mới gán vai trò / đặt phạm vi. Đừng nói đã gán."),
    }


PROPOSE_ACCOUNT_SETUP_SPEC = ToolSpec(
    name="propose_account_setup",
    description=_DESC,
    parameters=_PARAMS,
    handler=_run_propose,
)


# ── Bước 2: người bấm Xác nhận ────────────────────────────────────────────────────────────

STATE_CHANGED = ("Vai trò hoặc phạm vi của tài khoản này đã đổi sau lúc đề xuất. Chưa ghi gì. Mở phân quyền để xem, rồi "
                 "nhờ Trợ lý đề xuất lại.")


def _norm_scope(scope: dict) -> dict:
    """Phạm vi so được: mỗi danh sách sắp xếp (thứ tự dòng đọc ra không cố định). Dùng chung cho dấu và cho phép so của đường ghi."""
    return {key: sorted(values, key=str) for key, values in scope.items()}


def _account_sig(db, target_id: int, role_ids) -> str:
    """BM-037: dấu trạng thái của tài khoản đích = vai trò đang có + phạm vi của các vai trò ĐƯỢC YÊU CẦU (thẻ chỉ ghi phạm vi
    của các vai trò này). Đổi một trong hai thì dấu lệch. Phạm vi đọc theo `get_user_scope` (tên phòng): đổi tên phòng cũng
    làm lệch dấu, chấp nhận (plan mục 6)."""
    scopes = {str(rid): _norm_scope(user_service.get_user_scope(db, target_id, rid)) for rid in sorted(set(role_ids))}
    raw = json.dumps({"roles": sorted(set(user_service._role_ids(db, target_id))), "scopes": scopes},
                     ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def _pending_writes(db, target_id: int, payload: dict) -> list[tuple[int | None, ScopeUpdate | None]]:
    """Việc còn phải ghi để tài khoản thành đúng đề xuất: `(None, None)` là gán vai trò, `(id vai trò, phạm vi)` là đặt phạm vi.
    Rỗng là tài khoản đã đúng như đề xuất. Đường ghi và bước *đã đúng* (BM-037) dùng CHUNG hàm này để hai phép so không lệch nhau."""
    final_ids = [int(r) for r in payload.get("roles") or []]
    out: list[tuple[int | None, ScopeUpdate | None]] = []
    if sorted(set(user_service._role_ids(db, target_id))) != sorted(set(final_ids)):
        out.append((None, None))
    for role_id_text, scope in (payload.get("scopes") or {}).items():
        role_id = int(role_id_text)
        if role_id not in final_ids:
            continue
        data = ScopeUpdate(**scope)
        if _norm_scope(user_service.get_user_scope(db, target_id, role_id)) != _norm_scope(data.model_dump()):
            out.append((role_id, data))
    return out

def proposal_status(db, payload: dict, expired: bool) -> dict:
    """bao-CR-810, hỏi tình trạng thẻ lập bộ tài khoản (gọi từ `update_tool.proposal_status`, đã kiểm đúng chủ). CHỈ ĐỌC.
    Tài khoản đã đúng như đề xuất thì `used` — không nói *đã dùng* vì có thể người khác sửa đúng như vậy."""
    target_id = int(payload.get("t") or 0)
    if db.get(User, target_id) is None:
        return {"state": "changed", "message": "Tài khoản không còn.", "result": None}
    final_ids = [int(r) for r in payload.get("roles") or []]
    try:
        pending = _pending_writes(db, target_id, payload)
    except (ValueError, TypeError):
        return {"state": "expired", "message": STATUS_EXPIRED, "result": None}
    if not pending:
        message = "Tài khoản đã đúng như đề xuất."
        return {"state": "used", "message": message,
                "result": {"target_label": user_service.user_label(db, target_id), "roles": user_service._role_names(db, final_ids),
                           "updated": [], "already_done": True, "message": message,
                           "url": USER_PERMISSION_URL.format(user_id=target_id)}}
    if expired:
        return {"state": "expired", "message": STATUS_EXPIRED, "result": None}
    if not payload.get("s") or _account_sig(db, target_id, payload.get("req") or []) != payload["s"]:
        return {"state": "changed", "message": STATE_CHANGED, "result": None}
    return {"state": "open", "message": "", "result": None}


def _account_snapshot(db, target_id: int, role_ids: list[int]) -> dict:
    """Ảnh vai trò + phạm vi của một tài khoản để ghi sổ thay đổi (ai-CR-182)."""
    names = user_service._role_names(db, role_ids)
    return {"roles": names,
            "scopes": {name: user_service.get_user_scope(db, target_id, rid) for name, rid in zip(names, role_ids)}}


def confirm_account_setup(db, user, token: str, source: int = 0) -> dict:
    """Ghi thật. Kiểm lại TẤT CẢ tại lúc bấm: token còn hạn + đúng chủ + đúng loại; quyền;
    phạm vi tài khoản; L1/L2; vai trò còn tồn tại — rồi mới gọi hai service của màn Phân quyền.
    `source` (ai-CR-182): kênh người bấm — chỉ để ghi sổ thay đổi (ACCOUNT, không hoàn tác tự động)."""
    try:
        payload = json.loads(_fernet().decrypt(token.encode(), ttl=CONFIRM_TTL_SECONDS))
    except (InvalidToken, ValueError, TypeError) as e:
        raise HTTPException(400, "Đề xuất đã hết hạn hoặc không hợp lệ — nhờ trợ lý đề xuất lại.") from e
    if payload.get("k") != PROPOSAL_KIND or payload.get("u") != user.id:
        raise HTTPException(403, "Đề xuất không thuộc về bạn.")

    for entity, action in REQUIRED_PERMS:
        if not user_has_permission(db, user, entity, action):
            raise HTTPException(403, f"Bạn không còn quyền {entity}.{action} để lập bộ tài khoản.")

    target_id = int(payload.get("t") or 0)
    profile = get_perm_profile(db, user)
    target = get_scoped(db, User, "user", target_id, user, profile, "write")
    if target is None:
        raise HTTPException(404, "Không tìm thấy tài khoản")
    privilege_escalation.block_edit_own_permissions(target_id, user, db)

    final_ids = [int(r) for r in payload.get("roles") or []]
    privilege_escalation.block_missing_roles(db, final_ids)
    privilege_escalation.block_role_escalation(db, user, final_ids)
    _block_admin_removal(db, user, target_id, final_ids)

    #  BM-037: khóa dòng tài khoản đích, tính dấu, so dấu, rồi mới ghi. `assign_roles` / `set_user_scope` tự commit nên khóa chỉ
    #  che bước kiểm: hai lần bấm sát nhau có thể ra 409 thay vì *đã đúng*, nhưng không ghi sai (biên bản rà điểm 1).
    if not payload.get("s"):
        raise HTTPException(400, "Đề xuất đã hết hạn hoặc không hợp lệ — nhờ trợ lý đề xuất lại.")
    #  MySQL chạy REPEATABLE READ: các bước kiểm ở trên đã mở ảnh chụp, đọc sau khóa vẫn thấy số cũ. Commit trước (chưa ghi gì)
    #  để `_pending_writes` / `_account_sig` sau khóa đọc dữ liệu mới nhất (rà mã BM-037 25/12, cùng loại T1).
    db.commit()
    db.query(User.id).filter(User.id == target_id).with_for_update().first()
    pending = _pending_writes(db, target_id, payload)
    if _account_sig(db, target_id, payload.get("req") or []) != payload["s"]:
        if pending:
            db.rollback()
            raise HTTPException(409, STATE_CHANGED)
        return {"target_label": user_service.user_label(db, target_id), "roles": user_service._role_names(db, final_ids),
                "updated": [], "already_done": True, "url": USER_PERMISSION_URL.format(user_id=target_id)}

    old_ids = user_service._role_ids(db, target_id)
    before = _account_snapshot(db, target_id, old_ids)
    updated = []
    for role_id, data in pending:
        if role_id is None:
            user_service.assign_roles(db, target_id, RoleAssign(role_ids=final_ids), user.id)
            updated.append("vai trò")
            continue
        user_service.set_user_scope(db, target_id, role_id, data, user.id)
        role_name = (user_service._role_names(db, [role_id]) or [f"#{role_id}"])[0]
        updated.append(f"phạm vi {role_name}")

    target_label = user_service.user_label(db, target_id)
    if updated:
        #  ai-CR-182: ghi sổ thay đổi (chỉ khi có gì đổi). ACCOUNT không hoàn tác tự động — sửa tay ở Phân quyền.
        from app.modules.assistant import change_service
        change_service.record_change(
            db, user, entity="account_setup", entity_id=target_id, doc_code=target_label[:50],
            action=change_service.ChangeAction.ACCOUNT,
            summary=f"Lập bộ tài khoản {target_label}: {', '.join(updated)}",
            before=before, after=_account_snapshot(db, target_id, user_service._role_ids(db, target_id)),
            after_sig="", source=source)

    return {
        "target_label": target_label,
        "roles": user_service._role_names(db, final_ids),
        "updated": updated,
        "url": USER_PERMISSION_URL.format(user_id=target_id),
    }
