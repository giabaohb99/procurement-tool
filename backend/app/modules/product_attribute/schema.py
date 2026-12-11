"""Schema tính chất của mã (duoc-CR-811): từ điển, lựa chọn, bộ ô theo phân loại.

Độ dài khớp cột ở `model.py` (`name` 100, `label` 100). `code` do máy sinh nên KHÔNG nhận từ người dùng. Kiểu 3, 5, 7, 8 của
`AttributeDataType` giữ chỗ cho đợt sau: gửi lên là 422.
"""
import math
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictFloat, StrictInt, StrictStr, StringConstraints, field_validator, model_validator

from app.core.product_codes import ATTRIBUTE_CREATABLE_TYPES, MAX_ATTRIBUTES_PER_PRODUCT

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


# ── Giá trị tính chất của một mã (đợt B) ─────────────────────────────────────────
MAX_VALUE_TEXT = 500            # khớp `tab_attribute_value.value_text` String(500)
MAX_INPUT_NUMBER = 10 ** 9      # trần số NGƯỜI NHẬP; trần sau đổi đơn vị (10**14) kiểm ở `unit_conversion`


class AttributeValueInput(BaseModel):
    """Một phần tử của phần chênh: đặt giá trị MỘT tính chất hoặc xóa nó. Đúng một trong ba: `value`, `option_id`, `clear`.

    `value`: chữ (kiểu chữ), số (kiểu số, kèm `unit_id` tùy chọn, mặc định đơn vị gốc), `true`/`false` (kiểu có / không);
    `value: null` hay `clear: true` là xóa giá trị (chưa ghi). `option_id` cho kiểu chọn một.
    """

    model_config = ConfigDict(extra="forbid")

    attribute_id: int
    value: StrictBool | StrictInt | StrictFloat | StrictStr | None = None
    unit_id: int | None = None
    option_id: int | None = None
    clear: bool = False

    @model_validator(mode="after")
    def _check_shape(self):
        wants_clear = self.clear or ("value" in self.model_fields_set and self.value is None)
        if [self.value is not None, self.option_id is not None, wants_clear].count(True) != 1:
            raise ValueError("Mỗi phần tử phải có đúng một trong: value, option_id, clear")
        v = self.value
        if isinstance(v, str):
            self.value = v = v.strip()
            if not v or len(v) > MAX_VALUE_TEXT:
                raise ValueError(f"Giá trị chữ không được rỗng và tối đa {MAX_VALUE_TEXT} ký tự")
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            if isinstance(v, float) and not math.isfinite(v):
                raise ValueError("Giá trị số không hợp lệ")
            if v < 0 or v > MAX_INPUT_NUMBER:
                raise ValueError(f"Giá trị số phải từ 0 đến {MAX_INPUT_NUMBER}")
        if self.unit_id is not None and (isinstance(v, bool) or not isinstance(v, (int, float))):
            raise ValueError("Chỉ giá trị số mới đi kèm unit_id")
        return self


class AttributeValuesPatch(BaseModel):
    """Thân `PATCH /api/products/{pid}/attributes`: phần chênh, tối đa 60 phần tử, mỗi tính chất một lần."""

    items: list[AttributeValueInput] = Field(min_length=1, max_length=MAX_ATTRIBUTES_PER_PRODUCT)

    @field_validator("items")
    @classmethod
    def _unique_attribute(cls, items: list[AttributeValueInput]):
        ids = [i.attribute_id for i in items]
        if len(set(ids)) != len(ids):
            raise ValueError("Mỗi tính chất chỉ xuất hiện một lần trong một lần lưu")
        return items
