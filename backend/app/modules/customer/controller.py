"""Đường API khách hàng của tab CRM (kế hoạch doc/plans/261207 P8, SX-DH-01…07).

Khóa `customer`, phạm vi công ty / phòng ban / người phụ trách (`owner_user_id`): nhân viên KD thấy khách mình phụ trách, trưởng
bộ phận thấy khách của phòng. Đọc một khách qua `get_scoped`. Điện thoại, email là dữ liệu cá nhân — chỉ người xem được khách
mới nhận; xuất Excel ghi nhật ký.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import service
from .model import Customer
from .schema import CustomerCreate, CustomerUpdate

ENTITY = service.ENTITY
router = APIRouter(prefix="/api/customers", tags=["customer"])
FILTERABLE = ["customer_group", "customer_type", "owner_user_id", "company_id", "department_id", "is_active"]


def _load(db: Session, customer_id: int, user, action: str = "read") -> Customer:
    cust = get_scoped(db, Customer, ENTITY, customer_id, user, get_perm_profile(db, user), action)
    if cust is None:
        raise HTTPException(404, "Không tìm thấy khách hàng")
    return cust


def _scoped_query(db: Session, request: Request, user):
    query = db.query(Customer).filter(Customer.is_deleted.is_(False))
    query = apply_filters(query, Customer, request, FILTERABLE)
    keyword = (request.query_params.get("search") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(Customer.code.like(like) | Customer.name.like(like) | Customer.tax_code.like(like)
                             | Customer.phone.like(like) | Customer.short_name.like(like))
    return apply_scope(query, Customer, ENTITY, user, get_perm_profile(db, user))


@router.get("")
def list_customers(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                   user=Depends(require(ENTITY, "read"))):
    """Danh sách khách hàng trong phạm vi. `search` tìm theo mã, tên, tên ngắn, mã số thuế, điện thoại."""
    query = apply_sort_from_request(_scoped_query(db, request, user), Customer, request, default=Customer.id.desc())
    total = query.count()
    return success({"total": total, "items": service.serialize(db, query.offset(pg["offset"]).limit(pg["limit"]).all())})


@router.get("/options")
def list_customer_options(request: Request, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Ô chọn khách trên đơn hàng: tối đa 50 khách đang dùng trong phạm vi, kèm liên hệ chính, địa chỉ giao mặc định và số ngày
    được nợ để đơn tự điền."""
    query = _scoped_query(db, request, user).filter(Customer.is_active.is_(True)).order_by(Customer.name).limit(50)
    return success([{"id": c.id, "code": c.code, "name": c.name, "tax_code": c.tax_code,
                     "customer_group": c.customer_group, **service.defaults_for_order(db, c)} for c in query.all()])


@router.get("/{customer_id}")
def get_customer(customer_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một khách kèm liên hệ và địa chỉ giao. 404 khi không có hoặc ngoài phạm vi."""
    return success(service.serialize(db, [_load(db, customer_id, user)], with_children=True)[0])


@router.get("/{customer_id}/orders")
def list_customer_orders(customer_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Đơn hàng của một khách mà người xem có quyền xem đơn (tab Đơn hàng trên trang khách)."""
    from app.core.auth import user_has_permission
    from app.modules.sales_order import service as so_service
    from app.modules.sales_order.model import SalesOrder

    cust = _load(db, customer_id, user)
    if not user_has_permission(db, user, "sales_order", "read"):
        return success({"total": 0, "items": []})
    query = apply_scope(db.query(SalesOrder).filter(SalesOrder.customer_id == cust.id, SalesOrder.is_deleted.is_(False)),
                        SalesOrder, "sales_order", user, get_perm_profile(db, user)).order_by(SalesOrder.id.desc())
    items = so_service.serialize(db, query.limit(200).all(), user)
    return success({"total": len(items), "items": items})


@router.post("")
def create_customer(body: CustomerCreate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Thêm khách. 409 khi trùng mã số thuế; 422 khi khách nội bộ chưa chọn công ty. Trùng tên / điện thoại trả `warnings`."""
    cust, warnings = service.create(db, body, user)
    record(db, user.id, ENTITY, cust.id, "create", f"Thêm khách hàng {cust.code} — {cust.name}", doc_code=cust.code,
           commit=False)
    db.commit()
    return success({**service.serialize(db, [cust], with_children=True)[0], "warnings": warnings}, "Đã thêm khách hàng")


@router.patch("/{customer_id}")
def update_customer(customer_id: int, body: CustomerUpdate, db: Session = Depends(get_db),
                    user=Depends(require(ENTITY, "write"))):
    """Sửa khách (gửi `contacts` / `addresses` là thay cả bộ). 409 khi trùng mã số thuế."""
    cust = _load(db, customer_id, user, "write")
    warnings = service.update(db, cust, body, user)
    record(db, user.id, ENTITY, cust.id, "update", f"Sửa khách hàng {cust.code}", doc_code=cust.code, commit=False)
    db.commit()
    return success({**service.serialize(db, [cust], with_children=True)[0], "warnings": warnings}, "Đã lưu khách hàng")


@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "delete"))):
    """Xóa mềm khách chưa có đơn hàng; đã có đơn thì chỉ ngưng dùng (400)."""
    cust = _load(db, customer_id, user, "delete")
    service.delete(db, cust, user)
    record(db, user.id, ENTITY, cust.id, "delete", f"Xóa khách hàng {cust.code}", doc_code=cust.code, commit=False)
    db.commit()
    return success(None, "Đã xóa khách hàng")
