"""Cấp tài khoản app VPN cho một nhân sự ERP (đồng bộ hai chiều, duoc-CR-805, anh Được 08/12/2026).

Tài khoản đăng nhập app nằm BÊN WEBVPN (app máy bàn giữ nguyên, gọi webvpn). ERP gửi lệnh `user.create` mang mã NV, họ
tên, email, công ty, phòng ban lấy từ hồ sơ nhân sự; webvpn tạo người dùng vai trò Nhân viên theo đúng luật của nó (cấy
quyền mặc định theo công ty / phòng ban, gửi mail cấp tài khoản có mật khẩu = mã NV + link đặt mật khẩu) rồi bắn sự kiện
về, bản gương ERP có người mới và tự khớp nhân sự theo mã NV. Webvpn tắt thì lệnh báo 502, ERP vẫn chạy bình thường.
"""
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.core.audit import record
from app.core.scoping import apply_scope, get_scoped
from app.modules.company.model import Company
from app.modules.department.model import Department
from app.modules.employee.model import Employee
from app.modules.sync_log.constants import SyncAction

from .command_client import send_command
from .model import VpnRemoteOrg, VpnRemoteUser
from .write_service import VpnWriteNotFound

#  Trần cột bên webvpn (`users.phone` String(20), `employee_code` String(50)).
WEBVPN_PHONE_MAX = 20


class VpnAccountInvalid(Exception):
    """Hồ sơ nhân sự chưa đủ để cấp tài khoản (đã có tài khoản, thiếu email, công ty / phòng ban chưa có bên webvpn)."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


def _remote_org_id(db: Session, kind: vc.VpnOrgKind, erp_id: int) -> int | None:
    """Id webvpn của công ty / phòng ban ERP (qua cột ánh xạ `erp_id` của bản gương)."""
    if not erp_id:
        return None
    row = (db.query(VpnRemoteOrg)
           .filter(VpnRemoteOrg.kind == int(kind), VpnRemoteOrg.erp_id == erp_id,
                   VpnRemoteOrg.is_deleted.is_(False), VpnRemoteOrg.remote_id.isnot(None))
           .order_by(VpnRemoteOrg.id).first())
    return row.remote_id if row else None


def _existing_account(db: Session, employee: Employee) -> VpnRemoteUser | None:
    """Người dùng webvpn đã ứng với nhân sự này: đã khớp, hoặc trùng mã NV / email (webvpn sẽ từ chối trùng)."""
    conds = [VpnRemoteUser.employee_id == employee.id, func.lower(VpnRemoteUser.employee_code) == employee.code.lower()]
    if employee.email:
        conds.append(func.lower(VpnRemoteUser.email) == employee.email.strip().lower())
    return db.query(VpnRemoteUser).filter(VpnRemoteUser.is_deleted.is_(False), or_(*conds)).first()


def get_blocker(db: Session, employee: Employee) -> str:
    """Lý do CHƯA cấp được (rỗng = cấp được). Một câu, để ô chọn hiện ngay cho người bấm."""
    if _existing_account(db, employee) is not None:
        return "Đã có tài khoản VPN"
    if not (employee.email or "").strip():
        return "Hồ sơ chưa có email"
    if _remote_org_id(db, vc.VpnOrgKind.COMPANY, employee.company_id) is None:
        return "Công ty của nhân sự chưa có bên webvpn"
    if _remote_org_id(db, vc.VpnOrgKind.DEPARTMENT, employee.department_id) is None:
        return "Phòng ban của nhân sự chưa có bên webvpn"
    return ""


def list_candidates(db: Session, user, profile: dict) -> list[dict]:
    """Nhân sự đang làm, trong phạm vi XEM nhân sự của người bấm, kèm lý do chưa cấp được (nếu có)."""
    query = apply_scope(db.query(Employee).filter(Employee.is_active.is_(True)), Employee, "employee", user, profile)
    employees = query.order_by(Employee.full_name, Employee.id).all()
    companies = {c.id: c.name for c in db.query(Company.id, Company.name)}
    departments = {d.id: d.name for d in db.query(Department.id, Department.name)}
    return [{"id": e.id, "code": e.code, "full_name": e.full_name, "email": e.email or "",
             "company_name": companies.get(e.company_id, ""), "department_name": departments.get(e.department_id, ""),
             "blocker": get_blocker(db, e)} for e in employees]


def create_account(db: Session, user, profile: dict, employee_id: int) -> int:
    """Gửi `user.create` sang webvpn và chờ kết quả. Trả id người dùng BÊN WEBVPN."""
    employee = get_scoped(db, Employee, "employee", employee_id, user, profile)
    if employee is None:
        raise VpnWriteNotFound()
    blocker = get_blocker(db, employee)
    if blocker:
        raise VpnAccountInvalid(blocker)
    data = {"employee_code": employee.code, "full_name": employee.full_name, "email": employee.email.strip(),
            "company_ids": [_remote_org_id(db, vc.VpnOrgKind.COMPANY, employee.company_id)],
            "department_ids": [_remote_org_id(db, vc.VpnOrgKind.DEPARTMENT, employee.department_id)]}
    if employee.phone:
        data["phone"] = employee.phone.strip()[:WEBVPN_PHONE_MAX]
    result = send_command(db, command_type="user.create", data=data, entity="user", local_id=employee.id,
                          action=int(SyncAction.CREATE))
    remote_id = int(result.get("user_id") or 0)
    record(db, user.id, "vpn_access", employee.id, "vpn_account_create",
           f"Cấp tài khoản VPN cho {employee.code} - {employee.full_name} từ ERP")
    return remote_id
