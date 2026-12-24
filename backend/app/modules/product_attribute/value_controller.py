"""Đường API giá trị thuộc tính của MỘT mã (duoc-CR-811): xem bộ ô kèm giá trị, lưu theo phần chênh.

Khác `controller.py` (từ điển dùng chung, không phạm vi): đây là dữ liệu của từng mã nên lấy mã qua `get_scoped` — gõ id mã ngoài
phạm vi vào URL là 404 như id không có. Gác `product.read` (xem), `product.write` (lưu).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped
from app.modules.product.model import Product

from . import batch_service, similar_service, value_read_service, value_service
from .schema import AttributeValuesPatch, ProductBatchCheck, ProductBatchCreate, SimilarProductsQuery

router = APIRouter(prefix="/api/products", tags=["product-attribute"])


def _scoped_product(db: Session, user, pid: int, action: str) -> Product:
    obj = get_scoped(db, Product, "product", pid, user, get_perm_profile(db, user), action)
    if obj is None:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    return obj


@router.post("/similar")
def find_similar_products(data: SimilarProductsQuery, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Tìm mã đã có trùng phân loại và mọi thuộc tính vừa nhập, để nhắc trước khi tạo mã mới.

    Quyền `product.read`, chỉ trả mã trong phạm vi của người gọi. Chỉ đọc, dùng POST vì thân có danh sách giá trị. Dưới 3 thuộc
    tính thì trả rỗng (quá ít để kết luận trùng). Trả tối đa 5 mã `{id, code, name}`.
    """
    base = apply_scope(db.query(Product), Product, "product", user, get_perm_profile(db, user))
    return success(similar_service.find_similar(db, base, data))


@router.post("/batch-check")
def check_product_batch(data: ProductBatchCheck, db: Session = Depends(get_db), user=Depends(require("product", "create"))):
    """Kiểm cả bảng mã sắp tạo: từng dòng trùng mã nào (`taken`) và trùng bộ thuộc tính với mã nào (`similar`).

    Quyền `product.create`. `taken` không lọc phạm vi vì mã là duy nhất cả bảng (như `code-check`); `similar` chỉ gồm mã trong
    phạm vi xem của người gọi. Chỉ đọc, không giữ chỗ. Tối đa 30 dòng.
    """
    base = apply_scope(db.query(Product), Product, "product", user, get_perm_profile(db, user))
    return success(batch_service.check_batch(db, base, data))


@router.post("/batch")
def create_product_batch(data: ProductBatchCreate, db: Session = Depends(get_db), user=Depends(require("product", "create"))):
    """Tạo nhiều mã một lượt: phần chung `base` cộng tối đa 30 dòng `{code, name, items}`.

    Quyền `product.create`; dòng có thuộc tính thì cần thêm `product.write` (403). Tạo hết hoặc không tạo mã nào: mã đã có, thuộc tính
    sai kiểu là 400; mã lặp trong lượt, thiếu loại mã là 422. Trả `[{id, code, name}]`.
    """
    if any(r.items for r in data.rows) and not user_has_permission(db, user, "product", "write"):
        raise HTTPException(403, "Không có quyền: write product")
    rows = batch_service.create_batch(db, data, user.id)
    return success(rows, f"Đã tạo {len(rows)} mã", 201)


@router.get("/{pid}/attributes")
def get_product_attributes(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Bộ ô thuộc tính của mã kèm giá trị đã nhập.

    Quyền `product.read`, mã phải nằm trong phạm vi. Gồm mọi thuộc tính của phân loại của mã và thuộc tính đã có giá trị (kể cả đã
    ngưng, kèm `is_active = false`). Số hiện lại ở đơn vị người đã nhập (`input_number`), số lưu ở đơn vị gốc (`number`).
    """
    return success(value_read_service.get_product_attributes(db, _scoped_product(db, user, pid, "read")))


@router.patch("/{pid}/attributes")
def patch_product_attributes(pid: int, data: AttributeValuesPatch, db: Session = Depends(get_db),
                             user=Depends(require("product", "write"))):
    """Lưu giá trị thuộc tính của mã theo phần chênh (tối đa 60 phần tử, một giao dịch).

    Quyền `product.write`, mã phải nằm trong phạm vi. Mỗi phần tử đặt giá trị (`value` / `option_id`) hoặc xóa (`clear`). Số đổi
    về đơn vị gốc, làm tròn 4 số lẻ nửa lên; sai kiểu, lựa chọn của thuộc tính khác hoặc đã ngưng, đơn vị khác nhóm, quá 60
    thuộc tính có giá trị là 400. Không đổi gì thì không ghi nhật ký.
    """
    product = _scoped_product(db, user, pid, "write")
    result = value_service.save_product_values(db, product, data.items, user.id)
    out = value_read_service.get_product_attributes(db, product)
    out["changes"] = result
    return success(out, "Đã lưu thuộc tính" if any(result.values()) else "Không có thay đổi")
