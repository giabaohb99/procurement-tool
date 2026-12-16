from datetime import datetime

from pydantic import BaseModel, Field

from app.core.code_format import NewCode
from app.core.required_name import required_name
from app.core.product_codes import ItemRole, ProductBizStatus, ProductDesignStatus, ProductLegalStatus
from app.modules.employee.field_limits import Str25, Str50, Str100, Str255, Str500


class ProductBase(BaseModel):
    code: Str50
    name: Str255
    invoice_name: Str255 = ""
    legal_name: Str255 = ""
    item_group: Str100 = ""
    unit: Str100 = ""
    hh_code: Str50 = ""
    hh_name: Str255 = ""
    specs: Str255 = ""
    is_active: bool = True


class ProductCreate(ProductBase):
    # duoc-CR-809 (P1). KHÔNG có `legal_name_id` (P3), `search_text`, ba trạng thái (đi qua đường đổi trạng thái).
    item_role: ItemRole | None = None
    item_group_id: int | None = None
    stock_unit_id: int | None = None
    brand_id: int | None = None
    trade_name: Str255 | None = None
    tax_code: Str50 | None = None
    is_stock_item: bool | None = None
    track_lot: bool | None = None
    shelf_life_days: int | None = Field(None, ge=0, le=36500)
    design_note: Str500 | None = None


class ProductUpdate(BaseModel):
    name: Str255 | None = None
    invoice_name: Str255 | None = None
    legal_name: Str255 | None = None
    item_group: Str100 | None = None
    unit: Str100 | None = None
    hh_code: Str50 | None = None
    hh_name: Str255 | None = None
    specs: Str255 | None = None
    is_active: bool | None = None
    item_role: ItemRole | None = None
    item_group_id: int | None = None
    stock_unit_id: int | None = None
    brand_id: int | None = None
    trade_name: Str255 | None = None
    tax_code: Str50 | None = None
    is_stock_item: bool | None = None
    track_lot: bool | None = None
    shelf_life_days: int | None = Field(None, ge=0, le=36500)
    design_note: Str500 | None = None


class ProductOut(ProductBase):
    id: int
    updated_at: datetime | None = None   # bao-CR-294 — cột "Ngày cập nhật" ở màn danh sách
    # duoc-CR-809 (P1): chỉ THÊM trường, không bỏ trường cũ. Không trả `search_text`.
    item_role: int = 0
    item_group_id: int | None = None
    stock_unit_id: int | None = None
    brand_id: int | None = None
    legal_name_id: int | None = None   # chỉ đọc ở P1
    trade_name: str = ""
    tax_code: str = ""
    biz_status: int = 1
    design_status: int = 0
    legal_status: int = 0
    is_stock_item: bool = True
    track_lot: bool = False
    shelf_life_days: int | None = None
    design_note: str = ""
    item_role_label: str = ""
    biz_status_label: str = ""
    design_status_label: str = ""
    legal_status_label: str = ""
    model_config = {"from_attributes": True}


BrandName = required_name("Tên thương hiệu", 100)   # duoc-CR-829: strip + không rỗng (L21)


class ProductBrandCreate(BaseModel):
    code: NewCode     # bao-CR-810: mã MỚI chỉ chữ và số viết liền (`core/code_format.py`)
    name: BrandName
    order_dept_code: Str25 = ""
    is_active: bool = True


class ProductBrandUpdate(BaseModel):
    name: BrandName | None = None
    order_dept_code: Str25 | None = None
    is_active: bool | None = None


class ProductBrandOut(ProductBrandCreate):
    id: int
    code: str = ""   # bản đọc ra không áp luật mã mới: mã CŨ có gạch vẫn hiện được
    name: str = ""   # duoc-CR-829: đọc ra không áp luật tên, dòng cũ tên trống vẫn hiện được
    model_config = {"from_attributes": True}


class ProductStatusChange(BaseModel):
    """Thân của `POST /api/products/{id}/status` (duoc-CR-809): chỉ đổi những trạng thái được gửi; ghi chú bắt buộc khi chuyển xấu hơn."""

    biz_status: ProductBizStatus | None = None
    design_status: ProductDesignStatus | None = None
    legal_status: ProductLegalStatus | None = None
    note: Str500 = ""
