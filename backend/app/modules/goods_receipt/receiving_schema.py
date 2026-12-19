"""Dữ liệu vào của màn thủ kho nhận hàng theo ĐMH (bao-CR-810). Trần độ dài khớp `String(n)` của bảng đích."""
from decimal import Decimal

from pydantic import BaseModel, Field

from app.core.product_codes import StockCondition
from app.modules.employee.field_limits import Str20, Str50, Str255
from app.modules.purchase_order.schema import DeliveryBase
from app.modules.stock.schema import DocDate, Factor, RefId

ReceiptQty = Field(gt=0, max_digits=18, decimal_places=3)


class ReceiptIn(BaseModel):
    """Một lần nhận. `delivery_id` trống là lần nhận ngoài kế hoạch (máy tạo lần giao nguồn 2)."""
    delivery_id: RefId | None = None
    po_item_id: RefId
    warehouse_code: Str50                     # mã kho VẬT LÝ (máy xếp kho con); mã kho con như cũ vẫn nhận
    #  Tình trạng hàng nhận (`StockCondition`: 1 Bình thường, 4 Chờ kiểm, 2 Lỗi), thay nút *Nhận vào kho lỗi* (plan 261216 mục 7
    #  điểm 5). Trống là Bình thường; với mã kho con cũ, trống là giữ đúng kho con đã chọn.
    condition: StockCondition | None = None
    qty: Decimal = ReceiptQty                 # theo đơn vị ĐMH của lần giao
    receipt_date: DocDate | None = None       # trống là hôm nay; không ở tương lai
    qc_result: Str20 | None = None
    entry_factor: Factor | None = None        # bắt buộc khi đơn vị ĐMH khác đơn vị tồn: 1 thùng = ? cái


class ReasonIn(BaseModel):
    reason: Str255 = Field(min_length=1)


class FillIn(BaseModel):
    """*Ghi vào sổ kho*: số theo đơn vị ĐMH, không vượt phần đang lệch (kiểm ở service)."""
    qty: Decimal = ReceiptQty


class CorrectIn(BaseModel):
    """Sửa số nhận của một lần nhận: số mới theo đơn vị ĐMH và lý do (bắt buộc, vào nhật ký lần giao)."""
    qty: Decimal = ReceiptQty
    reason: Str255 = Field(min_length=1)


class DeliveryPatch(BaseModel):
    """Sửa lần giao ở màn thủ kho: kết quả kiểm; kho chưa bật sổ thì cả số nhận, ngày nhận (kèm `base`, mục 7.3)."""
    qc_result: Str20 | None = None
    received_qty: float | None = Field(None, ge=0, le=1e15)
    received_date: DocDate | None = None      # không ở tương lai (kiểm ở service, như ghi lần nhận)
    base: DeliveryBase | None = None
