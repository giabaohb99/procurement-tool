"""Bộ hao hụt đặt sẵn để chọn khi khai hao hụt của định mức (duoc-CR-924). Quyền theo khóa `bom`: xem `read`, sửa `write`."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope

from .formula_access import filter_visible_boms
from .model import Bom
from .schema_waste import BomWasteItemUpdate, WasteSetCreate, WasteSetItemSave, WasteSetUpdate
from .waste_set_service import (
    add_set_item, create_set, delete_set, delete_set_item, duplicate_set, get_set, list_sets, update_set, update_set_item,
)

router = APIRouter(prefix="/api/waste-sets", tags=["bom"])
can_read, can_write = require("bom", "read"), require("bom", "write")


@router.get("")
def get_waste_sets(db: Session = Depends(get_db), user=Depends(can_read)):
    """Mọi bộ hao hụt, bộ có sao lên đầu, kèm tên các khoản và số định mức đang dùng (`bom_count`). Quyền `bom.read`.

    `bom_count` đếm trong phạm vi định mức người gọi được xem, cùng con số với `GET /api/boms?waste_set_id=`.
    """
    visible = filter_visible_boms(db, user, apply_scope(db.query(Bom), Bom, "bom", user, get_perm_profile(db, user), "read"))
    return success(list_sets(db, visible))


@router.post("")
def create_waste_set(data: WasteSetCreate, db: Session = Depends(get_db), user=Depends(can_write)):
    """Lập một bộ hao hụt trống. Quyền `bom.write`. Trùng tên là 400."""
    return success(create_set(db, data, user.id), "Đã thêm bộ hao hụt")


@router.get("/{set_id}")
def get_waste_set(set_id: int, db: Session = Depends(get_db), user=Depends(can_read)):
    """Một bộ kèm các khoản: tên, số lượng, cách tính, vị trí. Quyền `bom.read`."""
    return success(get_set(db, set_id))


@router.put("/{set_id}")
def update_waste_set(set_id: int, data: WasteSetUpdate, db: Session = Depends(get_db), user=Depends(can_write)):
    """Đổi tên, loại, ghi chú, dấu sao của bộ (không gửi thì giữ như cũ); định mức đã có không đổi. Quyền `bom.write`."""
    return success(update_set(db, set_id, data, user.id), "Đã lưu bộ hao hụt")


@router.delete("/{set_id}")
def delete_waste_set(set_id: int, db: Session = Depends(get_db), user=Depends(can_write)):
    """Xóa bộ kèm các khoản trong bộ; định mức đã chép từ bộ giữ nguyên. Quyền `bom.write`."""
    delete_set(db, set_id, user.id)
    return success(None, "Đã xóa bộ hao hụt")


@router.post("/{set_id}/duplicate")
def duplicate_waste_set(set_id: int, db: Session = Depends(get_db), user=Depends(can_write)):
    """Nhân bản bộ kèm đủ các khoản, tên thêm đuôi *(bản sao)*. Quyền `bom.write`."""
    return success(duplicate_set(db, set_id, user.id), "Đã nhân bản bộ hao hụt")


@router.post("/{set_id}/items")
def create_waste_set_item(set_id: int, data: WasteSetItemSave, db: Session = Depends(get_db), user=Depends(can_write)):
    """Thêm một khoản vào bộ. Quyền `bom.write`. Trùng tên trong bộ hay quá 50 khoản là 400."""
    return success(add_set_item(db, set_id, data, user.id), "Đã thêm khoản hao hụt")


@router.put("/{set_id}/items/{item_id}")
def update_waste_set_item(set_id: int, item_id: int, data: BomWasteItemUpdate, db: Session = Depends(get_db), user=Depends(can_write)):
    """Sửa một khoản của bộ; không gửi thì giữ như cũ. Quyền `bom.write`."""
    return success(update_set_item(db, set_id, item_id, data, user.id), "Đã lưu khoản hao hụt")


@router.delete("/{set_id}/items/{item_id}")
def delete_waste_set_item(set_id: int, item_id: int, db: Session = Depends(get_db), user=Depends(can_write)):
    """Xóa một khoản khỏi bộ. Quyền `bom.write`."""
    delete_set_item(db, set_id, item_id, user.id)
    return success(None, "Đã xóa khoản hao hụt")
