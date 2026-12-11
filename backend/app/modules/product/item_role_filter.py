"""Lọc loại mã mặc định cho các đường ĐỌC của Thu mua (duoc-CR-809, P1, mục 11.1 tệp 01 phần Sản phẩm).

Thu mua chỉ làm việc với mã loại 0 (chưa phân), 1 (vật tư bao bì), 2 (nguyên liệu). Mã loại 3 đến 5 (bán thành phẩm,
thành phẩm, phí dịch vụ) do Kho và Sản xuất nạp về sau không được hiện ở danh sách, ô chọn, công cụ AI, số đếm trang chủ
của Thu mua — trừ khi người gọi nói rõ loại mã muốn xem.

CHỈ dùng cho đường tìm / liệt kê. Đường tra ĐÚNG MỘT MÃ (lấy theo id, theo mã), nhập CSV / Excel, chống trùng, lịch sử mua,
Giá nguyên vật liệu, tự điền dòng chứng từ KHÔNG được lọc: chứng từ cũ vẫn phải tìm thấy mã của nó.
"""
from fastapi import HTTPException, Request

from app.core.product_codes import ItemRole

from .model import Product

# Loại mã Thu mua nhìn thấy mặc định. Muốn đổi phạm vi thì sửa đúng hằng này.
PURCHASING_ITEM_ROLES: tuple[int, ...] = (int(ItemRole.UNCLASSIFIED), int(ItemRole.PACKAGING), int(ItemRole.MATERIAL))


def has_item_role_param(request: Request | None) -> bool:
    """Người gọi có tự chọn loại mã không: `item_role`, `item_roles` hoặc `item_role__<toán tử>` có giá trị.

    Tham số rỗng (`?item_role=`) coi như không có, giống `apply_filters` bỏ qua giá trị rỗng.
    """
    if request is None:
        return False
    for key, value in request.query_params.items():
        if (key in ("item_role", "item_roles") or key.startswith("item_role__")) and str(value).strip():
            return True
    return False


def validate_item_role_params(request: Request | None) -> None:
    """Tham số loại mã không phải số (hoặc danh sách số) thì 422, không âm thầm bỏ lọc mặc định.

    `?item_role=abc` trước đây làm `has_item_role_param` trả True (bỏ lọc mặc định) trong khi `apply_filters` lại bỏ qua giá trị
    không phải số: kết quả là KHÔNG lọc gì. Nay báo lỗi rõ. Tham số rỗng vẫn coi như không có.
    """
    if request is None:
        return
    for key, value in request.query_params.items():
        if key in ("item_role", "item_roles") or key.startswith("item_role__"):
            parts = [p.strip() for p in str(value).split(",")] if str(value).strip() else []
            if any(not p.lstrip("-").isdigit() for p in parts):
                raise HTTPException(422, f"Tham số {key} phải là số hoặc danh sách số cách nhau dấu phẩy")


def purchasing_item_role_condition():
    """Điều kiện SQL `item_role IN (0, 1, 2)` cho công cụ AI, số đếm trang chủ, xuất Excel (không có `request`)."""
    return Product.item_role.in_(PURCHASING_ITEM_ROLES)


def apply_default_item_role_filter(query, request: Request | None = None):
    """Thêm `item_role IN (0, 1, 2)` trừ khi `request` đã có tham số loại mã (khi đó `apply_filters` lo)."""
    if has_item_role_param(request):
        return query
    return query.filter(purchasing_item_role_condition())


def build_search_condition(search: str):
    """Điều kiện tìm chữ của danh sách sản phẩm: bốn `LIKE` cũ (giữ nguyên hành vi) HOẶC `search_text LIKE` chữ đã bỏ dấu.

    Bốn `LIKE` cũ không escape (người dùng gõ `%` vẫn là ký tự đại diện như trước); nhánh mới dùng `autoescape` nên
    `%` / `_` gõ vào chỉ là chữ thường. Tập kết quả chỉ lớn lên so với trước P1.
    """
    from sqlalchemy import or_

    from .search_text import fold_search_keyword

    text = search.strip()
    like = f"%{text}%"
    conds = [Product.code.like(like), Product.name.like(like),
             Product.hh_code.like(like), Product.hh_name.like(like)]
    folded = fold_search_keyword(text)
    if folded:
        conds.append(Product.search_text.contains(folded, autoescape=True))
    return or_(*conds)
