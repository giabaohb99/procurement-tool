"""Đường API thuộc tính của mã (duoc-CR-811): từ điển, lựa chọn, bộ ô theo phân loại. Gác bằng khóa quyền `product`.

Quyền: xem = `product.read`; thêm lựa chọn = `product.write`; tạo / đổi tên / ngưng / xóa thuộc tính, đổi nhãn / ngưng lựa chọn,
gán bộ ô, gộp lựa chọn = `product.approve` (người quản lý từ điển). Màn quản lý ở `/production/attributes` (duoc-CR-886).
Giá trị của từng mã nằm ở `value_controller.py` (đợt sau).
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope
from app.modules.product.model import Product

from . import attribute_read_service, group_set_service, option_merge_service, option_service, service, template_service, usage_service
from .schema import (AttributeCreate, AttributeOptionCreate, AttributeOptionMerge, AttributeOptionUpdate, AttributeTemplateSave,
                     AttributeUpdate, GroupAttributeSet)

router = APIRouter(prefix="/api", tags=["product-attribute"])


def _one(db: Session, attribute_id: int) -> dict:
    return attribute_read_service.serialize_attributes(db, [service.get_attribute(db, attribute_id)])[0]


@router.get("/attributes")
def list_attributes(
    is_active: bool | None = Query(None, description="Lọc theo đang dùng / ngưng"),
    item_group_id: int | None = Query(None, description="Chỉ thuộc tính thuộc bộ ô của phân loại này"),
    db: Session = Depends(get_db), user=Depends(require("product", "read")),
):
    """Danh sách thuộc tính kèm lựa chọn.

    Quyền `product.read`. Số truy vấn cố định (không tăng theo số thuộc tính).
    """
    from app.core.catalog_read_cache import cached  # duoc-CR-823: đệm đọc có phiên bản, tăng khi ghi thuộc tính / lựa chọn / bộ ô

    def compute():
        items = attribute_read_service.list_attributes(db, is_active, item_group_id)
        return {"total": len(items), "items": items}

    return success(cached(db, "attribute", {"path": "/api/attributes", "is_active": is_active,
                                           "item_group_id": item_group_id}, compute))


@router.get("/attributes/usage")
def list_attribute_usage(db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Mỗi thuộc tính đang dùng ở bao nhiêu mã và nằm trong bộ ô của phân loại nào.

    Quyền `product.read`. Hai câu truy vấn gom nhóm, không tăng theo số thuộc tính.
    """
    return success(usage_service.list_usage(db))


@router.get("/attributes/{attribute_id}")
def get_attribute_detail(attribute_id: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Một thuộc tính kèm số mã đang dùng, phân loại đang gán và số mã của từng lựa chọn.

    Quyền `product.read`. Không có thuộc tính thì 404.
    """
    return success(usage_service.get_detail(db, attribute_id))


@router.get("/attributes/{attribute_id}/products")
def list_attribute_products(
    attribute_id: int, option_id: int | None = Query(None, description="Chỉ mã đang dùng lựa chọn này"),
    q: str = Query("", max_length=100, description="Tìm theo mã hoặc tên hàng"), page: dict = Depends(pagination),
    db: Session = Depends(get_db), user=Depends(require("product", "read")),
):
    """Các mã đang có giá trị của thuộc tính, kèm giá trị từng mã, phân trang.

    Quyền `product.read`, chỉ trả mã trong phạm vi của người xem. Không có thuộc tính thì 404.
    """
    scoped = apply_scope(db.query(Product), Product, "product", user, get_perm_profile(db, user))
    return success(usage_service.list_products(db, scoped, attribute_id, option_id, q, page["offset"], page["limit"]))


@router.post("/attributes")
def create_attribute(data: AttributeCreate, db: Session = Depends(get_db), user=Depends(require("product", "approve"))):
    """Tạo thuộc tính mới trong từ điển.

    Quyền `product.approve`. Mã tự sinh từ tên; tên trùng sau bỏ dấu là 400; chỉ nhận kiểu chữ, số, chọn một, có / không.
    """
    obj = service.create_attribute(db, data, user.id)
    return success(_one(db, obj.id), "Đã tạo thuộc tính", 201)


@router.patch("/attributes/{attribute_id}")
def update_attribute(attribute_id: int, data: AttributeUpdate, db: Session = Depends(get_db),
                     user=Depends(require("product", "approve"))):
    """Đổi tên, ngưng / bật, đổi thứ tự một thuộc tính.

    Quyền `product.approve`. Kiểu dữ liệu và đơn vị bị khóa khi thuộc tính đã có giá trị hoặc là thuộc tính của hệ thống.
    """
    service.update_attribute(db, attribute_id, data, user.id)
    return success(_one(db, attribute_id), "Đã cập nhật")


@router.delete("/attributes/{attribute_id}")
def delete_attribute(attribute_id: int, db: Session = Depends(get_db), user=Depends(require("product", "approve"))):
    """Xóa thuộc tính chưa ai dùng (xóa kèm lựa chọn và dòng gán bộ ô).

    Quyền `product.approve`. Thuộc tính của hệ thống hoặc đã có giá trị thì 400, chỉ ngưng dùng được.
    """
    service.delete_attribute(db, attribute_id, user.id)
    return success(None, "Đã xóa")


@router.post("/attributes/{attribute_id}/options")
def add_option(attribute_id: int, data: AttributeOptionCreate, db: Session = Depends(get_db),
               user=Depends(require("product", "write"))):
    """Thêm một lựa chọn cho thuộc tính kiểu chọn.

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


@router.post("/attributes/{attribute_id}/options/{option_id}/merge")
def merge_option(attribute_id: int, option_id: int, data: AttributeOptionMerge, db: Session = Depends(get_db),
                 user=Depends(require("product", "approve"))):
    """Gộp một lựa chọn vào lựa chọn khác của cùng thuộc tính: mọi mã đang dùng chuyển sang lựa chọn đích, lựa chọn nguồn bị xóa.

    Quyền `product.approve`. Gộp vào chính nó hoặc vào lựa chọn đã ngưng là 400; lựa chọn của thuộc tính khác là 404.
    """
    moved = option_merge_service.merge_option(db, attribute_id, option_id, data.target_option_id, user.id)
    return success({"moved": moved}, f"Đã gộp, {moved} mã được chuyển")


@router.get("/item-groups/{group_id}/attributes")
def get_group_attributes(group_id: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Bộ ô của một phân loại, theo thứ tự hiện.

    Quyền `product.read`.
    """
    return success(group_set_service.list_group_attributes(db, group_id))


@router.put("/item-groups/{group_id}/attributes")
def replace_group_attributes(group_id: int, data: GroupAttributeSet, db: Session = Depends(get_db),
                             user=Depends(require("product", "approve"))):
    """Thay cả bộ ô của phân loại bằng danh sách id thuộc tính theo thứ tự.

    Quyền `product.approve`. `required_ids` là các ô phải nhập khi tạo mã; không gửi thì giữ nguyên. Tối đa 100 thuộc tính; không gán thuộc tính đã ngưng (dòng đã gán từ trước vẫn giữ được).
    """
    return success(group_set_service.replace_group_attributes(db, group_id, data.attribute_ids, user.id, data.required_ids),
                   "Đã lưu bộ ô")


@router.post("/item-groups/{group_id}/attributes/copy-from/{other_id}")
def copy_group_attributes(group_id: int, other_id: int, db: Session = Depends(get_db),
                          user=Depends(require("product", "approve"))):
    """Chép bộ ô từ phân loại khác sang phân loại này (thay hoàn toàn).

    Quyền `product.approve`. Thuộc tính đã ngưng bên nguồn bị bỏ qua.
    """
    return success(group_set_service.copy_group_attributes(db, group_id, other_id, user.id), "Đã chép bộ ô")


@router.get("/attribute-templates")
def list_attribute_templates(db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Các mẫu thuộc tính để điền sẵn khi thêm sản phẩm, xếp theo tên.

    Quyền `product.read`. `can_manage` cho biết người gọi có được thay, xóa mẫu đó không.
    """
    return success(template_service.list_templates(db, user))


@router.post("/attribute-templates")
def create_attribute_template(data: AttributeTemplateSave, db: Session = Depends(get_db), user=Depends(require("product", "write"))):
    """Lưu một mẫu thuộc tính mới, dùng chung cho mọi người.

    Quyền `product.write`. Tên trùng sau bỏ dấu, giá trị sai kiểu, thuộc tính hoặc lựa chọn đã ngưng là 400.
    """
    return success({"id": template_service.save_template(db, data, user)}, "Đã lưu mẫu", 201)


@router.put("/attribute-templates/{template_id}")
def replace_attribute_template(template_id: int, data: AttributeTemplateSave, db: Session = Depends(get_db),
                               user=Depends(require("product", "write"))):
    """Thay toàn bộ nội dung một mẫu. Mã đã tạo từ mẫu không đổi.

    Quyền `product.write`, và phải là người tạo mẫu hoặc có `product.approve` (không thì 403).
    """
    return success({"id": template_service.save_template(db, data, user, template_id)}, "Đã thay mẫu")


@router.delete("/attribute-templates/{template_id}")
def delete_attribute_template(template_id: int, db: Session = Depends(get_db), user=Depends(require("product", "write"))):
    """Xóa một mẫu. Mã đã tạo từ mẫu không đổi.

    Quyền `product.write`, và phải là người tạo mẫu hoặc có `product.approve` (không thì 403).
    """
    template_service.delete_template(db, template_id, user)
    return success(None, "Đã xóa mẫu")
