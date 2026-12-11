"""Đường API giá trị tính chất của MỘT mã (duoc-CR-811): xem bộ ô kèm giá trị, lưu theo phần chênh.

Khác `controller.py` (từ điển dùng chung, không phạm vi): đây là dữ liệu của từng mã nên lấy mã qua `get_scoped` — gõ id mã ngoài
phạm vi vào URL là 404 như id không có. Gác `product.read` (xem), `product.write` (lưu).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import get_scoped
from app.modules.product.model import Product

from . import value_read_service, value_service
from .schema import AttributeValuesPatch

router = APIRouter(prefix="/api/products", tags=["product-attribute"])


def _scoped_product(db: Session, user, pid: int, action: str) -> Product:
    obj = get_scoped(db, Product, "product", pid, user, get_perm_profile(db, user), action)
    if obj is None:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    return obj


@router.get("/{pid}/attributes")
def get_product_attributes(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Bộ ô tính chất của mã kèm giá trị đã nhập.

    Quyền `product.read`, mã phải nằm trong phạm vi. Gồm mọi tính chất của phân loại của mã và tính chất đã có giá trị (kể cả đã
    ngưng, kèm `is_active = false`). Số hiện lại ở đơn vị người đã nhập (`input_number`), số lưu ở đơn vị gốc (`number`).
    """
    return success(value_read_service.get_product_attributes(db, _scoped_product(db, user, pid, "read")))


@router.patch("/{pid}/attributes")
def patch_product_attributes(pid: int, data: AttributeValuesPatch, db: Session = Depends(get_db),
                             user=Depends(require("product", "write"))):
    """Lưu giá trị tính chất của mã theo phần chênh (tối đa 60 phần tử, một giao dịch).

    Quyền `product.write`, mã phải nằm trong phạm vi. Mỗi phần tử đặt giá trị (`value` / `option_id`) hoặc xóa (`clear`). Số đổi
    về đơn vị gốc, làm tròn 4 số lẻ nửa lên; sai kiểu, lựa chọn của tính chất khác hoặc đã ngưng, đơn vị khác nhóm, quá 60
    tính chất có giá trị là 400. Không đổi gì thì không ghi nhật ký.
    """
    product = _scoped_product(db, user, pid, "write")
    result = value_service.save_product_values(db, product, data.items, user.id)
    out = value_read_service.get_product_attributes(db, product)
    out["changes"] = result
    return success(out, "Đã lưu tính chất" if any(result.values()) else "Không có thay đổi")
