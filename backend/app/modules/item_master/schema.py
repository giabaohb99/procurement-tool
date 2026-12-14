"""Schema của danh mục mã hàng sản xuất (loại mã, thuộc tính, giá trị thuộc tính). Mọi chuỗi có trần độ dài khớp cột."""
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.item_master_codes import AttributeDataType, ItemCodeRule, ItemKind
from app.modules.employee.field_limits import Str10, Str20, Str50, Str100, Str255, Str500

MAX_TYPE_ATTRIBUTES = 60       # một loại mã hiện tối đa 60 ô thuộc tính — đủ cho khối VTBB nhiều thuộc tính nhất (~15)
MAX_OPTIONS = 300              # một thuộc tính chọn tối đa 300 giá trị (danh mục màu, hoạt chất)
MAX_PRODUCT_VALUES = 60


def _check_enum(value: int, enum, allow_zero: bool = False) -> int:
    if allow_zero and value == 0:
        return value
    if value not in {int(m) for m in enum}:
        raise ValueError(f"Giá trị {value} không có trong bộ mã")
    return value


def _check_year(value: date | None) -> date | None:
    """Ngày hạn tạo mã: năm hợp lý (MySQL nhận tới năm 9999, ô gõ nhầm 0001 là một hạn vô nghĩa)."""
    if value is not None and not (2000 <= value.year <= 2100):
        raise ValueError("Ngày phải trong khoảng năm 2000–2100")
    return value


# ---- Loại mã ----
class ItemCodeTypeCreate(BaseModel):
    code: Str20
    name: Str100
    item_kind: int = 0
    code_rule: int = int(ItemCodeRule.SEQUENCE)
    number_width: int = Field(4, ge=2, le=8)
    is_stocked: bool = True
    name_pattern: Str255 = ""
    sort_order: int = Field(0, ge=0, le=100000)
    note: str = Field("", max_length=2000)
    is_active: bool = True
    create_until: date | None = None    # tạo mã mới tới hết ngày này; trống = không hạn

    @field_validator("create_until")
    @classmethod
    def _until(cls, v: date | None) -> date | None:
        return _check_year(v)

    @field_validator("code")
    @classmethod
    def _clean_code(cls, v: str) -> str:
        v = v.strip().upper()
        if not v or " " in v:
            raise ValueError("Tiền tố mã không được trống và không chứa khoảng trắng")
        return v

    @field_validator("item_kind")
    @classmethod
    def _kind(cls, v: int) -> int:
        return _check_enum(v, ItemKind, allow_zero=True)

    @field_validator("code_rule")
    @classmethod
    def _rule(cls, v: int) -> int:
        return _check_enum(v, ItemCodeRule)


class ItemCodeTypeUpdate(BaseModel):
    """Không cho đổi `code`: tiền tố đã gắn vào mã hàng thật, đổi là lệch hết."""

    name: Str100 | None = None
    item_kind: int | None = None
    code_rule: int | None = None
    number_width: int | None = Field(None, ge=2, le=8)
    is_stocked: bool | None = None
    name_pattern: Str255 | None = None
    sort_order: int | None = Field(None, ge=0, le=100000)
    note: str | None = Field(None, max_length=2000)
    is_active: bool | None = None
    create_until: date | None = None    # gửi null = bỏ hạn (ô ngày để trống)

    @field_validator("create_until")
    @classmethod
    def _until(cls, v: date | None) -> date | None:
        return _check_year(v)

    @field_validator("item_kind")
    @classmethod
    def _kind(cls, v: int | None) -> int | None:
        return None if v is None else _check_enum(v, ItemKind, allow_zero=True)

    @field_validator("code_rule")
    @classmethod
    def _rule(cls, v: int | None) -> int | None:
        return None if v is None else _check_enum(v, ItemCodeRule)


class ItemCodeTypeOut(ItemCodeTypeCreate):
    id: int
    product_count: int = 0
    display_name: str = ""
    updated_at: datetime | None = None
    model_config = {"from_attributes": True}


# ---- Thuộc tính ----
class AttributeCreate(BaseModel):
    code: Str50
    name: Str100
    data_type: int = int(AttributeDataType.TEXT)
    unit_label: Str20 = ""
    is_filterable: bool = True
    sort_order: int = Field(0, ge=0, le=100000)
    note: Str255 = ""
    is_active: bool = True

    @field_validator("code")
    @classmethod
    def _slug(cls, v: str) -> str:
        v = v.strip().lower()
        if not v or not all(c.isascii() and (c.isalnum() or c == "_") for c in v):
            raise ValueError("Mã thuộc tính chỉ gồm chữ không dấu, số và dấu gạch dưới")
        return v

    @field_validator("data_type")
    @classmethod
    def _dtype(cls, v: int) -> int:
        return _check_enum(v, AttributeDataType)


class AttributeUpdate(BaseModel):
    """Không cho đổi `code` (khóa nạp dữ liệu) và `data_type` (giá trị đã lưu theo kiểu cũ)."""

    name: Str100 | None = None
    unit_label: Str20 | None = None
    is_filterable: bool | None = None
    sort_order: int | None = Field(None, ge=0, le=100000)
    note: Str255 | None = None
    is_active: bool | None = None


class AttributeOut(AttributeCreate):
    id: int
    option_count: int = 0
    updated_at: datetime | None = None
    model_config = {"from_attributes": True}


class AttributeOptionIn(BaseModel):
    id: int = 0                 # 0 = giá trị mới
    value: Str100
    short_code: Str10 = ""
    sort_order: int = Field(0, ge=0, le=100000)
    is_active: bool = True

    @field_validator("value")
    @classmethod
    def _strip(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Giá trị chọn không được trống")
        return v


class AttributeOptionsPut(BaseModel):
    options: list[AttributeOptionIn] = Field(default_factory=list, max_length=MAX_OPTIONS)


# ---- Bộ thuộc tính của loại mã ----
class CodeTypeAttributeIn(BaseModel):
    attribute_id: int = Field(gt=0)
    is_required: bool = False
    is_identity: bool = False
    sort_order: int = Field(0, ge=0, le=100000)
    section: str = Field("", max_length=50)     # nhóm hiển thị trên trang sản phẩm, rỗng = không chia nhóm


class CodeTypeAttributesPut(BaseModel):
    items: list[CodeTypeAttributeIn] = Field(default_factory=list, max_length=MAX_TYPE_ATTRIBUTES)


# ---- Giá trị thuộc tính của một mã hàng ----
class ProductAttributeValueIn(BaseModel):
    attribute_id: int = Field(gt=0)
    #  Chữ / ngày: chuỗi; số: số hoặc chuỗi số; chọn: id giá trị chọn (số); có / không: true / false. Rỗng / None = bỏ giá trị.
    value: str | int | float | bool | None = None

    @field_validator("value")
    @classmethod
    def _limit(cls, v):
        if isinstance(v, str) and len(v) > 255:
            raise ValueError("Giá trị tối đa 255 ký tự")
        return v


class ProductAttributesPut(BaseModel):
    values: list[ProductAttributeValueIn] = Field(default_factory=list, max_length=MAX_PRODUCT_VALUES)


class DuplicateCheckIn(BaseModel):
    code_type_id: int = Field(gt=0)
    values: list[ProductAttributeValueIn] = Field(default_factory=list, max_length=MAX_PRODUCT_VALUES)
    exclude_product_id: int = 0


# ---- Mã NCC gia công (DEGO ↔ NCC) ----
MAX_CONFIRM_IDS = 500


def _strip_required(v: str, label: str) -> str:
    v = (v or "").strip()
    if not v:
        raise ValueError(f"{label} không được trống")
    return v


class SupplierItemMapCreate(BaseModel):
    """Trạng thái KHÔNG gửi được ở đây: cặp mới luôn là Chưa chốt; chốt / bỏ chốt đi qua đường riêng (quyền `approve`)."""

    supplier_code: Str50
    supplier_item_code: Str50
    supplier_item_name: Str255 = ""
    product_code: Str50
    qty_per_unit: Decimal = Field(Decimal(1), gt=0, le=Decimal(1_000_000), decimal_places=3)
    item_kind: int = 0
    note: Str500 = ""

    @field_validator("supplier_code")
    @classmethod
    def _sup(cls, v: str) -> str:
        return _strip_required(v, "Nhà cung cấp gia công")

    @field_validator("supplier_item_code")
    @classmethod
    def _sup_code(cls, v: str) -> str:
        return _strip_required(v, "Mã của NCC")

    @field_validator("product_code")
    @classmethod
    def _prod(cls, v: str) -> str:
        return _strip_required(v, "Mã DEGO")

    @field_validator("item_kind")
    @classmethod
    def _kind(cls, v: int) -> int:
        return _check_enum(v, ItemKind, allow_zero=True)


class SupplierItemMapUpdate(BaseModel):
    """Đổi NCC / mã NCC / mã DEGO của cặp ĐÃ CHỐT thì cặp quay về Chưa chốt (xem `controller._reset_on_key_change`)."""

    supplier_code: Str50 | None = None
    supplier_item_code: Str50 | None = None
    supplier_item_name: Str255 | None = None
    product_code: Str50 | None = None
    qty_per_unit: Decimal | None = Field(None, gt=0, le=Decimal(1_000_000), decimal_places=3)
    item_kind: int | None = None
    note: Str500 | None = None

    @field_validator("supplier_code", "supplier_item_code", "product_code")
    @classmethod
    def _not_blank(cls, v: str | None) -> str | None:
        return None if v is None else _strip_required(v, "Mã")

    @field_validator("item_kind")
    @classmethod
    def _kind(cls, v: int | None) -> int | None:
        return None if v is None else _check_enum(v, ItemKind, allow_zero=True)


class SupplierItemMapOut(BaseModel):
    id: int
    supplier_code: str
    supplier_item_code: str
    supplier_item_name: str = ""
    product_code: str
    qty_per_unit: Decimal = Decimal(1)
    item_kind: int = 0
    status: int = 1
    confirmed_by: int = 0
    confirmed_at: datetime | None = None
    note: str = ""
    created_by: int = 0
    updated_by: int = 0
    updated_at: datetime | None = None
    #  Gắn thêm ở controller (một truy vấn cho cả trang): tên NCC, tên mã DEGO, người chốt.
    supplier_name: str = ""
    product_name: str = ""
    product_exists: bool = True
    confirmed_by_name: str = ""
    model_config = {"from_attributes": True}


class SupplierItemMapIdsIn(BaseModel):
    ids: list[int] = Field(min_length=1, max_length=MAX_CONFIRM_IDS)
    reason: str = Field("", max_length=500)   # ghi vào sổ vết quyết định (không bắt buộc với chốt / bỏ chốt)
