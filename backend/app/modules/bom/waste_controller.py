"""Hao hụt và phần *Tính vật tư* của một bản định mức (duoc-CR-920, 924). Quyền theo khóa `bom`: xem `read`, sửa khoản `write`."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import get_scoped

from .common import NOT_FOUND
from .formula_access import can_read_formula, ensure_bom_visible
from .formula_view_log import log_lines_views
from .material_need_service import calculate_materials
from .model import Bom
from .quantity_math import BomExplodeError
from .schema_waste import BomMaterialRequest, BomWasteCopyRequest, BomWasteItemAdd, BomWasteItemUpdate, BomWasteRemoveRequest, BomWasteSetRequest
from .waste_item_service import add_item, copy_items_from_bom, copy_items_from_set, delete_item, delete_items, list_items, update_item

router = APIRouter(prefix="/api/boms", tags=["bom"])


def _ensure_visible(db: Session, bom_id: int, user) -> Bom:
    bom = get_scoped(db, Bom, "bom", bom_id, user, get_perm_profile(db, user), "read")
    if bom is None:
        raise HTTPException(404, NOT_FOUND)
    return ensure_bom_visible(db, user, bom)


@router.post("/{bom_id}/materials")
def calculate_bom_materials(bom_id: int, data: BomMaterialRequest, db: Session = Depends(get_db), user=Depends(require("bom", "read"))):
    """Vật tư phải cấp cho `qty` đơn vị cộng số làm bù từ các khoản hao hụt (`extra_qty`); mỗi dòng đã gồm *Hao hụt %*.

    `extras` là khoản cộng thêm của riêng lần tính (khuyến mãi, hao hụt, mẫu), không lưu; trả lại từng khoản thành bao nhiêu ở `extras`.


    Quyền `bom.read`. Chỉ để xem, không đổi lượng của yêu cầu, đơn hàng sản xuất hay kho. Lượng tràn, định mức quá lớn hay quá 10
    tầng là 400.
    """
    _ensure_visible(db, bom_id, user)
    try:
        result = calculate_materials(db, bom_id, data.qty, with_formula=can_read_formula(db, user), extras=data.extras)
    except BomExplodeError as exc:
        raise HTTPException(400, str(exc)) from None
    log_lines_views(db, user.id, [(ln["parent_bom_id"], role) for ln in result["lines"] for role in ln["line_roles"]], "tính vật tư")
    return success(result)


@router.get("/{bom_id}/waste-items")
def get_waste_items(bom_id: int, db: Session = Depends(get_db), user=Depends(require("bom", "read"))):
    """Các khoản hao hụt của một bản, mỗi khoản tự mang loại, tên, số lượng, cách tính, đơn vị. Quyền `bom.read`."""
    _ensure_visible(db, bom_id, user)
    return success(list_items(db, bom_id))


@router.post("/{bom_id}/waste-items")
def create_waste_item(bom_id: int, data: BomWasteItemAdd, db: Session = Depends(get_db), user=Depends(require("bom", "write"))):
    """Thêm một khoản vào riêng bản này, không lưu vào bộ hao hụt nào.

    Quyền `bom.write`. Bản không còn là nháp hay trùng tên trong cùng bản là 400.
    """
    _ensure_visible(db, bom_id, user)
    return success(add_item(db, bom_id, data, user.id), "Đã thêm khoản hao hụt")


@router.post("/{bom_id}/waste-items/copy")
def copy_waste_items_from(bom_id: int, data: BomWasteCopyRequest, db: Session = Depends(get_db), user=Depends(require("bom", "write"))):
    """Chép từ bản khác những khoản bản này chưa có, trả `{added, skipped}`. Quyền `bom.write`."""
    _ensure_visible(db, bom_id, user)
    source = _ensure_visible(db, data.source_bom_id, user)
    return success(copy_items_from_bom(db, source, bom_id, user.id), "Đã chép khoản hao hụt")


@router.post("/{bom_id}/waste-items/from-set")
def add_waste_items_from_set(bom_id: int, data: BomWasteSetRequest, db: Session = Depends(get_db), user=Depends(require("bom", "write"))):
    """Chép các khoản của một bộ hao hụt vào bản, trả `{added, skipped}`: khoản trùng tên thì bỏ qua.

    Quyền `bom.write`. Sau khi chép, sửa hay xóa bộ không đổi bản này.
    """
    _ensure_visible(db, bom_id, user)
    return success(copy_items_from_set(db, data.set_id, bom_id, user.id), "Đã thêm các khoản của bộ")


@router.post("/{bom_id}/waste-items/remove")
def remove_waste_items(bom_id: int, data: BomWasteRemoveRequest, db: Session = Depends(get_db), user=Depends(require("bom", "write"))):
    """Gỡ nhiều khoản một lúc, dùng khi hoàn tác lần chép. Quyền `bom.write`."""
    _ensure_visible(db, bom_id, user)
    delete_items(db, bom_id, data.item_ids, user.id)
    return success(None, "Đã gỡ các khoản vừa thêm")


@router.put("/{bom_id}/waste-items/{item_id}")
def update_waste_item(bom_id: int, item_id: int, data: BomWasteItemUpdate, db: Session = Depends(get_db), user=Depends(require("bom", "write"))):
    """Sửa một khoản của bản; không gửi thì giữ như cũ. Quyền `bom.write`."""
    _ensure_visible(db, bom_id, user)
    return success(update_item(db, bom_id, item_id, data, user.id), "Đã lưu khoản hao hụt")


@router.delete("/{bom_id}/waste-items/{item_id}")
def remove_waste_item(bom_id: int, item_id: int, db: Session = Depends(get_db), user=Depends(require("bom", "write"))):
    """Xóa một khoản khỏi bản, không đụng bộ hao hụt hay bản khác. Quyền `bom.write`."""
    _ensure_visible(db, bom_id, user)
    delete_item(db, bom_id, item_id, user.id)
    return success(None, "Đã xóa khoản hao hụt")
