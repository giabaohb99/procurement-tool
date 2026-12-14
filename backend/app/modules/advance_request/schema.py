from pydantic import BaseModel, Field

from app.modules.employee.field_limits import Str10, Str50, Str255, Str355, Str1000

# Trần số dòng một phiếu và trần tiền một dòng — chặn tải rác, không phải luật nghiệp vụ.
MAX_LINES = 100
MAX_AMOUNT = 999_999_999_999


class AdvanceLineIn(BaseModel):
    """Một khoản chi phí tạm ứng. `po_item_id = 0` = chi cho cả đơn."""

    po_item_id: int = 0
    description: Str355 = ""
    amount: float = Field(0, ge=0, le=MAX_AMOUNT)
    note: Str355 = ""


class AdvanceRequestCreate(BaseModel):
    po_id: int
    request_date: Str10 = ""
    content: Str1000 = ""
    payment_method: int = 1          # AdvancePaymentMethod: 1 Tiền mặt, 2 Chuyển khoản
    bank_account_name: Str255 = ""
    bank_account_no: Str50 = ""
    bank_name: Str255 = ""
    note: Str1000 = ""
    lines: list[AdvanceLineIn] = Field(default_factory=list, max_length=MAX_LINES)


class AdvanceRequestUpdate(BaseModel):
    request_date: Str10 | None = None
    content: Str1000 | None = None
    payment_method: int | None = None
    bank_account_name: Str255 | None = None
    bank_account_no: Str50 | None = None
    bank_name: Str255 | None = None
    note: Str1000 | None = None
    lines: list[AdvanceLineIn] | None = Field(default=None, max_length=MAX_LINES)


class ReasonIn(BaseModel):
    reason: Str1000 = ""


class AdvanceOffsetIn(BaseModel):
    """Phần cấn trừ một phiếu tạm ứng vào phiếu đề nghị thanh toán."""

    advance_id: int
    amount: float = Field(0, ge=0, le=MAX_AMOUNT)


class SettlementIn(BaseModel):
    offsets: list[AdvanceOffsetIn] = Field(default_factory=list, max_length=MAX_LINES)
