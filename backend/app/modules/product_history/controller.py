"""Đường lịch sử theo bản ghi (duoc-CR-816, quyết 5): `GET /api/product-history`. Lõi báo cáo B15 của phần Sản phẩm."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require_any, user_has_permission
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import get_scoped

from app.modules.bom.content_access import ensure_bom_visible
from app.modules.bom.model import Bom

from .parent_resolver import SPECS
from .service import build_history

router = APIRouter(prefix="/api/product-history", tags=["product-history"])

_LABEL = {"product": "mã sản phẩm", "bom": "định mức", "legal_name": "tên pháp lý"}


@router.get("")
def get_product_history(
    obj: Literal["product", "bom", "legal_name"] = Query(..., alias="object", description="Loại đối tượng: product (mã), bom (bản định mức), legal_name (tên pháp lý)"),
    object_id: int = Query(..., alias="id", ge=1, description="Id của đối tượng"),
    before_id: int | None = Query(None, ge=1, description="Con trỏ phân trang: chỉ lấy dòng hành động có id nhỏ hơn"),
    limit: int = Query(50, ge=1, le=200, description="Số dòng hành động mỗi trang"),
    views: Literal["all", "none", "only"] = Query("all", description="Dòng Xem công thức: all (cả hai), none (bỏ), only (chỉ nó)"),
    db: Session = Depends(get_db),
    user=Depends(require_any(("product_history", "read"), ("bom", "read"), ("legal_name", "read"))),
):
    """Lịch sử một mã, một bản định mức hoặc một tên pháp lý: dòng hành động kèm dòng thay đổi của chính bản ghi đó và các dòng con.

    Quyền: `product_history.read` (mã), `bom.read` (bản định mức), `legal_name.read` (tên pháp lý), theo loại đối tượng. Giá trị dòng định mức chỉ
    hiện khi người xem được đủ các loại nội dung của bản đó; câu cặp mã nhà cung cấp cần `product_supplier_code.read`; câu pháp lý cần `legal_name.read`.
    Mới nhất trước, phân trang theo `before_id`. Chạm trần 2.000 dòng thay đổi mỗi trang thì `truncated = true`. Bản ghi không có (kể cả đã
    xóa hẳn) là 404.
    """
    spec = SPECS[obj]
    if not user_has_permission(db, user, spec.perm_entity, "read"):
        raise HTTPException(403, f"Không có quyền xem lịch sử của {_LABEL[obj]}")
    row = get_scoped(db, spec.model, spec.perm_entity, object_id, user, get_perm_profile(db, user), "read")
    if row is None:
        raise HTTPException(404, "Không tìm thấy bản ghi")
    if isinstance(row, Bom):
        ensure_bom_visible(db, user, row)
    return success(build_history(db, user, spec, object_id, before_id=before_id, limit=limit, views=views))
