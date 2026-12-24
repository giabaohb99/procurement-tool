"""Đường API nhóm hiển thị của thuộc tính (duoc-CR-895). Xem = `product.read`, sửa = `product.approve` như từ điển thuộc tính."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import require
from app.core.database import get_db
from app.core.response import success

from . import section_service
from .schema import AttributeSectionOrder, AttributeSectionSave

router = APIRouter(prefix="/api/attribute-sections", tags=["product-attribute"])


@router.get("")
def list_attribute_sections(db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Các nhóm hiển thị theo thứ tự.

    Quyền `product.read`. Thuộc tính nằm ở nhóm nào thì đọc khối `section` của `GET /api/attributes`.
    """
    return success(section_service.list_sections(db))


@router.post("")
def create_attribute_section(data: AttributeSectionSave, db: Session = Depends(get_db), user=Depends(require("product", "approve"))):
    """Tạo nhóm, đứng cuối danh sách. Thuộc tính được chọn đang ở nhóm khác thì chuyển sang nhóm này.

    Quyền `product.approve`. Tên trùng sau bỏ dấu, tên *Khác*, thuộc tính lạ là 400. Tối đa 50 nhóm.
    """
    return success({"id": section_service.save_section(db, data, user.id)}, "Đã thêm nhóm", 201)


@router.put("/order")
def reorder_attribute_sections(data: AttributeSectionOrder, db: Session = Depends(get_db),
                               user=Depends(require("product", "approve"))):
    """Sắp lại thứ tự nhóm. Phải gửi đủ mọi nhóm, thiếu hay thừa là 400.

    Quyền `product.approve`.
    """
    section_service.reorder_sections(db, data.section_ids, user.id)
    return success(section_service.list_sections(db), "Đã đổi thứ tự")


@router.put("/{section_id}")
def update_attribute_section(section_id: int, data: AttributeSectionSave, db: Session = Depends(get_db),
                             user=Depends(require("product", "approve"))):
    """Đổi tên nhóm và danh sách thuộc tính của nhóm; thuộc tính bị bỏ ra thì về *Khác*.

    Quyền `product.approve`. Không gửi `attribute_ids` thì giữ nguyên thuộc tính.
    """
    return success({"id": section_service.save_section(db, data, user.id, section_id)}, "Đã lưu nhóm")


@router.delete("/{section_id}")
def delete_attribute_section(section_id: int, db: Session = Depends(get_db), user=Depends(require("product", "approve"))):
    """Xóa nhóm. Thuộc tính bên trong về *Khác*, giá trị đã nhập ở các mã giữ nguyên.

    Quyền `product.approve`.
    """
    section_service.delete_section(db, section_id, user.id)
    return success(None, "Đã xóa nhóm")
