"""CRUD Thương hiệu hàng hóa `/api/product-brands` (duoc-CR-809, tệp 01 mục 4.3).

KHÁC `/api/brands` (bộ phận đặt hàng của Thu mua). Gác bằng khóa quyền `product` (không thêm entity mới), nhật ký ghi dưới
tên `product_brand`. Không mở CSV. Sổ chặn xóa `product_brand` khai ở đây; phần Kho khai nối thêm chỗ dùng của mình bằng
`reference_guard.register("product_brand", ...)`.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.crud import make_crud_router
from app.core.reference_guard import Reference, register
from app.modules.company.model import Company

from .model import Product, ProductBrand
from .schema import ProductBrandCreate, ProductBrandOut, ProductBrandUpdate

register("product_brand", "Thương hiệu hàng hóa", [
    Reference(Product, "brand_id", "mã sản phẩm"),
])


def _ensure_company_exists(db: Session, company_id: int | None) -> None:
    """Công ty mặc định phải có thật; NULL là chưa khai (duoc-CR-915). Kiểm trước để báo đúng ô, không đợi khóa ngoài."""
    if company_id is not None and not db.query(Company.id).filter(Company.id == company_id).first():
        raise HTTPException(400, "Công ty mặc định không tồn tại")


def _check_create(db: Session, data: ProductBrandCreate) -> None:
    _ensure_company_exists(db, data.default_company_id)


def _check_update(db: Session, brand: ProductBrand, values: dict) -> None:
    _ensure_company_exists(db, values.get("default_company_id"))


def _attach_company_names(db: Session, rows: list[dict]) -> None:
    """Gắn tên công ty mặc định cho cả trang bằng một truy vấn, để người thiếu quyền xem danh mục công ty vẫn đọc được tên."""
    ids = {r["default_company_id"] for r in rows if r["default_company_id"]}
    names = dict(db.query(Company.id, Company.name).filter(Company.id.in_(ids)).all()) if ids else {}
    for row in rows:
        row["default_company_name"] = names.get(row["default_company_id"], "")


product_brand_router = make_crud_router(
    "/api/product-brands", "product", ProductBrand,
    ProductBrandCreate, ProductBrandUpdate, ProductBrandOut, ["code", "name", "is_active"],
    unique_field="code", csv_headers=None,
    before_create=_check_create, before_update=_check_update, enrich_out=_attach_company_names,
    reference_entity="product_brand", api_label="thương hiệu hàng hóa", audit_entity="product_brand",
    read_cache_group="product_brand")   # duoc-CR-823
