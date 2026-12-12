"""Dữ liệu vào của màn thủ kho nhận hàng theo ĐMH (bao-CR-810). Trần độ dài khớp `String(n)` của bảng đích."""
from decimal import Decimal

from pydantic import BaseModel, Field

from app.modules.employee.field_limits import Str20, Str50, Str255
from app.modules.purchase_order.schema import DeliveryBase
from app.modules.stock.schema import DocDate, Factor, RefId

ReceiptQty = Field(gt=0, max_digits=18, decimal_places=3)


class ReceiptIn(BaseModel):
    """Một lần nhận. `delivery_id` trống là lần nhận ngoài kế hoạch (máy tạo lần giao nguồn 2)."""
    delivery_id: RefId | None = None
    po_item_id: RefId
    warehouse_code: Str50
    qty: Decimal = ReceiptQty                 # theo đơn vị ĐMH của lần giao
    receipt_date: DocDate | None = None       # trống là hôm nay; không ở tương lai
    qc_result: Str20 | None = None
    entry_factor: Factor | None = None        # bắt buộc khi đơn vị ĐMH khác đơn vị tồn: 1 thùng = ? cái


class ReasonIn(BaseModel):
    reason: Str255 = Field(min_length=1)


class DeliveryPatch(BaseModel):
    """Sửa lần giao ở màn thủ kho: kết quả kiểm; kho chưa bật sổ thì cả số nhận, ngày nhận (kèm `base`, mục 7.3)."""
    qc_result: Str20 | None = None
    received_qty: float | None = Field(None, ge=0, le=1e15)
    received_date: DocDate | None = None      # không ở tương lai (kiểm ở service, như ghi lần nhận)
    base: DeliveryBase | None = None
