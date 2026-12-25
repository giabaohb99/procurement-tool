"""Dữ liệu vào của màn thủ kho nhận hàng theo ĐMH (bao-CR-810). Trần độ dài khớp `String(n)` của bảng đích."""
from decimal import Decimal

from pydantic import BaseModel, Field, PrivateAttr, model_validator

from app.core.product_codes import StockCondition
from app.modules.employee.field_limits import Str20, Str50, Str255
from app.modules.purchase_order.schema import DeliveryBase
from app.modules.stock.schema import DocDate, Factor, RefId, SerialList

ReceiptQty = Field(gt=0, max_digits=18, decimal_places=3)
#  Một lần nhận nhiều nhất chừng này lô (thiết kế 08 mục 7.3).
MAX_RECEIPT_LOTS = 50


class PackIn(BaseModel):
    """Nhập theo quy cách (hợp đồng API quy đổi đợt 2 mục 2): đếm 10 Thùng, 1 Thùng = 24 Chai, vào kho 238 Chai. Vắng `entry_unit_id`
    là nhập thẳng như đợt 1. `entry_factor` null là không quy cách (gõ tổng vào `stock_qty`)."""
    entry_unit_id: RefId | None = None
    entry_qty: Decimal | None = Field(None, gt=0, max_digits=18, decimal_places=3)
    stock_qty: Decimal | None = Field(None, gt=0, max_digits=18, decimal_places=3)
    qty_overridden: bool = False

    @model_validator(mode="after")
    def _check_pack(self):
        if self.entry_unit_id is None:
            if self.stock_qty is not None or self.qty_overridden or self.entry_qty is not None:
                raise ValueError("Số kiện, số vào kho chỉ gửi khi nhập theo quy cách (entry_unit_id)")
        elif self.entry_qty is None:
            raise ValueError("Nhập theo quy cách phải có số kiện (entry_qty)")
        if self.qty_overridden and self.stock_qty is None:
            raise ValueError("Sửa tay số vào kho phải gửi stock_qty")
        return self


class ReceiptLotIn(BaseModel):
    """Một lô của lần nhận (08 mục 5). Số theo đơn vị ĐMH; nhập theo quy cách thì theo đơn vị tồn (N15). Số lô trống là phần không lô; ngày chỉ lưu khi có số lô."""
    lot_no: Str50 = ""
    mfg_date: DocDate | None = None
    exp_date: DocDate | None = None
    qty: Decimal = ReceiptQty
    serial_nos: SerialList | None = None      # seri của lô này (hợp đồng seri mục 2)
    #  Chỉ máy đặt (sửa số nhận): id lô của dòng cũ, dùng thẳng, không tìm lại theo số lô + NCC (rà mã cụm A, B, R4).
    _lot_id: int | None = PrivateAttr(default=None)


class ReceiptIn(PackIn):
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
    #  Quy cách: 1 đơn vị đếm (`entry_unit_id`, vắng là đơn vị ĐMH) = ? đơn vị tồn. Nhập thẳng mà đơn vị ĐMH khác đơn vị tồn thì
    #  bắt buộc (kiểu đợt 1); nhập theo quy cách thì null là không quy cách.
    entry_factor: Factor | None = None
    #  Tùy chọn: chia lần nhận theo lô; tổng không vượt `qty`, phần còn lại là một dòng không lô (08 mục 5).
    lots: list[ReceiptLotIn] | None = Field(None, max_length=MAX_RECEIPT_LOTS)
    #  Seri của phần không lô (hợp đồng seri mục 2); seri của từng lô ở `lots[].serial_nos`. Tùy chọn, không bắt khớp số lượng.
    serial_nos: SerialList | None = None


class ReasonIn(BaseModel):
    reason: Str255 = Field(min_length=1)


class DeltaPackIn(BaseModel):
    """*Chọn quy cách* trên dòng chờ thiếu quy cách: 1 đơn vị ĐMH = `entry_factor` đơn vị tồn."""
    entry_factor: Factor


class FillIn(BaseModel):
    """*Ghi vào sổ kho*: số theo đơn vị ĐMH, không vượt phần đang lệch (kiểm ở service)."""
    qty: Decimal = ReceiptQty


class CorrectLotIn(BaseModel):
    """Số mới của một dòng (một lô) của phiếu nhận nhiều lô, theo đơn vị ĐMH; 0 là bỏ dòng đó."""
    line_id: RefId
    qty: Decimal = Field(ge=0, max_digits=18, decimal_places=3)


class CorrectIn(PackIn):
    """Sửa số nhận của một lần nhận: số mới theo đơn vị ĐMH và lý do (bắt buộc, vào nhật ký lần giao). Phiếu nhiều lô gửi `lots`
    (số từng dòng; dòng không gửi giữ nguyên), không gửi `qty`. Cùng bộ trường quy cách với ghi lần nhận (hợp đồng mục 3): gửi
    `entry_unit_id` là ghi lại theo quy cách, gửi hẳn null là bỏ quy cách, không gửi là giữ cách của phiếu cũ; `lots[].qty` của phiếu
    theo quy cách tính theo đơn vị tồn."""
    qty: Decimal | None = Field(None, gt=0, max_digits=18, decimal_places=3)
    entry_factor: Factor | None = None
    reason: Str255 = Field(min_length=1)
    lots: list[CorrectLotIn] | None = Field(None, max_length=MAX_RECEIPT_LOTS)


class DeliveryPatch(BaseModel):
    """Sửa lần giao ở màn thủ kho: kết quả kiểm; kho chưa bật sổ thì cả số nhận, ngày nhận (kèm `base`, mục 7.3)."""
    qc_result: Str20 | None = None
    received_qty: float | None = Field(None, ge=0, le=1e15)
    received_date: DocDate | None = None      # không ở tương lai (kiểm ở service, như ghi lần nhận)
    base: DeliveryBase | None = None
