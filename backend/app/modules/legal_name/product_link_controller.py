"""Đường pháp lý của mã (duoc-CR-812, duoc-CR-919): xem các pháp lý của một mã, gắn thêm / bỏ pháp lý cho một hay nhiều mã."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped
from app.modules.product.model import Product

from . import product_link_service
from .schema import ProductLegalNameLink
from .processor_visibility import hide_processors_for
from .serializer import serialize_name_details

router = APIRouter(prefix="/api/products", tags=["legal-name"])


@router.get("/{pid}/legal-names")
def list_legal_names_of_product(pid: int, db: Session = Depends(get_db), user=Depends(require("legal_name", "read"))):
    """Mọi pháp lý đang gắn cho một mã, mỗi pháp lý kèm hồ sơ, bên, giấy tờ, phạm vi; pháp lý chính đứng đầu.

    Quyền `legal_name.read`; mã phải nằm trong phạm vi sản phẩm được xem, không thì 404.
    """
    if get_scoped(db, Product, "product", pid, user, get_perm_profile(db, user), "read") is None:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    out = serialize_name_details(db, product_link_service.list_product_names(db, pid))
    hide_processors_for(db, user, [record for name in out for record in name["records"]])
    return success(out)


@router.put("/legal-name")
def link_products_to_legal_name(data: ProductLegalNameLink, db: Session = Depends(get_db),
                                user=Depends(require("legal_name", "write"))):
    """Gắn THÊM một pháp lý cho một hay nhiều mã (tối đa 500); `remove` là bỏ pháp lý đó; `legal_name_id` null là bỏ mọi pháp lý.

    Quyền `legal_name.write` (không cần `product.write`). Chữ tên pháp lý của mã chép theo pháp lý gắn trước nhất; bỏ hết thì giữ chữ cũ.
    Mã không có hoặc ngoài phạm vi là 400 kèm số mã; mã đã đúng thì không ghi, không nhật ký.
    """
    ids = sorted(set(data.product_ids))
    products = apply_scope(db.query(Product).filter(Product.id.in_(ids)), Product, "product", user,
                           get_perm_profile(db, user), "read").all()
    result = product_link_service.link_products(db, products, len(ids), data.legal_name_id, user.id, remove=data.remove)
    return success(result, "Đã cập nhật tên pháp lý cho mã")
