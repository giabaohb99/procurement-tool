"""Nghiệp vụ khách hàng (kế hoạch 261207 P8, SX-DH-01…07). Hàm không commit; controller commit một lần.

- Mã `KH` + số tự sinh (`generate_code`, có khóa dòng). Người phụ trách mặc định là người lập; phòng ban và công ty mặc định theo
  hồ sơ nhân sự của người lập.
- **Kiểm trùng ở tầng dịch vụ:** trùng mã số thuế (khác rỗng) với khách đang dùng → 409; trùng tên hoặc số điện thoại → không
  chặn, trả về `warnings` để màn hiện nhắc.
- Khách **nội bộ tập đoàn** (chốt 07/12/2026) bắt buộc chọn công ty trong danh mục.
- Một liên hệ chính, một địa chỉ mặc định: gửi nhiều thì giữ cái đầu tiên được đánh dấu.
"""
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.production_codes import CustomerGroup, label_of

from .model import Customer, CustomerAddress, CustomerContact

ENTITY = "customer"
CODE_PREFIX = "KH"


def _employee_of(db: Session, user):
    from app.modules.employee.model import Employee

    return db.get(Employee, user.employee_id) if getattr(user, "employee_id", 0) else None


def _check_internal(db: Session, cust: Customer) -> None:
    from app.modules.company.model import Company

    if int(cust.customer_group) != CustomerGroup.INTERNAL:
        cust.internal_company_id = 0
        return
    company = db.get(Company, int(cust.internal_company_id or 0)) if cust.internal_company_id else None
    if company is None or not company.is_active:
        raise HTTPException(422, "Khách nội bộ tập đoàn phải chọn công ty trong danh mục Công ty")


def _check_tax_code(db: Session, cust: Customer) -> None:
    code = (cust.tax_code or "").strip()
    cust.tax_code = code
    if not code:
        return
    dup = (db.query(Customer.code).filter(Customer.tax_code == code, Customer.is_deleted.is_(False),
                                          Customer.id != (cust.id or 0)).first())
    if dup:
        raise HTTPException(409, f"Mã số thuế {code} đã có ở khách {dup[0]}")


def duplicate_warnings(db: Session, cust: Customer) -> list[str]:
    """Nhắc trùng tên / số điện thoại với khách khác (không chặn)."""
    out = []
    base = db.query(Customer.code).filter(Customer.is_deleted.is_(False), Customer.id != (cust.id or 0))
    hit = base.filter(func.lower(Customer.name) == cust.name.strip().lower()).first()
    if hit:
        out.append(f"Trùng tên với khách {hit[0]}")
    if cust.phone:
        hit = base.filter(Customer.phone == cust.phone.strip()).first()
        if hit:
            out.append(f"Trùng số điện thoại với khách {hit[0]}")
    return out


def _replace_children(db: Session, cust: Customer, contacts, addresses, user_id: int) -> None:
    if contacts is not None:
        db.query(CustomerContact).filter(CustomerContact.customer_id == cust.id).delete()
        primary_set = False
        for c in contacts:
            is_primary = bool(c.is_primary) and not primary_set
            primary_set = primary_set or is_primary
            db.add(CustomerContact(customer_id=cust.id, name=c.name, position=c.position, phone=c.phone.strip(),
                                   email=c.email.strip(), is_primary=is_primary, note=c.note, created_by=user_id,
                                   updated_by=user_id))
    if addresses is not None:
        db.query(CustomerAddress).filter(CustomerAddress.customer_id == cust.id).delete()
        default_set = False
        for a in addresses:
            if not a.address.strip():
                continue
            is_default = bool(a.is_default) and not default_set
            default_set = default_set or is_default
            db.add(CustomerAddress(customer_id=cust.id, label=a.label, receiver=a.receiver, phone=a.phone.strip(),
                                   address=a.address.strip(), is_default=is_default, created_by=user_id,
                                   updated_by=user_id))


_SCALARS = ("name", "short_name", "customer_type", "customer_group", "internal_company_id", "tax_code", "address", "phone",
            "email", "owner_user_id", "company_id", "brand", "credit_limit", "payment_days", "note", "is_active")


def create(db: Session, data, user) -> tuple[Customer, list[str]]:
    from app.core.utils import generate_code

    emp = _employee_of(db, user)
    cust = Customer(**{k: getattr(data, k) for k in _SCALARS}, created_by=user.id, updated_by=user.id)
    cust.owner_user_id = int(data.owner_user_id or user.id)
    cust.department_id = int((emp.department_id if emp else 0) or 0)
    cust.company_id = int(data.company_id or (emp.company_id if emp else 0) or 0)
    _check_internal(db, cust)
    _check_tax_code(db, cust)
    warnings = duplicate_warnings(db, cust)
    cust.code = generate_code(db, Customer, CODE_PREFIX)
    db.add(cust)
    db.flush()
    _replace_children(db, cust, data.contacts, data.addresses, user.id)
    db.flush()
    return cust, warnings


def update(db: Session, cust: Customer, data, user) -> list[str]:
    fields = data.model_fields_set
    for k in _SCALARS:
        if k in fields and getattr(data, k) is not None:
            setattr(cust, k, getattr(data, k))
    if "name" in fields and not (cust.name or "").strip():
        raise HTTPException(422, "Tên khách hàng không được trống")
    _check_internal(db, cust)
    _check_tax_code(db, cust)
    cust.updated_by = user.id
    _replace_children(db, cust, data.contacts if "contacts" in fields else None,
                      data.addresses if "addresses" in fields else None, user.id)
    db.flush()
    return duplicate_warnings(db, cust)


def delete(db: Session, cust: Customer, user) -> None:
    from datetime import datetime

    from app.modules.sales_order.model import SalesOrder

    if db.query(SalesOrder.id).filter(SalesOrder.customer_id == cust.id, SalesOrder.is_deleted.is_(False)).first():
        raise HTTPException(400, f"Khách {cust.code} đã có đơn hàng, chỉ ngưng dùng được, không xóa")
    cust.is_deleted, cust.deleted_at, cust.deleted_by = True, datetime.now(), user.id


# ── Đọc ───────────────────────────────────────────────────────────────────────

def _names(db: Session, custs: list[Customer]) -> tuple[dict, dict, dict]:
    from app.modules.company.model import Company
    from app.modules.department.model import Department
    from app.modules.user.model import User

    cids = {c.company_id for c in custs} | {c.internal_company_id for c in custs}
    companies = {r.id: r.name for r in db.query(Company.id, Company.name).filter(Company.id.in_(cids - {0}))} if cids else {}
    dids = {c.department_id for c in custs} - {0}
    depts = {r.id: r.name for r in db.query(Department.id, Department.name).filter(Department.id.in_(dids))} if dids else {}
    uids = {c.owner_user_id for c in custs} - {0}
    users = {}
    if uids:
        from app.core.audit import resolve_actor

        users = {uid: resolve_actor(db, uid) for uid in uids if db.get(User, uid)}
    return companies, depts, users


def serialize(db: Session, custs: list[Customer], with_children: bool = False) -> list[dict]:
    companies, depts, users = _names(db, custs)
    out = []
    for c in custs:
        row = {k: getattr(c, k) for k in ("id", "code", *_SCALARS, "department_id", "created_at", "updated_at",
                                         "created_by")}
        row["credit_limit"] = float(c.credit_limit or 0)
        row.update(customer_type_label=label_of("customer_type", c.customer_type),
                   customer_group_label=label_of("customer_group", c.customer_group),
                   company_name=companies.get(c.company_id, ""),
                   internal_company_name=companies.get(c.internal_company_id, ""),
                   department_name=depts.get(c.department_id, ""), owner_name=users.get(c.owner_user_id, ""))
        if with_children:
            row["contacts"] = [{k: getattr(x, k) for k in ("id", "name", "position", "phone", "email", "is_primary", "note")}
                               for x in db.query(CustomerContact).filter(CustomerContact.customer_id == c.id)
                               .order_by(CustomerContact.is_primary.desc(), CustomerContact.id)]
            row["addresses"] = [{k: getattr(x, k) for k in ("id", "label", "receiver", "phone", "address", "is_default")}
                                for x in db.query(CustomerAddress).filter(CustomerAddress.customer_id == c.id)
                                .order_by(CustomerAddress.is_default.desc(), CustomerAddress.id)]
        out.append(row)
    return out


def defaults_for_order(db: Session, cust: Customer) -> dict:
    """Dữ liệu đổ vào đơn hàng khi chọn khách: liên hệ chính, địa chỉ mặc định, số ngày được nợ."""
    contact = (db.query(CustomerContact).filter(CustomerContact.customer_id == cust.id)
               .order_by(CustomerContact.is_primary.desc(), CustomerContact.id).first())
    addr = (db.query(CustomerAddress).filter(CustomerAddress.customer_id == cust.id)
            .order_by(CustomerAddress.is_default.desc(), CustomerAddress.id).first())
    return {"customer_id": cust.id, "customer_code": cust.code, "customer_name": cust.name,
            "contact_id": contact.id if contact else 0, "contact_name": contact.name if contact else "",
            "payment_days": int(cust.payment_days or 0),
            "receiver_name": (addr.receiver if addr else "") or (contact.name if contact else ""),
            "receiver_phone": (addr.phone if addr else "") or (contact.phone if contact else "") or cust.phone,
            "delivery_address": (addr.address if addr else "") or cust.address}
