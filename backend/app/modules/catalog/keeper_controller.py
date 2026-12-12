"""Gán thủ kho với kho (bao-CR-810, `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 4.1).

Nhóm *Thủ kho* ở màn chi tiết kho. Xem cần `role.read`, thêm và gỡ cần `role.write` (gán người là việc phân quyền, không thêm khóa
quyền mới). Thủ kho được gán thấy đơn mua hàng có hàng về kho mình ở màn *Nhận hàng theo ĐMH*.
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import require
from app.core.database import get_db
from app.core.response import success
from app.modules.company.model import Company
from app.modules.employee.field_limits import Str255

from .model import Warehouse, WarehouseKeeper

router = APIRouter(prefix="/api/warehouses", tags=["warehouse"])


class KeeperIn(BaseModel):
    user_id: int = Field(ge=1, le=2**63 - 1)
    company_id: int | None = Field(None, ge=1, le=2**63 - 1)    # trống là nhận hàng của mọi công ty
    note: Str255 = ""


def _warehouse(db: Session, warehouse_id: int) -> Warehouse:
    row = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if row is None:
        raise HTTPException(404, "Không tìm thấy kho")
    return row


def _rows(db: Session, warehouse_id: int) -> list[dict]:
    from app.modules.stock.doc_service import _user_names

    keepers = (db.query(WarehouseKeeper).filter(WarehouseKeeper.warehouse_id == warehouse_id)
               .order_by(WarehouseKeeper.id).all())
    names = _user_names(db, {k.user_id for k in keepers})
    company_ids = {k.company_id for k in keepers if k.company_id}
    companies = dict(db.query(Company.id, Company.name).filter(Company.id.in_(company_ids)).all()) if company_ids else {}
    return [{"id": k.id, "warehouse_id": k.warehouse_id, "user_id": k.user_id, "user_name": names.get(k.user_id, ""),
             "company_id": k.company_id, "company_name": companies.get(k.company_id, "") if k.company_id else "Mọi công ty",
             "note": k.note or ""} for k in keepers]


@router.get("/{warehouse_id}/keepers")
def list_warehouse_keepers(warehouse_id: int, db: Session = Depends(get_db), user=Depends(require("role", "read"))):
    """Danh sách thủ kho được gán cho một kho.

    Quyền `role.read`. Mỗi dòng: tài khoản, tên, công ty (trống là mọi công ty), ghi chú. Kho không có: 404.
    """
    _warehouse(db, warehouse_id)
    return success(_rows(db, warehouse_id))


@router.post("/{warehouse_id}/keepers")
def add_warehouse_keeper(warehouse_id: int, data: KeeperIn, db: Session = Depends(get_db),
                         user=Depends(require("role", "write"))):
    """Gán một tài khoản làm thủ kho của kho này (gán kho tổng là gồm mọi kho con).

    Quyền `role.write`. Tài khoản hoặc công ty không có, tài khoản ngưng hoạt động: 400. Đã gán đúng tài khoản, kho, công ty đó: 409.
    """
    from app.modules.user.model import User

    warehouse = _warehouse(db, warehouse_id)
    account = db.query(User.id, User.is_active).filter(User.id == data.user_id).first()
    if account is None:
        raise HTTPException(400, "Tài khoản không tồn tại")
    if not account.is_active:
        raise HTTPException(400, "Tài khoản đã ngưng hoạt động")
    if data.company_id and db.query(Company.id).filter(Company.id == data.company_id).first() is None:
        raise HTTPException(400, "Công ty không tồn tại")
    same = db.query(WarehouseKeeper.id).filter(WarehouseKeeper.warehouse_id == warehouse_id,
                                               WarehouseKeeper.user_id == data.user_id)
    same = (same.filter(WarehouseKeeper.company_id.is_(None)) if data.company_id is None
            else same.filter(WarehouseKeeper.company_id == data.company_id))
    if same.first() is not None:
        raise HTTPException(409, "Tài khoản này đã được gán cho kho với cùng công ty")
    row = WarehouseKeeper(warehouse_id=warehouse_id, user_id=data.user_id, company_id=data.company_id, note=data.note,
                          created_by=user.id, updated_by=user.id)
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Tài khoản này đã được gán cho kho với cùng công ty") from None
    record(db, user.id, "warehouse", warehouse_id, "update", f"Gán thủ kho tài khoản #{data.user_id} cho kho {warehouse.code}")
    return success(_rows(db, warehouse_id), "Đã gán thủ kho", 201)


@router.delete("/{warehouse_id}/keepers/{keeper_id}")
def remove_warehouse_keeper(warehouse_id: int, keeper_id: int, db: Session = Depends(get_db),
                            user=Depends(require("role", "write"))):
    """Gỡ một dòng gán thủ kho khỏi kho.

    Quyền `role.write`. Dòng gán không thuộc kho này: 404.
    """
    warehouse = _warehouse(db, warehouse_id)
    row = db.query(WarehouseKeeper).filter(WarehouseKeeper.id == keeper_id,
                                           WarehouseKeeper.warehouse_id == warehouse_id).first()
    if row is None:
        raise HTTPException(404, "Không tìm thấy dòng gán thủ kho")
    target = row.user_id
    db.delete(row)
    db.commit()
    record(db, user.id, "warehouse", warehouse_id, "update", f"Gỡ thủ kho tài khoản #{target} khỏi kho {warehouse.code}")
    return success(_rows(db, warehouse_id), "Đã gỡ thủ kho")
