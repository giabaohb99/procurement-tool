from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, field_validator

from app.core.code_format import NewCode, NewCodeOrAuto
from app.core.required_name import required_name
from app.modules.employee.field_limits import Str20, Str25, Str30, Str50, Str100, Str255, Str500

#  duoc-CR-829: tên đơn vị / phân loại không được trống (strip + min 1), cùng luật với thương hiệu hàng hóa.
UnitName = required_name("Tên đơn vị tính", 100)
ItemGroupName = required_name("Tên phân loại", 100)

#  bao-CR-810: id trỏ bảng khác, trong BIGINT (gửi số quá lớn trước đây ra lỗi 500).
RefId = Annotated[int, Field(ge=1, le=2**63 - 1)]


# ---- Warehouse ----
class WarehouseCreate(BaseModel):
    #  bao-CR-810: mã MỚI chỉ chữ và số viết liền (`core/code_format.py`); kho không tự sinh mã nên bỏ trống cũng chặn.
    code: NewCode = Field("", validate_default=True)
    name: Str255
    address: str = ""
    is_active: bool = True
    #  bao-CR-810: mười cột của phần Kho cho Sản xuất; luật kiểm ở `warehouse_rules.py`.
    warehouse_type: int = Field(0, ge=0, le=32767)
    company_id: RefId | None = None
    supplier_id: RefId | None = None
    misa_code: Str50 = ""
    contact_name: Str100 = ""
    contact_phone: Str30 = ""
    note: Str500 = ""
    #  bao-CR-810 (tệp 04 mục 3): mã liên kết (nhiều mã cách nhau dấu phẩy).
    alias: Str255 = ""
    #  bao-CR-810 phần A (plan bản 0.4 mục 6, 7.5): `parent_id`, `is_group`, `is_defect`, `uses_stock_ledger` KHÔNG còn ghi qua
    #  đường này (gửi lên thì bỏ qua). Cấp, cha, loại kho con ghi qua `/api/stock/sites`, `/api/stock/subs`; bật sổ ở script
    #  chuyển dữ liệu. Bốn cột vẫn đọc ra ở `WarehouseOut` cho mã cũ.


class WarehouseUpdate(BaseModel):
    name: Str255 | None = None
    address: str | None = None
    is_active: bool | None = None
    warehouse_type: int | None = Field(None, ge=0, le=32767)
    company_id: RefId | None = None
    supplier_id: RefId | None = None
    misa_code: Str50 | None = None
    contact_name: Str100 | None = None
    contact_phone: Str30 | None = None
    note: Str500 | None = None
    alias: Str255 | None = None


class WarehouseOut(WarehouseCreate):
    id: int
    code: str = ""   # bản đọc ra không áp luật mã mới: mã CŨ có gạch vẫn hiện được
    #  bao-CR-810 phần A (mô hình ba cấp): chỉ đọc ở đây; ghi qua `/api/stock/sites`, `/api/stock/subs`.
    parent_id: int | None = None
    is_group: bool = False
    uses_stock_ledger: bool = False
    is_defect: bool = False
    level: int = 2
    sub_kind: int = 0
    ward: str = ""
    province: str = ""
    contact_email: str = ""
    receiving_hours: str = ""
    sort_order: int = 0
    model_config = {"from_attributes": True}


# ---- Unit ----
class UnitCreate(BaseModel):
    #  bao-CR-810: mã MỚI chỉ chữ và số viết liền; bỏ trống thì `make_crud_router` tự sinh mã theo tiền tố.
    code: NewCodeOrAuto = ""
    name: UnitName
    is_active: bool = True
    # duoc-CR-809 (P1). `category` thuộc `UnitCategory`; `factor_to_base` có trần để khỏi MySQL 1264 thành 500.
    category: int = Field(0, ge=0, le=6)
    symbol: Str25 = ""
    factor_to_base: Decimal | None = Field(None, gt=0, le=10**13, max_digits=24, decimal_places=10)
    is_base: bool = False
    must_be_whole: bool = False


class UnitUpdate(BaseModel):
    name: UnitName | None = None
    is_active: bool | None = None
    category: int | None = Field(None, ge=0, le=6)
    symbol: Str25 | None = None
    factor_to_base: Decimal | None = Field(None, gt=0, le=10**13, max_digits=24, decimal_places=10)
    is_base: bool | None = None
    must_be_whole: bool | None = None

    @field_validator("category", "symbol", "is_base", "must_be_whole")
    @classmethod
    def _not_null_when_sent(cls, v):
        # Cột NOT NULL: gửi `null` tường minh là lỗi 422, không để xuống MySQL thành 500.
        if v is None:
            raise ValueError("Không được để trống")
        return v


class UnitOut(UnitCreate):
    id: int
    code: str = ""   # bản đọc ra không áp luật mã mới: mã CŨ có gạch vẫn hiện được
    name: str = ""   # duoc-CR-829: đọc ra không áp luật tên
    model_config = {"from_attributes": True}


# ---- ItemGroup ----
class ItemGroupCreate(BaseModel):
    #  bao-CR-810: mã MỚI chỉ chữ và số viết liền; bỏ trống thì `make_crud_router` tự sinh mã theo tiền tố.
    code: NewCodeOrAuto = ""
    name: ItemGroupName
    std_days: Str20 = ""
    std_days_unavail: Str20 = ""
    note: str = ""
    apply_date: Str20 = ""
    is_active: bool = True


class ItemGroupUpdate(BaseModel):
    std_days: Str20 | None = None
    std_days_unavail: Str20 | None = None
    note: str | None = None
    apply_date: Str20 | None = None
    is_active: bool | None = None


class ItemGroupOut(ItemGroupCreate):
    id: int
    code: str = ""   # bản đọc ra không áp luật mã mới: mã CŨ có gạch vẫn hiện được
    name: str = ""   # duoc-CR-829: đọc ra không áp luật tên
    model_config = {"from_attributes": True}


# ---- Brand ----
class BrandCreate(BaseModel):
    #  bao-CR-810: mã MỚI chỉ chữ và số viết liền; bỏ trống thì `make_crud_router` tự sinh mã theo tiền tố.
    code: NewCodeOrAuto = ""
    department: Str255 = ""
    manager_id: int | None = 0
    is_active: bool = True


class BrandUpdate(BaseModel):
    department: Str255 | None = None
    manager_id: int | None = None
    is_active: bool | None = None


class BrandBase(BaseModel):
    department: Str255 | None = ""
    manager_id: int | None = 0
    is_active: bool | None = True


class BrandOut(BrandBase):
    id: int
    code: str
    manager_name: str | None = None
    created_at: datetime | None = None
    model_config = {"from_attributes": True}
