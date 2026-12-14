"""Đường API ba bảng theo dõi của Điều phối sản xuất và bảng phân công chuyên viên (11/12/2026, `board_service.py`).

Tiến độ sản xuất, Tiến độ gia công, Quản lý nhập kho: quyền `production_order.read`, phạm vi `apply_scope` / `get_scoped` của
khóa đó trên đơn sản xuất. Phân công chuyên viên điều phối: xem bằng `production_dispatch.read`; sửa bằng `production_dispatch`
`approve` (Trưởng bộ phận sản xuất) hoặc `write` (Admin sản xuất). Bảng phân công là danh mục dùng chung, không lọc phạm vi.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require, require_any
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import board_service as board
from .model import ProductionOrder, ProductionOrderLine
from .schema import CoordinatorAssignmentIn
from .service import can_see_price

ENTITY = "production_order"
router = APIRouter(prefix="/api/production", tags=["production_order"])
_DECIDE = require_any(("production_dispatch", "approve"), ("production_dispatch", "write"))


def _scoped(query, db: Session, user):
    return apply_scope(query, ProductionOrder, ENTITY, user, get_perm_profile(db, user))


def _page(query, pg: dict):
    total = query.count()
    return total, query.offset(pg["offset"]).limit(pg["limit"]).all()


@router.get("/progress")
def list_production_progress(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                             user=Depends(require(ENTITY, "read"))):
    """Tiến độ sản xuất: các dòng sản phẩm đang sản xuất (đơn đã xác nhận, chưa hoàn thành, dòng chưa Hoàn thành / Hủy đơn).

    Lọc `search`, `supplier_id`, `coordinator_employee_id`, `stage`, `company_id`, `mine=1`; xếp `sort_by` = order_code,
    product_code, production_due, supplier_ready_date, customer_name. Mỗi dòng có SL cần, đã sẵn kho, đã nhận, chưa SX, số ngày trễ.
    """
    query = _scoped(board.progress_query(db, request, user), db, user)
    query = board.sort_query(query, request, board.PROGRESS_SORT, ProductionOrderLine.id,
                             [ProductionOrder.production_due.is_(None), ProductionOrder.production_due, ProductionOrderLine.id])
    total, pairs = _page(query, pg)
    return success({"total": total, "items": board.progress_rows(db, pairs)})


@router.get("/batches")
def list_production_batches(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                            user=Depends(require(ENTITY, "read"))):
    """Tiến độ gia công: mỗi dòng là một lần sản xuất / nhận hàng của dòng đơn hàng đã sang sản xuất.

    Lọc như Tiến độ sản xuất, thêm `state` = pending (chưa nhận đủ lần đó) / received, `from` / `to` theo ngày sẵn kho NCC; xếp
    `sort_by` = ready_date, received_date, order_code, product_code, committed_date. Chỉ đọc; ghi ở bảng Quản lý nhập kho.
    """
    from app.modules.sales_order.model import SalesOrderLineBatch as B

    query = _scoped(board.batch_query(db, request, user), db, user)
    query = board.sort_query(query, request, board.batch_sort(), B.id, [B.ready_date.desc(), B.id.desc()])
    total, triples = _page(query, pg)
    return success({"total": total, "items": board.batch_rows(db, triples)})


@router.get("/stock-in")
def list_production_stock_in(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                             user=Depends(require(ENTITY, "read"))):
    """Quản lý nhập kho: mỗi dòng đơn sản xuất đã xác nhận một dòng — SL cần, đã sẵn kho NCC, đã nhận, đã nhập kho thành phẩm,
    còn tại NCC, kho nhận, đơn vị vận chuyển, chi phí vận chuyển, số lần có hóa đơn.

    Lọc như Tiến độ sản xuất, thêm `state` = open (chưa nhập kho đủ) / done; xếp như Tiến độ sản xuất.
    """
    query = _scoped(board.stock_in_query(db, request, user), db, user)
    query = board.sort_query(query, request, board.PROGRESS_SORT, ProductionOrderLine.id,
                             [ProductionOrder.id.desc(), ProductionOrderLine.line_no])
    total, pairs = _page(query, pg)
    return success({"total": total, "items": board.stock_in_rows(db, pairs)})


@router.get("/stock-in/{line_id}")
def get_production_stock_in(line_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một dòng của bảng Quản lý nhập kho kèm đủ các lần (có `id`), các lần NCC báo có hàng / nhập kho thành phẩm và danh sách đơn
    vị vận chuyển. Ghi các lần bằng `PUT /api/sales-orders/{sales_order_id}/lines/{sales_order_line_id}/batches`."""
    line = db.query(ProductionOrderLine).filter(ProductionOrderLine.id == line_id).first()   # phạm vi lọc qua đơn ở dòng dưới
    po = get_scoped(db, ProductionOrder, ENTITY, line.order_id, user, get_perm_profile(db, user), "read") if line else None
    if line is None or po is None or po.is_deleted:
        raise HTTPException(404, "Không tìm thấy dòng đơn sản xuất")
    return success(board.stock_in_detail(db, line, po, can_see_price(db, user)))


@router.get("/coordinator-assignments")
def list_coordinator_assignments(db: Session = Depends(get_db), user=Depends(require("production_dispatch", "read"))):
    """Bảng phân công chuyên viên điều phối theo NCC gia công: người chính, người dự phòng, phòng phụ trách, số dòng đơn đang mở."""
    return success({"items": board.assignment_rows(db), "can_edit": True if _can_edit(db, user) else False})


def _can_edit(db: Session, user) -> bool:
    from app.core.auth import user_has_permission

    return any(user_has_permission(db, user, "production_dispatch", a) for a in ("approve", "write"))


@router.put("/coordinator-assignments/{supplier_id}")
def save_coordinator_assignment(supplier_id: int, body: CoordinatorAssignmentIn, db: Session = Depends(get_db),
                                user=Depends(_DECIDE)):
    """Lưu phân công của một NCC (có rồi thì cập nhật, chưa có thì tạo); chép người chính vào CVSX phụ trách của NCC. 422 khi người
    đã nghỉ hoặc người dự phòng trùng người chính."""
    row = board.save_assignment(db, supplier_id, body, user)
    record(db, user.id, "production_dispatch", row.id, "update", f"Phân công chuyên viên điều phối NCC {supplier_id}",
           commit=False)
    db.commit()
    return success({"id": row.id}, "Đã lưu phân công")


@router.delete("/coordinator-assignments/{supplier_id}")
def delete_coordinator_assignment(supplier_id: int, db: Session = Depends(get_db), user=Depends(_DECIDE)):
    """Xóa dòng phân công của một NCC (CVSX phụ trách ghi trên NCC giữ nguyên)."""
    board.delete_assignment(db, supplier_id)
    record(db, user.id, "production_dispatch", 0, "delete", f"Xóa phân công chuyên viên điều phối NCC {supplier_id}",
           commit=False)
    db.commit()
    return success(None, "Đã xóa phân công")


@router.post("/coordinator-assignments/auto")
def auto_coordinator_assignments(db: Session = Depends(get_db), user=Depends(_DECIDE)):
    """Tạo phân công tự động cho mọi NCC đã có CVSX phụ trách mà chưa có dòng phân công (không đè dòng đã có)."""
    made = board.auto_assign(db, user)
    record(db, user.id, "production_dispatch", 0, "create", f"Tạo phân công tự động: {', '.join(made) or 'không có NCC mới'}",
           commit=False)
    db.commit()
    return success({"created": made}, f"Đã tạo {len(made)} dòng phân công")
