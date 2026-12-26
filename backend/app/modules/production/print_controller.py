"""Đường in của Đơn hàng sản xuất (hop-dong-api 6.10, 7.5; thiết kế mẫu in mục 9). TỆP CỦA AGENT 3.

Quyền `production_order.print`. Phạm vi đọc như trang chi tiết đơn: trong phạm vi xem, hoặc đang được giao duyệt đơn này;
đơn ngoài phạm vi trả 404 cùng câu với đơn không tồn tại.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import get_scoped

from . import print_service
from .model import ProductionOrder
from .order_approval_bridge import ENTITY, order_for_approver

router = APIRouter(prefix="/api/production-orders", tags=["production_order_print"])


def _readable(db: Session, oid: int, user) -> ProductionOrder:
    order = get_scoped(db, ProductionOrder, ENTITY, oid, user, get_perm_profile(db, user), "read")
    if order is None:
        order = order_for_approver(db, oid, user)
    if order is None:
        raise HTTPException(404, "Không tìm thấy đơn hàng sản xuất")
    return order


@router.get("/{oid}/print-preview")
def print_preview(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "print"))):
    """JSON cho hộp xem trước *In*: đầu đơn, 18 cột, các dòng, dải *BẢN NHÁP* khi đơn chưa đủ duyệt."""
    return success(print_service.print_preview(db, _readable(db, oid, user)))


@router.get("/{oid}/print")
def print_order(oid: int, format: str = Query("xlsx"), db: Session = Depends(get_db),
                user=Depends(require(ENTITY, "print"))):
    """Tệp Excel đơn gửi nơi gia công theo mẫu mặc định (T30)."""
    if format != "xlsx":
        raise HTTPException(400, "Chỉ in được ra tệp Excel (format=xlsx)")
    content, name = print_service.print_xlsx(db, _readable(db, oid, user))
    return print_service.xlsx_download(content, name)


@router.get("/{oid}/receiving-list")
def receiving_list(oid: int, format: str = Query("xlsx"), db: Session = Depends(get_db),
                   user=Depends(require(ENTITY, "print"))):
    """Danh sách hàng cần nhận (T33): `format=json` cho trang in, mặc định tệp Excel."""
    order = _readable(db, oid, user)
    if format == "json":
        return success(print_service.receiving_list_json(db, order))
    if format != "xlsx":
        raise HTTPException(400, "format chỉ nhận json hoặc xlsx")
    content, name = print_service.receiving_list_xlsx(db, order)
    return print_service.xlsx_download(content, name)
