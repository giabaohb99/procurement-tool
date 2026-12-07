"""Khớp người dùng / công ty / phòng ban của webvpn sang bản ghi ERP (duoc-CR-805).

Ánh xạ là cột CỦA ERP (`employee_id`, `company_id`, `erp_id`, `match_method`) — không bao giờ đẩy sang webvpn.

* Người dùng: mã NV (`employee_code` ↔ `tab_employee.code`, không phân biệt hoa thường) trước, lùi về email công việc.
* Công ty: mã (`code`) trước, lùi về mã số thuế. Phòng ban: mã. Tên KHÔNG dùng để khớp (tên trôi, xem `LegacyIdMixin`).
* Dòng `match_method = MANUAL` (người dùng ERP gán tay) không bao giờ bị khớp tự động đè; chỉ làm mới pháp nhân chụp lại.
* Khớp lại xong mà nhân sự / pháp nhân đổi thì chụp lại `employee_id` + `company_id` trên MỌI quyền, thiết bị, phiên của
  người đó (luật 7 của thiết kế) — bậc `company` của phạm vi đọc ảnh chụp này.
"""
from sqlalchemy import func, update
from sqlalchemy.orm import Session

from app.core.vpn_codes import VpnMatchMethod, VpnOrgKind
from app.modules.company.model import Company
from app.modules.department.model import Department
from app.modules.employee.model import Employee

from .model import VpnAccess, VpnAppSession, VpnDevice, VpnRemoteOrg, VpnRemoteUser, VpnSession

#  Bảng mang ảnh chụp nhân sự của người dùng webvpn.
SNAPSHOT_MODELS = (VpnAccess, VpnDevice, VpnSession, VpnAppSession)


def _find_employee(db: Session, row: VpnRemoteUser) -> tuple[Employee | None, VpnMatchMethod]:
    if row.employee_code:
        emp = db.query(Employee).filter(func.lower(Employee.code) == row.employee_code.lower()).first()
        if emp:
            return emp, VpnMatchMethod.BY_CODE
    if row.email:
        #  Email không bảo đảm duy nhất bên ERP: chỉ khớp khi ra ĐÚNG một người, kẻo gán bừa người trùng email.
        found = db.query(Employee).filter(func.lower(Employee.email) == row.email.lower()).limit(2).all()
        if len(found) == 1:
            return found[0], VpnMatchMethod.BY_ALT_KEY
    return None, VpnMatchMethod.UNMATCHED


def match_remote_user(db: Session, row: VpnRemoteUser) -> bool:
    """Khớp (hoặc làm mới) nhân sự ERP của một người dùng webvpn. Trả True khi ảnh chụp đổi → nơi gọi chụp lại."""
    before = (row.employee_id, row.company_id)
    if row.match_method == int(VpnMatchMethod.MANUAL):
        emp = db.get(Employee, row.employee_id) if row.employee_id else None
    else:
        emp, method = _find_employee(db, row)
        row.match_method = int(method)
        row.employee_id = emp.id if emp else 0
    row.company_id = int(emp.company_id or 0) if emp else 0
    return (row.employee_id, row.company_id) != before


def resnapshot_dependents(db: Session, row: VpnRemoteUser) -> None:
    """Chép `employee_id` + `company_id` mới xuống mọi dòng phụ thuộc của người dùng webvpn này."""
    for model in SNAPSHOT_MODELS:
        db.execute(update(model).where(model.remote_user_id == row.id)
                   .values(employee_id=row.employee_id, company_id=row.company_id))


def match_remote_org(db: Session, row: VpnRemoteOrg) -> None:
    if row.match_method == int(VpnMatchMethod.MANUAL):
        return
    found, method = None, VpnMatchMethod.UNMATCHED
    if row.kind == int(VpnOrgKind.COMPANY):
        if row.code:
            found = db.query(Company).filter(func.lower(Company.code) == row.code.lower()).first()
            method = VpnMatchMethod.BY_CODE
        if not found and row.tax_code:
            found = db.query(Company).filter(Company.tax_code == row.tax_code).first()
            method = VpnMatchMethod.BY_ALT_KEY
    elif row.code:
        found = db.query(Department).filter(func.lower(Department.code) == row.code.lower()).first()
        method = VpnMatchMethod.BY_CODE
    row.erp_id = found.id if found else 0
    row.match_method = int(method if found else VpnMatchMethod.UNMATCHED)
