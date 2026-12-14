"""Gán thủ kho với kho (bao-CR-810, `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 4.1).

Nhóm *Thủ kho* ở màn chi tiết kho. Xem cần `role.read`, thêm và gỡ cần `role.write` (gán người là việc phân quyền, không thêm khóa
quyền mới). Thủ kho được gán thấy đơn mua hàng có hàng về kho mình ở màn *Nhận hàng theo ĐMH*.

Từ bao-CR-810 cụm b gán theo kho vật lý ở `/api/stock/sites/{id}/keepers`; đường này không nhận gán vào kho con đã xếp (400 kèm tên
kho vật lý cha), kho cũ chưa xếp vẫn gán như trước.
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.auth import require
from app.core.database import get_db
from app.core.response import success
from app.core.stock_codes import WarehouseLevel
from app.modules.employee.field_limits import Str255

from . import keeper_service
from .model import Warehouse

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


def _site_parent(db: Session, warehouse: Warehouse) -> Warehouse | None:
    """Kho vật lý cha của một kho con đã xếp; kho khác: None."""
    if warehouse.parent_id is None or int(warehouse.level if warehouse.level is not None else -1) != int(WarehouseLevel.SUB):
        return None
    parent = db.query(Warehouse).filter(Warehouse.id == warehouse.parent_id).first()
    return parent if parent is not None and int(parent.level or 0) == int(WarehouseLevel.SITE) else None


@router.get("/{warehouse_id}/keepers")
def list_warehouse_keepers(warehouse_id: int, db: Session = Depends(get_db), user=Depends(require("role", "read"))):
    """Danh sách thủ kho được gán cho một kho.

    Quyền `role.read`. Mỗi dòng: tài khoản, tên, công ty (trống là mọi công ty), ghi chú. Kho không có: 404.
    """
    _warehouse(db, warehouse_id)
    return success(keeper_service.keeper_rows(db, [warehouse_id]))


@router.post("/{warehouse_id}/keepers")
def add_warehouse_keeper(warehouse_id: int, data: KeeperIn, db: Session = Depends(get_db),
                         user=Depends(require("role", "write"))):
    """Gán một tài khoản làm thủ kho của kho này (gán kho tổng là gồm mọi kho con).

    Quyền `role.write`. Tài khoản hoặc công ty không có, tài khoản ngưng hoạt động: 400. Kho con đã xếp vào kho vật lý: 400 (gán ở
    kho vật lý). Đã gán đúng tài khoản, kho, công ty đó: 409.
    """
    warehouse = _warehouse(db, warehouse_id)
    parent = _site_parent(db, warehouse)
    if parent is not None:
        raise HTTPException(400, f"Gán thủ kho ở kho vật lý {parent.name} ({parent.code}): thủ kho của kho vật lý thấy mọi kho con")
    keeper_service.add_keeper(db, warehouse, data.user_id, data.company_id, data.note, user.id)
    return success(keeper_service.keeper_rows(db, [warehouse_id]), "Đã gán thủ kho", 201)


@router.delete("/{warehouse_id}/keepers/{keeper_id}")
def remove_warehouse_keeper(warehouse_id: int, keeper_id: int, db: Session = Depends(get_db),
                            user=Depends(require("role", "write"))):
    """Gỡ một dòng gán thủ kho khỏi kho.

    Quyền `role.write`. Dòng gán không thuộc kho này: 404.
    """
    _warehouse(db, warehouse_id)
    keeper_service.remove_keeper(db, [warehouse_id], keeper_id, user.id)
    return success(keeper_service.keeper_rows(db, [warehouse_id]), "Đã gỡ thủ kho")
