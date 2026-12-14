from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.modules.employee.field_limits import Str30, Str50, Str500

_QTY_MAX = Decimal("1e14")


class FinishedLotCreate(BaseModel):
    """Khai lô cho hàng tồn. `from_unassigned` = gắn số lô cho hàng đang có trong sổ; False = nhập thêm tồn đầu."""

    company_id: int = Field(0, ge=0)
    product_code: Str50
    warehouse_code: Str50
    lot_no: Str50
    qty: Decimal = Field(gt=0, lt=_QTY_MAX)
    mfg_date: date | None = None
    expiry_date: date | None = None
    producer_supplier_id: int = Field(0, ge=0)
    outsource_order_code: Str30 = ""
    production_order_code: Str30 = ""
    note: Str500 = ""
    from_unassigned: bool = False

    @field_validator("product_code", "warehouse_code", "lot_no")
    @classmethod
    def _required(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Nhập đủ mã hàng, kho và số lô")
        return v.strip()


class FinishedLotUpdate(BaseModel):
    lot_no: Str50 | None = None
    mfg_date: date | None = None
    expiry_date: date | None = None
    note: Str500 | None = None


class StockPlanAllocationIn(BaseModel):
    """Lấy `qty` của một lô ở một kho cho một dòng đơn hàng; `to_warehouse_code` rỗng = giao thẳng từ kho đó."""

    sales_order_line_id: int = Field(gt=0)
    lot_id: int = Field(0, ge=0)
    warehouse_code: Str50
    to_warehouse_code: Str50 = ""
    qty: Decimal = Field(gt=0, lt=_QTY_MAX)


class StockPlanApproveIn(BaseModel):
    note: Str500 = ""
    allocations: list[StockPlanAllocationIn] = Field(default_factory=list, max_length=300)


class StockPlanReasonIn(BaseModel):
    reason: Str500

    @field_validator("reason")
    @classmethod
    def _required(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Nhập lý do trả lại")
        return v.strip()
