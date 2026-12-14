from datetime import datetime

from pydantic import BaseModel, Field, field_validator, model_validator
from app.modules.employee.field_limits import Str25, Str30, Str50, Str100, Str255, Str500

#  Trần ô Mô tả (cột TEXT): đủ một trang mô tả, chặn dán nhầm cả tài liệu vào ô.
DESCRIPTION_MAX = 4000


def _blank_to_none(v):
    """Ô số để trống gửi chuỗi rỗng — nghĩa là chưa khai (NULL), không phải 0."""
    return None if v in ("", None) else v


class ProductInfoFields(BaseModel):
    """Các ô của trang thông tin theo mẫu MISA (kế hoạch 261207), dùng chung cho tạo và sửa."""

    production_unit: Str25 | None = None
    min_stock: float | None = Field(None, ge=0, le=1e12)
    max_stock: float | None = Field(None, ge=0, le=1e12)
    loss_rate: float | None = Field(None, ge=0, le=100)      # phần trăm
    vat_rate: float | None = Field(None, ge=0, le=100)       # phần trăm
    description: str | None = Field(None, max_length=DESCRIPTION_MAX)
    #  Không phải cột của `tab_product`: nhóm ghi ở bảng nối, giá ghi ở bảng giá cố định (luật không đặt giá lên mã hàng).
    group_ids: list[int] | None = Field(None, max_length=50)
    fixed_purchase_price: float | None = Field(None, ge=0, le=1e15)

    @field_validator("min_stock", "max_stock", "loss_rate", "vat_rate", "fixed_purchase_price", mode="before")
    @classmethod
    def _blank_number(cls, v):
        return _blank_to_none(v)

    @model_validator(mode="after")
    def _min_not_above_max(self):
        if self.min_stock is not None and self.max_stock is not None and self.min_stock > self.max_stock:
            raise ValueError("Tồn tối thiểu không được lớn hơn tồn tối đa")
        return self


#  Trường không phải cột của `tab_product`, service tách ra trước khi gán vào model.
VIRTUAL_FIELDS = ("group_ids", "fixed_purchase_price")


class ProductBase(BaseModel):
    code: Str50
    name: Str255
    invoice_name: Str255 = ""
    legal_name: Str255 = ""
    item_group: Str50 = ""
    unit: Str25 = ""
    hh_code: Str50 = ""
    hh_name: Str255 = ""
    specs: Str255 = ""
    is_active: bool = True
    code_type_id: int = Field(0, ge=0)      # loại mã (QLSX đợt đầu); 0 = chưa gắn

    @field_validator("code_type_id", mode="before")
    @classmethod
    def _blank_type_is_zero(cls, v):
        """Ô chọn để trống gửi chuỗi rỗng / null — nghĩa là chưa gắn loại mã."""
        return 0 if v in (None, "") else v


class ProductCreate(ProductBase, ProductInfoFields):
    """Tạo mã. `is_active` chỉ chọn trạng thái BAN ĐẦU (Đang hoạt động / Ngưng sử dụng); sau đó đổi qua yêu cầu đổi trạng thái."""


class ProductUpdate(ProductInfoFields):
    """Sửa mã. KHÔNG có `is_active` / `status_id`: trạng thái chỉ đổi qua `POST /api/products/{id}/status-changes`
    (có lý do, có thể phải duyệt) — để ô Trạng thái ở biểu mẫu không đi vòng qua bước duyệt.

    `code` gửi kèm mà khác mã hiện tại = đổi mã: chỉ Quản trị hệ thống, đổi đồng loạt ở mọi bảng nối về mã
    (`code_service.rename_code`). Gửi đúng mã hiện tại thì bỏ qua — biểu mẫu luôn gửi đủ ô."""

    code: Str50 | None = None
    name: Str255 | None = None
    invoice_name: Str255 | None = None
    legal_name: Str255 | None = None
    item_group: Str50 | None = None
    unit: Str25 | None = None
    hh_code: Str50 | None = None
    hh_name: Str255 | None = None
    specs: Str255 | None = None
    code_type_id: int | None = Field(None, ge=0)

    @field_validator("code_type_id", mode="before")
    @classmethod
    def _blank_type_is_zero(cls, v):
        return 0 if v == "" else v


class ProductOut(ProductBase):
    id: int
    updated_at: datetime | None = None   # bao-CR-294 — cột "Ngày cập nhật" ở màn danh sách
    #  QLSX đợt đầu: gắn thêm ở controller (`item_master.service.attach_code_types`), không phải cột.
    code_type_code: str = ""
    code_type_name: str = ""
    item_kind: int = 0
    production_unit: str = ""
    min_stock: float | None = None
    max_stock: float | None = None
    loss_rate: float | None = None
    vat_rate: float | None = None
    description: str = ""
    status_id: int = 0
    model_config = {"from_attributes": True}

    @field_validator("description", "production_unit", mode="before")
    @classmethod
    def _none_text(cls, v):
        return v or ""


# ---------------------------------------------------------------- đổi trạng thái

class StatusChangeIn(BaseModel):
    to_status_id: int = Field(..., gt=0)
    reason: Str500 = Field(..., min_length=1)


class StatusDecisionIn(BaseModel):
    note: Str500 = ""


# ---------------------------------------------------------------- danh mục trạng thái

class ProductStatusCreate(BaseModel):
    code: Str30
    name: Str100
    allow_use: bool = True
    requires_approval: bool = False
    sort_order: int = Field(0, ge=0, le=9999)
    note: Str255 = ""
    is_active: bool = True


class ProductStatusUpdate(BaseModel):
    name: Str100 | None = None
    allow_use: bool | None = None
    requires_approval: bool | None = None
    sort_order: int | None = Field(None, ge=0, le=9999)
    note: Str255 | None = None
    is_active: bool | None = None


class ProductStatusOut(ProductStatusCreate):
    id: int
    model_config = {"from_attributes": True}


# ---------------------------------------------------------------- Nhóm VTHH

class ProductGroupCreate(BaseModel):
    code: Str30
    name: Str100
    note: Str255 = ""
    sort_order: int = Field(0, ge=0, le=9999)
    is_active: bool = True


class ProductGroupUpdate(BaseModel):
    name: Str100 | None = None
    note: Str255 | None = None
    sort_order: int | None = Field(None, ge=0, le=9999)
    is_active: bool | None = None


class ProductGroupOut(ProductGroupCreate):
    id: int
    model_config = {"from_attributes": True}
