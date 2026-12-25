"""Xuất Excel danh mục Sản phẩm theo bộ lọc của danh sách (duoc-CR-824, BE-7).

Cùng tập dòng và thứ tự với `GET /api/products` (kể cả `item_role`, `has_active_bom`, tìm chữ, `sort_by`), khác ở chỗ lọc phạm vi theo
hành động `export`. Cột *Có định mức* luôn có; cột *Pháp lý* chỉ có khi người xuất có `legal_name.read` (không rò qua tệp).
Trần riêng `MAX_PRODUCT_ROWS` để xuất được cả danh mục một lần (duoc-CR-907: danh mục đã hơn 13.000 mã, trần chung 5.000 chặn mất);
quá thì 400 nhắc thu hẹp bộ lọc. Từ duoc-CR-908 đọc từng khối và ghi dần xuống đĩa: RAM không tăng theo số mã.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import user_has_permission
from app.core.export_stream import collect_ids, hold_export_slot, iter_rows_by_chunk
from app.core.export_xlsx import Col
from app.core.product_codes import (ITEM_ROLE_SET, PRODUCT_BIZ_STATUS_SET, PRODUCT_DESIGN_STATUS_SET,
                                    PRODUCT_LEGAL_STATUS_SET)
from app.modules.export_log.xlsx_log import finish_xlsx_stream

from .list_include import attach_includes
from .model import Product, ProductBrand

#  RAM không còn là lý do của trần này; trần giữ cho một lượt tải ngay chỉ mất vài giây. Hơn nữa thì phải chạy nền.
MAX_PRODUCT_ROWS = 30_000

BASE_COLUMNS = [
    Col("code", "Mã", width=18), Col("name", "Tên", width=32), Col("item_role_label", "Loại mã", width=16),
    Col("item_group", "Phân loại", width=16), Col("unit", "ĐVT", width=10), Col("barcode", "Mã vạch", width=18), Col("brand_name", "Thương hiệu", width=16),
    Col("legal_name", "Tên pháp lý", width=28), Col("hh_code", "Mã HH", width=14), Col("hh_name", "Tên HH", width=24),
    Col("biz_status_label", "Trạng thái sử dụng", width=18), Col("design_status_label", "Trạng thái thiết kế", width=18),
    Col("legal_status_label", "Trạng thái pháp lý (nhãn tay)", width=22), Col("has_active_bom", "Có định mức", kind="bool", width=12),
]
LEGAL_COLUMN = Col("legal_display_label", "Pháp lý (tính từ giấy tờ)", width=24)
TAIL_COLUMNS = [Col("is_active", "Đang dùng", kind="bool", width=12), Col("updated_at", "Ngày cập nhật", kind="datetime", width=18)]


#  Chỉ lấy cột cần ghi, không dựng cả bản ghi sản phẩm.
_LOAD_COLUMNS = [getattr(Product, name) for name in (
    "id", "code", "name", "item_role", "item_group", "unit", "barcode", "brand_id", "legal_name", "hh_code", "hh_name",
    "biz_status", "design_status", "legal_status", "is_active", "updated_at")]
_LABEL_SETS = {"item_role": ITEM_ROLE_SET, "biz_status": PRODUCT_BIZ_STATUS_SET,
               "design_status": PRODUCT_DESIGN_STATUS_SET, "legal_status": PRODUCT_LEGAL_STATUS_SET}


def _load_rows(db: Session, user, ids: list[int], brands: dict[int, str], include: set[str]) -> list[dict]:
    """Một khối mã kèm nhãn, thương hiệu, định mức, pháp lý. Số câu truy vấn của mỗi khối cố định."""
    rows = [dict(r) for r in db.execute(select(*_LOAD_COLUMNS).where(Product.id.in_(ids))).mappings()]
    for r in rows:
        r["brand_name"] = brands.get(r["brand_id"], "")
        for key, code_set in _LABEL_SETS.items():
            r[f"{key}_label"] = code_set.label_of(str(r[key]))
    attach_includes(db, user, rows, include)
    return rows


def export_products(db: Session, user, query, filters: dict):
    """`query` đã qua phạm vi `export`, bộ lọc, tìm chữ và thứ tự của danh sách."""
    with hold_export_slot():
        ids = collect_ids(query, Product.id, MAX_PRODUCT_ROWS)
        with_legal = user_has_permission(db, user, "legal_name", "read")
        include = {"bom", "legal"} if with_legal else {"bom"}
        #  Phải `.all()`: đưa thẳng kết quả vào `dict()` thì Python tưởng là từ điển (có `.keys()`) rồi vỡ (duoc-CR-907).
        brands = dict(db.execute(select(ProductBrand.id, ProductBrand.name)).all())
        rows = iter_rows_by_chunk(ids, lambda part: _load_rows(db, user, part, brands, include))
        columns = [*BASE_COLUMNS, *([LEGAL_COLUMN] if with_legal else []), *TAIL_COLUMNS]
        return finish_xlsx_stream(db, user, "product", "san-pham", columns, rows, "San pham", filters)
