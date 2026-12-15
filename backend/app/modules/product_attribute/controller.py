"""Đường API tính chất của mã (duoc-CR-811): từ điển, lựa chọn, bộ ô theo phân loại. Gác bằng khóa quyền `product`.

Quyền: xem = `product.read`; thêm lựa chọn = `product.write`; tạo / đổi tên / ngưng / xóa tính chất, đổi nhãn / ngưng lựa chọn,
gán bộ ô = `product.approve` (người quản lý từ điển). Người dùng thấy đây là các ô của mã; chữ thuộc tính không hiện trên màn.
Giá trị của từng mã nằm ở `value_controller.py` (đợt sau).
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.auth import require
from app.core.database import get_db
from app.core.response import success

from . import group_set_service, option_service, service
from .schema import (AttributeCreate, AttributeOptionCreate, AttributeOptionUpdate, AttributeUpdate, GroupAttributeSet)

router = APIRouter(prefix="/api", tags=["product-attribute"])


def _one(db: Session, attribute_id: int) -> dict:
    return service.serialize_attributes(db, [service.get_attribute(db, attribute_id)])[0]


@router.get("/attributes")
def list_attributes(
    is_active: bool | None = Query(None, description="Lọc theo đang dùng / ngưng"),
    item_group_id: int | None = Query(None, description="Chỉ tính chất thuộc bộ ô của phân loại này"),
    db: Session = Depends(get_db), user=Depends(require("product", "read")),
):
    """Danh sách tính chất kèm lựa chọn.

    Quyền `product.read`. Số truy vấn cố định (không tăng theo số tính chất).
    """
    from app.core.catalog_read_cache import cached  # duoc-CR-823: đệm đọc có phiên bản, tăng khi ghi tính chất / lựa chọn / bộ ô

    def compute():
        items = service.list_attributes(db, is_active, item_group_id)
        return {"total": len(items), "items": items}

    return success(cached(db, "attribute", {"path": "/api/attributes", "is_active": is_active,
                                           "item_group_id": item_group_id}, compute))


@router.post("/attributes")
def create_attribute(data: AttributeCreate, db: Session = Depends(get_db), user=Depends(require("product", "approve"))):
    """Tạo tính chất mới trong từ điển.

    Quyền `product.approve`. Mã tự sinh từ tên; tên trùng sau bỏ dấu là 400; chỉ nhận kiểu chữ, số, chọn một, có / không.
    """
    obj = service.create_attribute(db, data, user.id)
    return success(_one(db, obj.id), "Đã tạo tính chất", 201)


@router.patch("/attributes/{attribute_id}")
def update_attribute(attribute_id: int, data: AttributeUpdate, db: Session = Depends(get_db),
                     user=Depends(require("product", "approve"))):
    """Đổi tên, ngưng / bật, đổi thứ tự một tính chất.

    Quyền `product.approve`. Kiểu dữ liệu và đơn vị bị khóa khi tính chất đã có giá trị hoặc là tính chất của hệ thống.
    """
    service.update_attribute(db, attribute_id, data, user.id)
    return success(_one(db, attribute_id), "Đã cập nhật")


@router.delete("/attributes/{attribute_id}")
def delete_attribute(attribute_id: int, db: Session = Depends(get_db), user=Depends(require("product", "approve"))):
    """Xóa tính chất chưa ai dùng (xóa kèm lựa chọn và dòng gán bộ ô).

    Quyền `product.approve`. Tính chất của hệ thống hoặc đã có giá trị thì 400, chỉ ngưng dùng được.
    """
    service.delete_attribute(db, attribute_id, user.id)
    return success(None, "Đã xóa")


@router.post("/attributes/{attribute_id}/options")
def add_option(attribute_id: int, data: AttributeOptionCreate, db: Session = Depends(get_db),
               user=Depends(require("product", "write"))):
    """Thêm một lựa chọn cho tính chất kiểu chọn.

    Quyền `product.write` (người nhập mã được thêm lựa chọn khi đang nhập). Tối đa 300 lựa chọn; nhãn trùng sau bỏ dấu là 400.
    """
    obj = option_service.add_option(db, attribute_id, data, user.id)
    return success({"id": obj.id, "attribute_id": obj.attribute_id, "code": obj.code, "label": obj.label,
                    "sort_order": obj.sort_order, "is_active": obj.is_active}, "Đã thêm lựa chọn", 201)


@router.patch("/attributes/{attribute_id}/options/{option_id}")
def update_option(attribute_id: int, option_id: int, data: AttributeOptionUpdate, db: Session = Depends(get_db),
                  user=Depends(require("product", "approve"))):
    """Đổi nhãn, ngưng / bật, đổi thứ tự một lựa chọn.

    Quyền `product.approve`.
    """
    obj = option_service.update_option(db, attribute_id, option_id, data, user.id)
    return success({"id": obj.id, "attribute_id": obj.attribute_id, "code": obj.code, "label": obj.label,
                    "sort_order": obj.sort_order, "is_active": obj.is_active}, "Đã cập nhật")


@router.delete("/attributes/{attribute_id}/options/{option_id}")
def delete_option(attribute_id: int, option_id: int, db: Session = Depends(get_db),
                  user=Depends(require("product", "approve"))):
    """Xóa lựa chọn chưa mã nào dùng.

    Quyền `product.approve`. Lựa chọn đang được dùng thì 400, chỉ ngưng dùng được.
    """
    option_service.delete_option(db, attribute_id, option_id, user.id)
    return success(None, "Đã xóa")


@router.get("/item-groups/{group_id}/attributes")
def get_group_attributes(group_id: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Bộ ô của một phân loại, theo thứ tự hiện.

    Quyền `product.read`.
    """
    return success(group_set_service.list_group_attributes(db, group_id))


@router.put("/item-groups/{group_id}/attributes")
def replace_group_attributes(group_id: int, data: GroupAttributeSet, db: Session = Depends(get_db),
                             user=Depends(require("product", "approve"))):
    """Thay cả bộ ô của phân loại bằng danh sách id tính chất theo thứ tự.

    Quyền `product.approve`. Tối đa 100 tính chất; không gán tính chất đã ngưng (dòng đã gán từ trước vẫn giữ được).
    """
    return success(group_set_service.replace_group_attributes(db, group_id, data.attribute_ids, user.id), "Đã lưu bộ ô")


@router.post("/item-groups/{group_id}/attributes/copy-from/{other_id}")
def copy_group_attributes(group_id: int, other_id: int, db: Session = Depends(get_db),
                          user=Depends(require("product", "approve"))):
    """Chép bộ ô từ phân loại khác sang phân loại này (thay hoàn toàn).

    Quyền `product.approve`. Tính chất đã ngưng bên nguồn bị bỏ qua.
    """
    return success(group_set_service.copy_group_attributes(db, group_id, other_id, user.id), "Đã chép bộ ô")
