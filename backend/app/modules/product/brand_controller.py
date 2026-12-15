"""CRUD Thương hiệu hàng hóa `/api/product-brands` (duoc-CR-809, tệp 01 mục 4.3).

KHÁC `/api/brands` (bộ phận đặt hàng của Thu mua). Gác bằng khóa quyền `product` (không thêm entity mới), nhật ký ghi dưới
tên `product_brand`. Không mở CSV. Sổ chặn xóa `product_brand` khai ở đây; phần Kho khai nối thêm chỗ dùng của mình bằng
`reference_guard.register("product_brand", ...)`.
"""
from app.core.crud import make_crud_router
from app.core.reference_guard import Reference, register

from .model import Product, ProductBrand
from .schema import ProductBrandCreate, ProductBrandOut, ProductBrandUpdate

register("product_brand", "Thương hiệu hàng hóa", [
    Reference(Product, "brand_id", "mã sản phẩm"),
])

product_brand_router = make_crud_router(
    "/api/product-brands", "product", ProductBrand,
    ProductBrandCreate, ProductBrandUpdate, ProductBrandOut, ["code", "name", "is_active"],
    unique_field="code", csv_headers=None,
    reference_entity="product_brand", api_label="thương hiệu hàng hóa", audit_entity="product_brand",
    read_cache_group="product_brand")   # duoc-CR-823
