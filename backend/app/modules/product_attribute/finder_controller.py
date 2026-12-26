"""Đường API tra mã theo thuộc tính (duoc-CR-915, B02). Màn *Tra theo thuộc tính* ở `/production/product-finder`."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope
from app.modules.product.model import Product

from . import finder_group_service, finder_service
from .finder_query import CONDITIONS_MAX_LENGTH, parse_conditions, parse_sort_attribute

MAX_ID = 2 ** 63 - 1

router = APIRouter(prefix="/api/product-attributes", tags=["product-attribute"])


@router.get("/search-groups")
def list_searchable_groups(db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Các phân loại hàng để bắt đầu tra: số mã, số mã đã khai thuộc tính, tên các thuộc tính lọc được.

    Quyền `product.read`, số mã đếm trong phạm vi người xem. Phân loại chưa có mã vẫn trả về với số 0. Số truy vấn cố định.
    """
    scoped = apply_scope(db.query(Product), Product, "product", user, get_perm_profile(db, user))
    return success({"items": finder_group_service.list_groups(db, scoped)})


@router.get("/search")
def search_products_by_attributes(
    item_group_id: int | None = Query(None, ge=1, le=MAX_ID, description="Phân loại hàng; bỏ trống thì phải có `q`"),
    conditions: str = Query("", max_length=CONDITIONS_MAX_LENGTH, description=(
        'JSON: `[{"attribute_id":1,"kind":"option_in","option_ids":[2,3]}, {"attribute_id":4,"kind":"num_between","min":0.5,"max":1,'
        '"unit_id":7}, {"attribute_id":5,"kind":"bool","state":"yes|no|unset"}]`, tối đa 15 điều kiện, cùng đúng')),
    brand_id: int | None = Query(None, ge=-1, le=MAX_ID, description="Thương hiệu; -1 là mã dùng chung (không gắn thương hiệu)"),
    biz_status: int | None = Query(None, ge=1, le=3, description="Trạng thái sử dụng: 1 Đang dùng, 2 Tạm ngưng, 3 Ngưng"),
    q: str = Query("", max_length=100, description="Gõ tự do: mã, tên, phân loại, giá trị thuộc tính. Ví dụ `nắp cổ 28 đỏ`, `0,5 lít`, `480x400`"),
    sort_by: str = Query("", max_length=40, description="Bỏ trống: có `q` thì mã khớp thuộc tính đứng trước, không thì theo mã. `code`, hoặc `attr_<id>` của thuộc tính số đang có điều kiện"),
    sort_dir: Literal["asc", "desc"] = Query("asc"),
    page: int = Query(1, ge=1, le=1_000_000), page_size: int = Query(20, ge=1, le=200),
    db: Session = Depends(get_db), user=Depends(require("product", "read")),
):
    """Tra mã theo câu gõ tự do hoặc theo thuộc tính trong một phân loại, kèm giá trị thuộc tính của từng mã trong trang.

    Quyền `product.read`, chỉ trả mã trong phạm vi của người xem. Có mọi loại mã của phân loại (người gọi đã tự chọn phân loại).
    Khoảng số tính theo `unit_id` người gõ rồi đổi về đơn vị gốc: 0,5 Lít là 500 ML. Mã chưa ghi thuộc tính thì không có khóa đó
    trong `values`. Chuỗi điều kiện hỏng, quá nhiều, hoặc khóa xếp lạ: 422. Phân loại không có, thuộc tính ngoài bộ của phân loại,
    sai kiểu hay sai đơn vị: 400.
    """
    if item_group_id is None and not q.strip():
        raise HTTPException(422, "Gõ đặc điểm cần tìm hoặc chọn phân loại hàng")
    parsed = parse_conditions(conditions)
    sort_attribute_id = parse_sort_attribute(sort_by, parsed)
    scoped = apply_scope(db.query(Product), Product, "product", user, get_perm_profile(db, user))
    return success(finder_service.find_products(
        db, scoped, item_group_id=item_group_id, conditions=parsed, brand_id=brand_id, biz_status=biz_status, keyword=q,
        sort_attribute_id=sort_attribute_id, sort_dir=sort_dir, by_match=not sort_by, offset=(page - 1) * page_size, limit=page_size))
