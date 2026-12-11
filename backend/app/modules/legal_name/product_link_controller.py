"""Đường gắn / bỏ tên pháp lý cho mã (duoc-CR-812, quyết 3): `PUT /api/products/legal-name`, gác `legal_name.write`."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope
from app.modules.product.model import Product

from . import product_link_service
from .schema import ProductLegalNameLink

router = APIRouter(prefix="/api/products", tags=["legal-name"])


@router.put("/legal-name")
def link_products_to_legal_name(data: ProductLegalNameLink, db: Session = Depends(get_db),
                                user=Depends(require("legal_name", "write"))):
    """Gắn một tên pháp lý cho một hay nhiều mã (tối đa 500), hoặc bỏ tên khi `legal_name_id` là null.

    Quyền `legal_name.write` (không cần `product.write`). Chữ tên pháp lý của mã tự chép theo danh mục; bỏ tên thì giữ chữ cũ.
    Mã không có hoặc ngoài phạm vi là 400 kèm số mã; mã đã đúng tên thì không ghi, không nhật ký.
    """
    ids = sorted(set(data.product_ids))
    products = apply_scope(db.query(Product).filter(Product.id.in_(ids)), Product, "product", user,
                           get_perm_profile(db, user), "read").all()
    result = product_link_service.link_products(db, products, len(ids), data.legal_name_id, user.id)
    return success(result, "Đã cập nhật tên pháp lý cho mã")
