from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.stock_codes import StockBucket, StockDirection, StockTxnGroup
from app.modules.employee.field_limits import Str30, Str50, Str100, Str255, Str500

MAX_LINES = 500
_QTY_MAX = Decimal("1e14")


# ---- Loại giao dịch kho ----
class StockTxnTypeCreate(BaseModel):
    code: Str30
    name: Str100
    direction: StockDirection = StockDirection.IN
    bucket: StockBucket = StockBucket.ACTUAL
    txn_group: StockTxnGroup = StockTxnGroup.RECEIPT
    is_transfer: bool = False
    is_opening: bool = False
    is_loss: bool = False
    is_company_transfer: bool = False
    item_scope: Str50 = ""
    description: Str255 = ""
    source: Str100 = ""
    sort_order: int = Field(0, ge=0, le=10000)
    is_active: bool = True

    @field_validator("code", "name")
    @classmethod
    def _required(cls, v: str) -> str:
        v = (v or "").strip()
        if not v:
            raise ValueError("Không được để trống")
        return v


class StockTxnTypeUpdate(BaseModel):
    """Sửa loại giao dịch. Không đổi mã, chiều, nhóm tồn: dòng sổ đã ghi theo loại này sẽ đọc sai nghĩa."""

    name: Str100 | None = None
    txn_group: StockTxnGroup | None = None
    is_loss: bool | None = None
    item_scope: Str50 | None = None
    description: Str255 | None = None
    source: Str100 | None = None
    sort_order: int | None = Field(None, ge=0, le=10000)
    is_active: bool | None = None


class StockTxnTypeOut(BaseModel):
    id: int
    code: str
    name: str
    direction: int
    bucket: int
    txn_group: int
    is_transfer: bool
    is_opening: bool
    is_loss: bool
    is_company_transfer: bool = False
    item_scope: str
    description: str
    source: str
    sort_order: int
    is_active: bool
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


# ---- Phiếu kho ----
class StockDocLineIn(BaseModel):
    product_code: Str50
    qty: Decimal = Field(gt=0)
    unit_price: Decimal = Field(Decimal(0), ge=0)
    note: Str255 = ""

    @field_validator("qty", "unit_price")
    @classmethod
    def _cap(cls, v: Decimal) -> Decimal:
        if abs(v) >= _QTY_MAX:
            raise ValueError("Số quá lớn")
        return v

    @field_validator("product_code")
    @classmethod
    def _code(cls, v: str) -> str:
        v = (v or "").strip()
        if not v:
            raise ValueError("Thiếu mã hàng")
        return v


class StockDocCreate(BaseModel):
    """Lập phiếu nháp. Người lập, bộ phận, chức vụ do máy chụp từ tài khoản (không nhận từ người gửi). `company_id` = công ty sở
    hữu (để 0 thì lấy công ty của hồ sơ người lập); `head_of_dept_id` = trưởng bộ phận / người liên hệ (để 0 thì lấy trưởng phòng
    của bộ phận); `approver_user_id` = người duyệt chọn trong danh sách người có quyền duyệt phiếu kho. `counter_company_id` chỉ
    dùng cho phiếu chuyển công ty (công ty chuyển đi)."""

    doc_date: date
    txn_type_id: int = Field(gt=0)
    company_id: int = Field(0, ge=0)
    counter_company_id: int = Field(0, ge=0)
    head_of_dept_id: int = Field(0, ge=0)
    approver_user_id: int = Field(0, ge=0)
    from_warehouse_code: Str50 = ""
    to_warehouse_code: Str50 = ""
    brand_code: Str50 = ""
    reason: Str500 = ""
    receiver: Str255 = ""
    price_note: Str500 = ""
    lines: list[StockDocLineIn] = Field(default_factory=list, max_length=MAX_LINES)

    @field_validator("doc_date")
    @classmethod
    def _date(cls, v: date) -> date:
        if not (2000 <= v.year <= 2100):
            raise ValueError("Ngày phiếu ngoài khoảng 2000–2100")
        return v


class StockDocUpdate(BaseModel):
    """Sửa phiếu nháp. Gửi `lines` là THAY cả bộ dòng."""

    doc_date: date | None = None
    company_id: int | None = Field(None, ge=0)
    counter_company_id: int | None = Field(None, ge=0)
    head_of_dept_id: int | None = Field(None, ge=0)
    approver_user_id: int | None = Field(None, ge=0)
    from_warehouse_code: Str50 | None = None
    to_warehouse_code: Str50 | None = None
    brand_code: Str50 | None = None
    reason: Str500 | None = None
    receiver: Str255 | None = None
    price_note: Str500 | None = None
    lines: list[StockDocLineIn] | None = Field(None, max_length=MAX_LINES)

    @field_validator("doc_date")
    @classmethod
    def _date(cls, v: date | None) -> date | None:
        if v is not None and not (2000 <= v.year <= 2100):
            raise ValueError("Ngày phiếu ngoài khoảng 2000–2100")
        return v


class CancelIn(BaseModel):
    reason: Str500 = ""


class ReasonIn(BaseModel):
    """Lý do bắt buộc (trả lại, từ chối)."""

    reason: Str500

    @field_validator("reason")
    @classmethod
    def _required(cls, v: str) -> str:
        v = (v or "").strip()
        if not v:
            raise ValueError("Phải ghi lý do")
        return v


class CompanyTransferIn(BaseModel):
    """Lập phiếu chuyển công ty từ gợi ý thiếu tồn của một phiếu xuất: chuyển từ `source_company_id` sang công ty của phiếu."""

    source_company_id: int = Field(gt=0)
