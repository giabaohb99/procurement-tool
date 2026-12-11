"""Schema tính chất của mã (duoc-CR-811): từ điển, lựa chọn, bộ ô theo phân loại.

Độ dài khớp cột ở `model.py` (`name` 100, `label` 100). `code` do máy sinh nên KHÔNG nhận từ người dùng. Kiểu 3, 5, 7, 8 của
`AttributeDataType` giữ chỗ cho đợt sau: gửi lên là 422.
"""
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, field_validator

from app.core.product_codes import ATTRIBUTE_CREATABLE_TYPES

#  Cắt khoảng trắng hai đầu, không cho rỗng, trần theo cột `String(100)`.
Name100 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
MAX_GROUP_ATTRIBUTES = 100   # trần bộ ô của một phân loại (một lần PUT)


def _check_data_type(value: int | None) -> int | None:
    if value is not None and value not in ATTRIBUTE_CREATABLE_TYPES:
        raise ValueError("Kiểu dữ liệu chưa hỗ trợ: chỉ nhận 1 (chữ), 2 (số), 4 (chọn một), 6 (có / không)")
    return value


class AttributeCreate(BaseModel):
    name: Name100
    data_type: int
    unit_id: int | None = None
    sort_order: int | None = Field(None, ge=0, le=1_000_000)

    _check_type = field_validator("data_type")(_check_data_type)


class AttributeUpdate(BaseModel):
    """Chỉ đổi những trường được gửi. `data_type`, `unit_id` bị khóa khi tính chất đã có giá trị hay là tính chất hệ thống."""

    name: Name100 | None = None
    data_type: int | None = None
    unit_id: int | None = None
    sort_order: int | None = Field(None, ge=0, le=1_000_000)
    is_active: bool | None = None

    _check_type = field_validator("data_type")(_check_data_type)


class AttributeOptionCreate(BaseModel):
    label: Name100
    sort_order: int | None = Field(None, ge=0, le=1_000_000)


class AttributeOptionUpdate(BaseModel):
    label: Name100 | None = None
    sort_order: int | None = Field(None, ge=0, le=1_000_000)
    is_active: bool | None = None


class GroupAttributeSet(BaseModel):
    """Thân `PUT /api/item-groups/{id}/attributes`: danh sách id tính chất THEO THỨ TỰ hiện, thay cả bộ."""

    attribute_ids: list[int] = Field(default_factory=list, max_length=MAX_GROUP_ATTRIBUTES)
