from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.production_codes import PaymentTerm, SalesOrderType
from app.core.stock_codes import StockChoice
from app.modules.employee.field_limits import Str10, Str25, Str30, Str50, Str100, Str255, Str500, Str1000

MAX_LINES = 300
_QTY_MAX = Decimal("1e14")
_MONEY_MAX = Decimal("1e15")


class SalesOrderLineIn(BaseModel):
    #  Có id = sửa tại chỗ dòng đang có (giữ các lần sản xuất đã ghi của dòng); không id = dòng mới.
    id: int | None = Field(None, gt=0)
    product_code: Str50
    description: Str500 = ""
    spec: Str255 = ""
    unit: Str25 = ""
    warehouse_code: Str50 = ""
    qty: Decimal = Field(gt=0, lt=_QTY_MAX)
    unit_price: Decimal = Field(Decimal(0), ge=0, lt=_MONEY_MAX)
    discount_pct: Decimal = Field(Decimal(0), ge=0, le=100)
    vat_pct: Decimal = Field(Decimal(0), ge=0, lt=100)
    #  Trường của sổ đặt hàng KD theo từng mã hàng (10/12/2026).
    line_code: Str30 = ""
    formula_line: Str255 = ""
    btp_color: Str100 = ""
    proposed_supplier_id: int = Field(0, ge=0)
    sample_note: Str255 = ""
    other_requirements: Str1000 = ""
    customer_materials: Str500 = ""
    extra_packaging: Str500 = ""
    expected_collect_date: date | None = None
    sellout_date: date | None = None
    stock_qty: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    stock_sellout_date: date | None = None
    #  Dùng tồn kho thành phẩm hay không (14/12/2026); phần còn lại của SL đặt mới đi sản xuất.
    stock_choice: StockChoice = StockChoice.UNDECIDED
    stock_use_qty: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)

    @field_validator("product_code")
    @classmethod
    def _code_required(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Chọn mã hàng hóa")
        return v.strip()


class SalesOrderCreate(BaseModel):
    order_date: date
    order_type: SalesOrderType = SalesOrderType.NEW
    description: Str500 = ""
    customer_id: int = Field(gt=0)
    contact_id: int = Field(0, ge=0)
    agent_customer_id: int = Field(0, ge=0)
    parent_order_id: int = Field(0, ge=0)
    product_category: Str100 = ""
    customer_po: Str100 = ""
    external_ref: Str100 = ""
    company_id: int = Field(0, ge=0)
    owner_user_id: int = Field(0, ge=0)
    currency: Str10 = "VND"
    exchange_rate: Decimal = Field(Decimal(1), gt=0, lt=Decimal("1e9"))
    payment_term: PaymentTerm = PaymentTerm.IMMEDIATE
    payment_days: int = Field(0, ge=0, le=3650)
    delivery_due: date | None = None
    production_due: date | None = None
    receiver_name: Str255 = ""
    receiver_phone: Str30 = ""
    delivery_address: Str500 = ""
    approver_user_id: int = Field(0, ge=0)
    is_urgent: bool = False
    lines: list[SalesOrderLineIn] = Field(default_factory=list, max_length=MAX_LINES)


class SalesOrderUpdate(BaseModel):
    order_date: date | None = None
    order_type: SalesOrderType | None = None
    description: Str500 | None = None
    customer_id: int | None = Field(None, gt=0)
    contact_id: int | None = Field(None, ge=0)
    agent_customer_id: int | None = Field(None, ge=0)
    parent_order_id: int | None = Field(None, ge=0)
    product_category: Str100 | None = None
    customer_po: Str100 | None = None
    external_ref: Str100 | None = None
    company_id: int | None = Field(None, ge=0)
    owner_user_id: int | None = Field(None, ge=0)
    currency: Str10 | None = None
    exchange_rate: Decimal | None = Field(None, gt=0, lt=Decimal("1e9"))
    payment_term: PaymentTerm | None = None
    payment_days: int | None = Field(None, ge=0, le=3650)
    delivery_due: date | None = None
    production_due: date | None = None
    receiver_name: Str255 | None = None
    receiver_phone: Str30 | None = None
    delivery_address: Str500 | None = None
    approver_user_id: int | None = Field(None, ge=0)
    is_urgent: bool | None = None
    lines: list[SalesOrderLineIn] | None = Field(None, max_length=MAX_LINES)


class ReasonIn(BaseModel):
    reason: Str500

    @field_validator("reason")
    @classmethod
    def _required(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Nhập lý do")
        return v.strip()


class BulkIdsIn(BaseModel):
    ids: list[int] = Field(min_length=1, max_length=100)


class SalesApprovalLimitIn(BaseModel):
    user_id: int = Field(gt=0)
    max_amount: Decimal = Field(ge=0, lt=_MONEY_MAX)
    note: Str500 = ""




class LineProductionNoteIn(BaseModel):
    """Phía sản xuất ghi nội dung cần kinh doanh bổ sung cho một dòng hàng."""

    production_note: Str1000 = ""


class SalesOrderLineBatchIn(BaseModel):
    """Một lần sản xuất xong của dòng hàng: ngày + SL sẵn kho NCC, ngày + SL đã nhận, kho nhận, vận chuyển, hóa đơn, chi phí,
    ngày cam kết, số ngày quy định. Có `id` = sửa tại chỗ lần đã có (giữ phiếu giao đã đính kèm); không id = lần mới."""

    id: int | None = Field(None, gt=0)
    ready_date: date | None = None
    ready_qty: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    received_date: date | None = None
    received_qty: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    note: Str255 = ""
    warehouse_code: Str50 = ""
    carrier_code: Str50 = ""
    carrier_name: Str255 = ""
    ship_qty: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    ship_unit: Str25 = ""
    shipping_unit_price: Decimal = Field(Decimal(0), ge=0, lt=_MONEY_MAX)
    shipping_amount: Decimal = Field(Decimal(0), ge=0, lt=_MONEY_MAX)
    other_cost: Decimal = Field(Decimal(0), ge=0, lt=_MONEY_MAX)
    invoice_no: Str50 = ""
    invoice_date: date | None = None
    committed_date: date | None = None
    std_days: int = Field(0, ge=0, le=3650)


class SalesOrderLineBatchesIn(BaseModel):
    """Thay cả bộ các lần sản xuất của một dòng (thứ tự gửi lên = lần 1, 2, 3…)."""

    batches: list[SalesOrderLineBatchIn] = Field(default_factory=list, max_length=20)


class StockCheckLineIn(BaseModel):
    product_code: Str50
    qty: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)


class StockCheckIn(BaseModel):
    """Đối chiếu tồn kho lúc đang gõ đơn (chưa lưu). `order_id` để phần đơn này đang giữ vẫn tính là lấy được."""

    company_id: int = Field(0, ge=0)
    order_id: int = Field(0, ge=0)
    lines: list[StockCheckLineIn] = Field(default_factory=list, max_length=MAX_LINES)


class StockChoiceLineIn(BaseModel):
    line_id: int = Field(gt=0)
    stock_choice: StockChoice
    stock_use_qty: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)


class StockChoiceIn(BaseModel):
    """Chọn lại dùng tồn kho trên đơn đã duyệt (chưa gửi, hoặc Điều phối trả lại phương án)."""

    note: Str500 = ""
    lines: list[StockChoiceLineIn] = Field(min_length=1, max_length=MAX_LINES)
