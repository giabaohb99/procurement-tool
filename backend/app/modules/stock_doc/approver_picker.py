"""Thông tin người lập và các ô chọn trên phiếu kho (chốt 01/12/2026: đủ ô như YCMH). Khuôn theo `vehicle_booking/approver_picker`.

- **Người lập, bộ phận, chức vụ** chụp từ hồ sơ nhân sự của tài khoản lúc lập, khóa cứng (`requester_snapshot`).
- **Trưởng bộ phận / người liên hệ**: mặc định trưởng phòng (`Department.manager_id`) của bộ phận người lập; chọn lại được trong
  nhân sự đang làm của bộ phận đó.
- **Người duyệt**: ĐÚNG danh sách bước "Người có quyền duyệt" của màn khai luồng (`permission_approvers.holder_profiles` cho
  `stock_doc`): vai trò tick Duyệt phiếu kho với phạm vi Phòng ban / Công ty / Tất cả, không tính Quản trị. Người lập CÓ quyền
  duyệt (vd trưởng bộ phận tự lập phiếu) được chọn chính mình — người chủ chốt 03/12/2026, khác đặt xe.
- **Công ty sở hữu**: mọi pháp nhân đang dùng, trả ngay ở đường của phiếu kho (người lập thường không có `company.read`).
"""
from __future__ import annotations

from types import SimpleNamespace

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.approval import permission_approvers

ENTITY = "stock_doc"


def requester_snapshot(db: Session, user) -> SimpleNamespace:
    """Người lập từ hồ sơ nhân sự. Không có hồ sơ thì lấy email làm tên, bộ phận / công ty để 0."""
    from app.modules.department.model import Department
    from app.modules.employee.model import Employee

    emp = db.get(Employee, user.employee_id) if getattr(user, "employee_id", 0) else None
    dept_id = int((emp.department_id if emp else 0) or 0)
    dept = db.get(Department, dept_id) if dept_id else None
    head_id = int(dept.manager_id or 0) if dept else 0
    head = db.get(Employee, head_id) if head_id else None
    return SimpleNamespace(
        employee_id=int(emp.id) if emp else 0, name=(emp.full_name if emp and emp.full_name else "") or user.email or "",
        position=(emp.position if emp else "") or "", department_id=dept_id, department_name=dept.name if dept else "",
        company_id=int((emp.company_id if emp else 0) or 0), head_of_dept_id=head_id,
        head_of_dept=head.full_name if head else "")


def company_options(db: Session) -> list[dict]:
    from app.modules.company.model import Company

    rows = (db.query(Company.id, Company.code, Company.name, Company.short_name)
            .filter(Company.is_active.is_(True)).order_by(Company.name.asc()).all())
    return [{"id": r.id, "code": r.code or "", "name": r.name, "short_name": r.short_name or ""} for r in rows]


def head_options(db: Session, department_id: int, head_id: int = 0) -> list[dict]:
    """Nhân sự đang làm của bộ phận, trưởng phòng lên đầu. Không có bộ phận thì chỉ còn người đang chọn (nếu có)."""
    from app.modules.employee.model import Employee

    q = db.query(Employee.id, Employee.full_name, Employee.position).filter(Employee.is_active.is_(True))
    rows = q.filter(Employee.department_id == department_id).order_by(Employee.full_name).all() if department_id else []
    if head_id and head_id not in {r.id for r in rows}:
        rows = q.filter(Employee.id == head_id).all() + rows
    out = [{"id": r.id, "name": r.full_name, "position": r.position or ""} for r in rows]
    out.sort(key=lambda o: o["id"] != head_id)
    return out


def approver_options(db: Session) -> list[dict]:
    """Người chọn được làm người duyệt — kèm `user_id` (giá trị lưu vào `approver_user_id`)."""
    users = permission_approvers.holders(db, ENTITY)
    user_of: dict[int, object] = {}
    for u in users:
        user_of.setdefault(u.employee_id, u)
    return [{**row, "user_id": user_of[row["employee_id"]].id}
            for row in permission_approvers.holder_profiles(db, ENTITY) if row["employee_id"] in user_of]


def pick_options(db: Session, user) -> dict:
    """Một lượt gọi cho phần đầu phiếu: người lập (chụp), công ty, trưởng bộ phận, người duyệt."""
    me = requester_snapshot(db, user)
    return {"requester": vars(me), "companies": company_options(db),
            "heads": head_options(db, me.department_id, me.head_of_dept_id), "approvers": approver_options(db)}


def employee_of_user(db: Session, user_id: int) -> int:
    from app.modules.user.model import User

    if not user_id:
        return 0
    u = db.get(User, int(user_id))
    return int(u.employee_id or 0) if u else 0


def user_of_employee(db: Session, employee_id: int) -> int:
    """Tài khoản mở (id nhỏ nhất) của một hồ sơ — để mặc định người duyệt = trưởng bộ phận."""
    from app.modules.user.model import User

    if not employee_id:
        return 0
    row = (db.query(User.id).filter(User.employee_id == employee_id, User.is_active.is_(True))
           .order_by(User.id).first())
    return int(row[0]) if row else 0


def is_holder(db: Session, user_id: int) -> bool:
    return bool(user_id) and int(user_id) in {u.id for u in permission_approvers.holders(db, ENTITY)}


def check_company(db: Session, company_id: int, label: str = "Công ty sở hữu") -> None:
    from app.modules.company.model import Company

    c = db.get(Company, int(company_id)) if company_id else None
    if c is None or not c.is_active:
        raise HTTPException(422, f"{label} không có trong danh mục Công ty hoặc đã ngừng dùng")


def check_head(db: Session, head_id: int) -> str:
    """Trưởng bộ phận / người liên hệ phải là hồ sơ nhân sự đang làm. Trả họ tên."""
    from app.modules.employee.model import Employee

    if not head_id:
        return ""
    emp = db.get(Employee, int(head_id))
    if emp is None or not emp.is_active:
        raise HTTPException(422, "Trưởng bộ phận / người liên hệ không có trong danh sách nhân sự đang làm")
    return emp.full_name or ""


def check_approver(db: Session, approver_user_id: int) -> None:
    """Người duyệt phải còn quyền Duyệt phiếu kho. Chọn chính mình được nếu mình có quyền đó (chốt 03/12/2026)."""
    if not approver_user_id:
        raise HTTPException(422, "Chọn Trưởng phòng phê duyệt trước khi trình")
    if not is_holder(db, approver_user_id):
        raise HTTPException(422, "Người duyệt đã chọn không có quyền duyệt phiếu kho, chọn lại")
