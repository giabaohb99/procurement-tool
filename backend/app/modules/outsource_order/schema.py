from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.production_codes import OutsourceOrderKind, OutsourceOrderSource, Priority
from app.modules.employee.field_limits import Str50, Str100, Str255, Str500

_QTY_MAX = Decimal("1e14")


class OutsourceOrderCreate(BaseModel):
    """Lập lệnh gia công. Từ đơn sản xuất: `production_order_line_id` + `qty` (≤ phần còn chưa lập lệnh). Lệnh *Khác*: không có
    đơn, phải ghi `product_code`, `company_id` và lý do ở `note`."""

    source: OutsourceOrderSource = OutsourceOrderSource.FROM_ORDER
    production_order_line_id: int = Field(0, ge=0)
    product_code: Str50 = ""
    company_id: int = Field(0, ge=0)
    supplier_id: int = Field(0, ge=0)
    supplier_warehouse_code: Str50 = ""
    qty: Decimal = Field(gt=0, lt=_QTY_MAX)
    qty_sample: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    due_date: date | None = None
    formula: Str100 = ""
    color: Str100 = ""
    kind: OutsourceOrderKind = OutsourceOrderKind.NORMAL
    priority: Priority = Priority.MEDIUM
    note: Str500 = ""


class OutsourceOrderUpdate(BaseModel):
    supplier_warehouse_code: Str50 | None = None
    qty: Decimal | None = Field(None, gt=0, lt=_QTY_MAX)
    due_date: date | None = None
    formula: Str100 | None = None
    color: Str100 | None = None
    kind: OutsourceOrderKind | None = None
    priority: Priority | None = None
    note: Str500 | None = None


class ProgressIn(BaseModel):
    supplier_confirmed_at: date | None = None
    expected_date: date | None = None
    progress_note: Str500 | None = None


class TransferLineIn(BaseModel):
    material_code: Str50
    qty: Decimal = Field(gt=0, lt=_QTY_MAX)


class TransferIn(BaseModel):
    """Lập phiếu chuyển vật tư sang kho NCC (nháp, qua TBP duyệt như mọi phiếu kho). Không gửi `lines` = chuyển hết phần còn."""

    from_warehouse_code: Str50
    approver_user_id: int = Field(0, ge=0)
    lines: list[TransferLineIn] | None = Field(None, max_length=200)


class OutsourceReceiptCreate(BaseModel):
    report_date: date
    qty: Decimal = Field(gt=0, lt=_QTY_MAX)
    lot_no: Str50 = ""
    mfg_date: date | None = None
    expiry_date: date | None = None
    note: Str500 = ""
    accept_over: bool = False        # SL vượt dung sai: KD đồng ý nhận dư


class CancelIn(BaseModel):
    reason: Str500
    supplier_accepted: bool = False   # đã gửi NCC: NCC có chấp nhận hủy không

    @field_validator("reason")
    @classmethod
    def _required(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Nhập lý do")
        return v.strip()


class PauseIn(BaseModel):
    paused: bool
    note: Str255 = ""
