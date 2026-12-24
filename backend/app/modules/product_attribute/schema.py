"""Schema thuộc tính của mã (duoc-CR-811): từ điển, lựa chọn, bộ ô theo phân loại.

Độ dài khớp cột ở `model.py` (`name` 100, `label` 100). `code` do máy sinh nên KHÔNG nhận từ người dùng. Kiểu 3, 5, 7, 8 của
`AttributeDataType` giữ chỗ cho đợt sau: gửi lên là 422.
"""
import math
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictFloat, StrictInt, StrictStr, StringConstraints, field_validator, model_validator

from app.core.product_codes import ATTRIBUTE_CREATABLE_TYPES, MAX_ATTRIBUTES_PER_PRODUCT, ItemRole
from app.modules.product.code_rules import normalize_product_code
from app.modules.product.schema import ProductCreate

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
    """Chỉ đổi những trường được gửi. `data_type`, `unit_id` bị khóa khi thuộc tính đã có giá trị hay là thuộc tính hệ thống."""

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


class AttributeOptionMerge(BaseModel):
    """Lựa chọn NHẬN khi gộp (duoc-CR-886)."""

    target_option_id: int


class GroupAttributeSet(BaseModel):
    """Thân `PUT /api/item-groups/{id}/attributes`: danh sách id thuộc tính THEO THỨ TỰ hiện, thay cả bộ."""

    attribute_ids: list[int] = Field(default_factory=list, max_length=MAX_GROUP_ATTRIBUTES)
    required_ids: list[int] | None = Field(None, max_length=MAX_GROUP_ATTRIBUTES)


# ── Giá trị thuộc tính của một mã (đợt B) ─────────────────────────────────────────
MAX_VALUE_TEXT = 500            # khớp `tab_attribute_value.value_text` String(500)
MAX_INPUT_NUMBER = 10 ** 9      # trần số NGƯỜI NHẬP; trần sau đổi đơn vị (10**14) kiểm ở `unit_conversion`


class AttributeValueInput(BaseModel):
    """Một phần tử của phần chênh: đặt giá trị MỘT thuộc tính hoặc xóa nó. Đúng một trong ba: `value`, `option_id`, `clear`.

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


def _check_unique_attribute(items: list[AttributeValueInput]) -> list[AttributeValueInput]:
    ids = [i.attribute_id for i in items]
    if len(set(ids)) != len(ids):
        raise ValueError("Mỗi thuộc tính chỉ xuất hiện một lần trong một lần lưu")
    return items


class AttributeValuesPatch(BaseModel):
    """Thân `PATCH /api/products/{pid}/attributes`: phần chênh, tối đa 60 phần tử, mỗi thuộc tính một lần."""

    items: list[AttributeValueInput] = Field(min_length=1, max_length=MAX_ATTRIBUTES_PER_PRODUCT)

    _unique_items = field_validator("items")(_check_unique_attribute)


# ── Mẫu thuộc tính (duoc-CR-890) ─────────────────────────────────────────────────
class AttributeTemplateItem(AttributeValueInput):
    """Một ô của mẫu: như một giá trị của mã, nhưng được để trống cả ba trường (ô hiện sẵn, người dùng tự điền)."""

    @model_validator(mode="after")
    def _check_shape(self):
        if self.clear:
            raise ValueError("Ô của mẫu không nhận clear; để trống thì chỉ gửi attribute_id")
        if self.value is None and self.option_id is None:
            if self.unit_id is not None:
                raise ValueError("Chỉ giá trị số mới đi kèm unit_id")
            return self
        return super()._check_shape()


class AttributeTemplateSave(BaseModel):
    """Thân tạo mẫu và thay mẫu. `item_group` là TÊN phân loại như biểu mẫu sản phẩm; tên không có trong danh mục thì mẫu không giữ."""

    name: Name100
    item_role: ItemRole = ItemRole.UNCLASSIFIED
    item_group: str = Field("", max_length=150)
    items: list[AttributeTemplateItem] = Field(min_length=1, max_length=MAX_ATTRIBUTES_PER_PRODUCT)

    _unique_items = field_validator("items")(_check_unique_attribute)


class SimilarProductsQuery(BaseModel):
    """Thân `POST /api/products/similar`: thông tin của mã đang khai, để dò mã đã có trùng bộ thuộc tính."""

    model_config = ConfigDict(extra="forbid")

    item_group: str = Field(max_length=150)
    brand_id: int | None = None
    hh_code: str = Field("", max_length=50)
    items: list[AttributeValueInput] = Field(max_length=MAX_ATTRIBUTES_PER_PRODUCT)


# ── Tạo nhiều mã một lượt (duoc-CR-888) ──────────────────────────────────────────
MAX_BATCH_ROWS = 30


class ProductBatchRow(BaseModel):
    """Một mã trong lượt: mã hàng (chuẩn hóa như tạo từng mã), tên và các thuộc tính của riêng nó."""

    model_config = ConfigDict(extra="forbid")

    code: str = Field(max_length=200)
    name: str = Field(min_length=1, max_length=255)
    items: list[AttributeValueInput] = Field(default_factory=list, max_length=MAX_ATTRIBUTES_PER_PRODUCT)

    @field_validator("code")
    @classmethod
    def _normalize_code(cls, value: str) -> str:
        code = normalize_product_code(value)
        if not code or len(code) > 50:
            raise ValueError("Mã hàng là bắt buộc và tối đa 50 ký tự")
        return code

    @field_validator("name")
    @classmethod
    def _require_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Tên hàng là bắt buộc")
        return value.strip()

    _unique_items = field_validator("items")(_check_unique_attribute)


class ProductBatchShared(ProductCreate):
    """Phần chung của cả lượt: như tạo một mã; mã và tên lấy ở từng dòng nên có gửi ở đây cũng bỏ qua."""

    code: str = Field("", max_length=50)
    name: str = Field("", max_length=255)
    item_role: ItemRole


class ProductBatchCreate(BaseModel):
    """Thân `POST /api/products/batch`."""

    base: ProductBatchShared
    rows: list[ProductBatchRow] = Field(min_length=1, max_length=MAX_BATCH_ROWS)

    @field_validator("rows")
    @classmethod
    def _unique_code(cls, rows: list[ProductBatchRow]):
        codes = [r.code for r in rows]
        repeated = sorted({c for c in codes if codes.count(c) > 1})
        if repeated:
            raise ValueError(f"Mã hàng lặp trong cùng lượt: {', '.join(repeated)}")
        return rows


class ProductBatchCheckRow(BaseModel):
    """Một dòng cần kiểm; mã có thể còn trống."""

    model_config = ConfigDict(extra="forbid")

    code: str = Field("", max_length=200)
    items: list[AttributeValueInput] = Field(default_factory=list, max_length=MAX_ATTRIBUTES_PER_PRODUCT)

    @field_validator("code")
    @classmethod
    def _normalize_code(cls, value: str) -> str:
        return normalize_product_code(value)


class ProductBatchCheck(BaseModel):
    """Thân `POST /api/products/batch-check`: kiểm trùng cả bảng trước khi tạo."""

    model_config = ConfigDict(extra="forbid")

    item_group: str = Field("", max_length=150)
    brand_id: int | None = None
    hh_code: str = Field("", max_length=50)
    rows: list[ProductBatchCheckRow] = Field(max_length=MAX_BATCH_ROWS)
