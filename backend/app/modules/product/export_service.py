"""Xuất Excel danh mục Sản phẩm theo bộ lọc của danh sách (duoc-CR-824, BE-7).

Cùng tập dòng và thứ tự với `GET /api/products` (kể cả `item_role`, `has_active_bom`, tìm chữ, `sort_by`), khác ở chỗ lọc phạm vi theo
hành động `export`. Cột *Có định mức* luôn có; cột *Pháp lý* chỉ có khi người xuất có `legal_name.read` (không rò qua tệp).
Trần 5.000 dòng (`core/export_xlsx.MAX_ROWS`); quá thì 400 nhắc thu hẹp bộ lọc.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import user_has_permission
from app.core.export_xlsx import Col, check_row_limit
from app.modules.export_log.xlsx_log import finish_xlsx_export

from .list_include import attach_includes
from .model import ProductBrand
from .schema import ProductOut

BASE_COLUMNS = [
    Col("code", "Mã", width=18), Col("name", "Tên", width=32), Col("item_role_label", "Loại mã", width=16),
    Col("item_group", "Phân loại", width=16), Col("unit", "ĐVT", width=10), Col("barcode", "Mã vạch", width=18), Col("brand_name", "Thương hiệu", width=16),
    Col("legal_name", "Tên pháp lý", width=28), Col("hh_code", "Mã HH", width=14), Col("hh_name", "Tên HH", width=24),
    Col("biz_status_label", "Trạng thái sử dụng", width=18), Col("design_status_label", "Trạng thái thiết kế", width=18),
    Col("legal_status_label", "Trạng thái pháp lý (nhãn tay)", width=22), Col("has_active_bom", "Có định mức", kind="bool", width=12),
]
LEGAL_COLUMN = Col("legal_display_label", "Pháp lý (tính từ giấy tờ)", width=24)
TAIL_COLUMNS = [Col("is_active", "Đang dùng", kind="bool", width=12), Col("updated_at", "Ngày cập nhật", kind="datetime", width=18)]


def export_products(db: Session, user, query, filters: dict):
    """`query` đã qua phạm vi `export`, bộ lọc, tìm chữ và thứ tự của danh sách."""
    total = query.count()
    check_row_limit(total)
    items = query.all() if total else []
    rows = [ProductOut.model_validate(i).model_dump() for i in items]
    include = {"bom"}
    with_legal = user_has_permission(db, user, "legal_name", "read")
    if with_legal:
        include.add("legal")
    attach_includes(db, user, rows, include)
    brand_ids = {r["brand_id"] for r in rows if r["brand_id"]}
    brands = dict(db.execute(select(ProductBrand.id, ProductBrand.name).where(ProductBrand.id.in_(brand_ids)))) if brand_ids else {}
    for r in rows:
        r["brand_name"] = brands.get(r["brand_id"], "")
    columns = [*BASE_COLUMNS, *([LEGAL_COLUMN] if with_legal else []), *TAIL_COLUMNS]
    return finish_xlsx_export(db, user, "product", "san-pham", columns, rows, "San pham", filters)
