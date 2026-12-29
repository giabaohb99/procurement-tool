"""Schema ghi / đọc của tên pháp lý (duoc-CR-812). Độ dài khớp cột ở `model.py`; chuỗi dài hơn cột là 422, không phải 500.

Mã của tên (`code`) gõ được (trống thì hệ thống sinh). Bộ mã (`category`...) kiểm ở service theo `legal_codes`.
"""
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

Str255 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=255)]
Str500 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
Str100 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)]
Code50 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=50)]
Name255 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]

MAX_LINK_PRODUCTS = 500      # trần mã gắn tên một lần


class LegalNameCreate(BaseModel):
    name: Name255
    code: Code50 = ""
    category: int = 9
    active_ingredient: Str500 = ""
    note: Str500 = ""


class LegalNameUpdate(BaseModel):
    """Chỉ đổi trường được gửi. `code` không đổi sau khi tạo."""

    name: Name255 | None = None
    category: int | None = None
    active_ingredient: Str500 | None = None
    note: Str500 | None = None
    is_active: bool | None = None


class ProductLegalNameLink(BaseModel):
    """Gắn thêm một pháp lý cho một hay nhiều mã; `remove` thì bỏ pháp lý đó; `legal_name_id` null thì bỏ mọi pháp lý."""

    product_ids: list[int] = Field(min_length=1, max_length=MAX_LINK_PRODUCTS)
    legal_name_id: int | None = None
    remove: bool = False
