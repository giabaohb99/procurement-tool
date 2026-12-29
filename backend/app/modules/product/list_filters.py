"""Bộ lọc SỐ của `GET /api/products` (duoc-CR-823 bước 1).

Trước đây `apply_filters` chỉ nhận cột chữ: gửi `brand_id=3` hay `biz_status=2` vẫn trả đủ 30.000 mã, không báo gì;
`item_role=1,2` bị bỏ qua im lặng; `item_group=Nhóm 3` là LIKE nên kéo cả "Nhóm 30..39". Module này gom các tham số đó:

- Cột khóa ngoài (`brand_id`, `item_group_id`, `legal_name_id`) và cột mã (`biz_status`, `design_status`, `legal_status`,
  `item_role`) so khớp CHÍNH XÁC, nhận một giá trị, nhiều giá trị cách nhau dấu phẩy, hoặc tham số lặp (`?x=1&x=2`).
- Sai kiểu (không phải số nguyên) là 422, không bỏ qua im lặng. Tham số rỗng coi như không gửi.
- `0` là giá trị thật (bẫy CR-322). `-1` nghĩa là "chưa gắn" (`IS NULL`) với ba cột khóa ngoài cho phép trống; ở cột mã thì
  `-1` không khớp dòng nào. Id lạ / mã lạ cho kết quả rỗng, không lỗi.
- `item_group` (chữ) giữ lại nhưng so khớp BẰNG chữ đó (không còn LIKE giữa chuỗi); muốn chính xác tuyệt đối dùng `item_group_id`.

Mọi cột đều có chỉ mục sẵn (`ix_tab_product_brand_role`, `..._group_active_code`, `..._biz_design`, `..._legal_name`,
`..._role_active_code`) trừ `legal_status` (ba giá trị, đếm 1 đến 11 ms ở 60.000 mã: chưa đáng thêm chỉ mục).
"""
import re

from fastapi import HTTPException, Request

from app.core.base_controller import read_multi_param

from app.modules.legal_name.model import LegalNameProduct

from .model import Product

MAX_VALUES = 50                 # trần số giá trị một tham số (chống `IN (...)` khổng lồ, theo backend-input-limits)
_INT64_MAX = 2**63 - 1
_INT_RE = re.compile(r"^-?[0-9]{1,19}$")   # ASCII, không nhận chữ số Unicode
NOT_ASSIGNED = -1               # `-1` = chưa gắn (`IS NULL`) ở cột khóa ngoài cho phép trống

# Tham số -> cột. Cột khóa ngoài cho phép NULL hiểu được `-1`.
NULLABLE_ID_FILTERS = {
    "brand_id": Product.brand_id,
    "item_group_id": Product.item_group_id,
}
CODE_FILTERS = {
    "biz_status": Product.biz_status,
    "design_status": Product.design_status,
    "legal_status": Product.legal_status,
}
ITEM_ROLE_KEYS = ("item_role", "item_roles")      # `item_roles` là dạng cũ, vẫn nhận

# Mọi tham số số do module này lo; trước giờ chỉ `item_role` nằm trong whitelist toán tử.
NUMERIC_FILTER_KEYS = (*NULLABLE_ID_FILTERS, "legal_name_id", *CODE_FILTERS, "item_role")


def _parse_ints(key: str, values: list[str]) -> list[int]:
    """Chuỗi -> số nguyên; sai kiểu hoặc quá trần thì 422 (không bỏ qua im lặng)."""
    if len(values) > MAX_VALUES:
        raise HTTPException(422, f"Tham số {key} nhận tối đa {MAX_VALUES} giá trị")
    out: list[int] = []
    for raw in values:
        text = raw.strip()
        if not _INT_RE.match(text):
            raise HTTPException(422, f"Tham số {key} phải là số nguyên hoặc danh sách số cách nhau dấu phẩy")
        number = int(text)
        if abs(number) > _INT64_MAX:
            raise HTTPException(422, f"Tham số {key} vượt giới hạn số nguyên")
        out.append(number)
    return out


def _in_condition(col, numbers: list[int], nullable: bool):
    """`col IN (...)`; `-1` (nếu cột cho NULL) thêm nhánh `IS NULL`."""
    from sqlalchemy import or_

    wants_null = nullable and NOT_ASSIGNED in numbers
    real = [n for n in numbers if not (nullable and n == NOT_ASSIGNED)]
    parts = []
    if real:
        parts.append(col == real[0] if len(real) == 1 else col.in_(real))
    if wants_null:
        parts.append(col.is_(None))
    return or_(*parts) if parts else None


def _legal_name_condition(numbers: list[int]):
    """Mã gắn một trong các pháp lý (tra bảng nối, một mã nhiều pháp lý: duoc-CR-919); `-1` = chưa gắn pháp lý nào."""
    from sqlalchemy import or_, select

    real = [n for n in numbers if n != NOT_ASSIGNED]
    parts = [Product.id.in_(select(LegalNameProduct.product_id).where(LegalNameProduct.legal_name_id.in_(real)))] if real else []
    if NOT_ASSIGNED in numbers:
        parts.append(Product.legal_name_id.is_(None))
    return or_(*parts)


def apply_product_list_filters(query, request: Request):
    """Áp các lọc số + lọc nhóm theo chữ lên truy vấn danh sách / xuất CSV sản phẩm. Gọi MỘT lần cho mỗi truy vấn."""
    for key, col in NULLABLE_ID_FILTERS.items():
        values = read_multi_param(request, key)
        if values:
            query = query.filter(_in_condition(col, _parse_ints(key, values), nullable=True))
    values = read_multi_param(request, "legal_name_id")
    if values:
        query = query.filter(_legal_name_condition(_parse_ints("legal_name_id", values)))
    for key, col in CODE_FILTERS.items():
        values = read_multi_param(request, key)
        if values:
            query = query.filter(_in_condition(col, _parse_ints(key, values), nullable=False))

    role_values: list[str] = []
    for key in ITEM_ROLE_KEYS:
        role_values += read_multi_param(request, key)
    if role_values:
        query = query.filter(_in_condition(Product.item_role, _parse_ints("item_role", role_values), nullable=False))

    group_text = (request.query_params.get("item_group") or "").strip()
    if group_text:
        query = query.filter(Product.item_group == group_text)       # khớp bằng, không LIKE: "Nhóm 3" khác "Nhóm 30"
    return query
