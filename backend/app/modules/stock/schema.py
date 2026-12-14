"""Dữ liệu vào của phiếu kho (bao-CR-810). Mọi cột chữ có trần độ dài khớp `String(n)` ở `model.py`.

Phiếu nháp nhận gần như mọi thứ (luật 1: xác nhận mới kiểm đủ); ở đây chỉ chặn kiểu dữ liệu, độ dài và trần số dòng.
"""
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field

from app.modules.employee.field_limits import Str30, Str50, Str100, Str255, Str500

#  Một phiếu nhiều nhất chừng này dòng (`line_no` là SMALLINT; phiếu tồn ban đầu của một kho lớn cỡ vài trăm dòng).
MAX_DOC_LINES = 2000

Qty = Annotated[Decimal, Field(max_digits=18, decimal_places=3)]
UnitCost = Annotated[Decimal, Field(max_digits=18, decimal_places=4, ge=0)]
Money = Annotated[Decimal, Field(max_digits=18, decimal_places=2)]
Factor = Annotated[Decimal, Field(max_digits=18, decimal_places=6, gt=0)]
VatRate = Annotated[Decimal, Field(max_digits=5, decimal_places=2, ge=0, le=100)]
DocDate = Annotated[date, Field(ge=date(2000, 1, 1), le=date(2100, 12, 31))]
#  id trỏ bảng khác: số dương trong BIGINT (gửi 2**63 trước đây ra lỗi 500 vì tràn số).
RefId = Annotated[int, Field(ge=1, le=2**63 - 1)]
ZeroId = Annotated[int, Field(ge=0, le=2**63 - 1)]


class StockDocLineIn(BaseModel):
    id: RefId | None = None                 # có id là sửa dòng đang có; trống là dòng mới
    product_id: RefId
    brand_id: RefId | None = None
    condition: int = Field(1, ge=1, le=4)
    lot_id: RefId | None = None
    owner_type: int = Field(1, ge=1, le=3)
    owner_id: ZeroId = 0
    to_brand_id: RefId | None = None
    to_condition: int | None = Field(None, ge=1, le=4)
    to_lot_id: RefId | None = None
    qty: Qty = Decimal("0")
    pack_qty: Qty | None = None
    pack_size: int | None = Field(None, ge=0, le=1_000_000)
    unit_cost: UnitCost | None = None
    amount: Money | None = None           # chỉ dòng điều chỉnh giá trị do người lập nhập; dòng khác hệ thống tính
    sale_price: UnitCost | None = None
    source_line_id: ZeroId = 0
    qty_requested: Qty | None = None
    entry_unit_id: RefId | None = None
    entry_qty: Qty | None = None
    entry_factor: Factor = Decimal("1")
    entry_unit_cost: Annotated[Decimal, Field(max_digits=18, decimal_places=2, ge=0)] | None = None   # giá một đơn vị giao dịch; không lưu, chỉ để tính `unit_cost`
    vat_rate: VatRate | None = None
    sale_amount: Money | None = None
    expense_amount: Money | None = None
    ref_line_id: RefId | None = None
    aged_from: DocDate | None = None
    #  Kiểm kê bản nhẹ, chỉ phiếu điều chỉnh: số đếm (không âm); máy tự tính `qty = số đếm - tồn sổ`. `is_count_line` giữ
    #  dòng là dòng đếm khi chưa có số đếm (dòng lấy từ tồn sổ); bỏ trống thì dòng đang có giữ nguyên loại của nó.
    counted_qty: Annotated[Decimal, Field(max_digits=18, decimal_places=3, ge=0)] | None = None
    is_count_line: bool | None = None
    note: Str255 = ""


class _StockDocText(BaseModel):
    source_code: Str50 = ""
    invoice_no: Str255 = ""
    ext_order_code: Str50 = ""
    sales_order_code: Str50 = ""
    cost_note: Str255 = ""
    extra_cost_note: Str255 = ""
    driver_name: Str100 = ""
    vehicle_no: Str30 = ""
    note: Str500 = ""
    print_note: Str500 = ""
    receiver_name: Str100 = ""
    deliverer_name: Str100 = ""
    delivery_address: Str255 = ""


class StockDocCreate(_StockDocText):
    doc_type: int = Field(ge=1, le=4)
    company_id: RefId                       # phải chọn công ty ngay lúc tạo (quy ước 1, mục 16 của thiết kế)
    warehouse_id: RefId
    doc_date: DocDate | None = None       # trống là hôm nay
    reason_id: RefId | None = None
    to_warehouse_id: RefId | None = None
    partner_id: RefId | None = None
    source_type: int = Field(0, ge=0, le=7)
    source_id: ZeroId = 0
    extra_cost: Annotated[Decimal, Field(max_digits=18, decimal_places=2, ge=0)] = Decimal("0")
    extra_cost_in_stock: bool = True
    requested_by: RefId | None = None
    counter_company_id: RefId | None = None
    dest_warehouse_id: RefId | None = None
    lines: list[StockDocLineIn] = Field(default_factory=list, max_length=MAX_DOC_LINES)


class StockDocUpdate(BaseModel):
    """Chỉ ghi các ô gửi lên. `lines` gửi lên là THAY cả bộ dòng (dòng có id thì sửa, thiếu id thì thêm, vắng mặt thì xóa)."""

    company_id: RefId | None = None
    warehouse_id: RefId | None = None
    doc_date: DocDate | None = None
    reason_id: RefId | None = None
    to_warehouse_id: RefId | None = None
    partner_id: RefId | None = None
    source_type: int | None = Field(None, ge=0, le=7)
    source_id: ZeroId | None = None
    source_code: Str50 | None = None
    invoice_no: Str255 | None = None
    ext_order_code: Str50 | None = None
    sales_order_code: Str50 | None = None
    cost_note: Str255 | None = None
    extra_cost: Annotated[Decimal, Field(max_digits=18, decimal_places=2, ge=0)] | None = None
    extra_cost_in_stock: bool | None = None
    extra_cost_note: Str255 | None = None
    driver_name: Str100 | None = None
    vehicle_no: Str30 | None = None
    requested_by: RefId | None = None
    note: Str500 | None = None
    print_note: Str500 | None = None
    counter_company_id: RefId | None = None
    dest_warehouse_id: RefId | None = None
    receiver_name: Str100 | None = None
    deliverer_name: Str100 | None = None
    delivery_address: Str255 | None = None
    lines: list[StockDocLineIn] | None = Field(None, max_length=MAX_DOC_LINES)


class InternalMoveLineIn(BaseModel):
    product_id: RefId
    brand_id: RefId | None = None
    condition: int = Field(1, ge=1, le=4)   # tình trạng của dòng tồn ở kho con đi (máy ghi lại theo loại kho con nếu có)
    lot_id: RefId | None = None
    owner_type: int = Field(1, ge=1, le=3)
    owner_id: ZeroId = 0
    qty: Annotated[Decimal, Field(max_digits=18, decimal_places=3, gt=0)]


class InternalMoveIn(BaseModel):
    """Ghi nhận nội bộ (05-man-hinh D15): chuyển giữa hai kho con cùng kho vật lý, máy lập và xác nhận ngay."""

    company_id: RefId
    from_sub_id: RefId
    to_sub_id: RefId
    doc_date: DocDate | None = None       # trống là hôm nay
    note: Str500 = ""
    lines: list[InternalMoveLineIn] = Field(min_length=1, max_length=MAX_DOC_LINES)


class StockDocConfirm(BaseModel):
    acknowledged: bool = False            # đã đọc cảnh báo; thiếu cờ mà có cảnh báo thì chưa xác nhận


class StockDocCancel(BaseModel):
    reason: Str255                        # bắt buộc ghi lý do hủy
    use_original_date: bool = False       # phiếu hủy lấy ngày của phiếu gốc (kỳ còn mở); mặc định lấy ngày hủy


class NewDeliveryIn(BaseModel):
    """*Lần nhận mới* từ ô chọn *Theo ĐMH* của phiếu kho (bao-CR-810): kho của phiếu."""
    warehouse_id: RefId
