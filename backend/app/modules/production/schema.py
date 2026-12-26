"""Schema ghi của Yêu cầu sản xuất và Đơn hàng sản xuất (hop-dong-api.md mục 5, 6).

Ô chữ có `max_length` đúng cột (bài canh cr538). Số âm chặn ở đây; luật nghiệp vụ (ngày cần, mã hàng có thật...) kiểm ở
service để trả lỗi theo ô (`lines[1].need_date`).
"""
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class RequestLineIn(BaseModel):
    id: int | None = None
    product_id: int
    qty_carton: Decimal = Field(ge=0, max_digits=18, decimal_places=3)
    pack_size: int = Field(ge=0, le=1_000_000)   # nháp được 0 (mã chưa có quy cách); gửi duyệt đòi từ 1
    need_date: date | None = None
    wish_processor_id: int | None = None
    request_kind: str = Field("", max_length=50)
    bdm_btp_code: str = Field("", max_length=50)
    label_plan_ref: str = Field("", max_length=100)
    semi_plan_ref: str = Field("", max_length=100)
    other_material_note: str = Field("", max_length=500)
    customer_material_note: str = Field("", max_length=500)
    label_approval: int = Field(0, ge=0, le=1)
    packaging_survey: int = Field(0, ge=0, le=1)
    min_sale_price: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=4)
    note: str = Field("", max_length=500)


class RequestIn(BaseModel):
    company_id: int
    brand_id: int | None = None
    request_date: date
    note: str = Field("", max_length=500)
    submit: bool = False
    lines: list[RequestLineIn] = Field(default_factory=list, max_length=200)


def _not_blank(value: str) -> str:
    """Lý do toàn khoảng trắng coi như chưa ghi (422 như thiếu lý do)."""
    value = (value or "").strip()
    if not value:
        raise ValueError("Chưa ghi lý do")
    return value


class ReasonIn(BaseModel):
    reason: str = Field(min_length=1, max_length=500)

    _strip_reason = field_validator("reason")(_not_blank)


class OrderLineIn(BaseModel):
    """Một dòng đơn ở trang tạo / sửa (mục 6.3). `request_line_id` trống là dòng không từ yêu cầu."""

    id: int | None = None
    request_line_id: int | None = None
    product_id: int
    qty_ordered: Decimal = Field(ge=0, max_digits=18, decimal_places=3)
    qty_sample: Decimal = Field(Decimal("0"), ge=0, max_digits=18, decimal_places=3)
    pack_size: int | None = Field(None, ge=1, le=1_000_000)
    note: str = Field("", max_length=500)


class OrderIn(BaseModel):
    company_id: int
    processor_id: int
    order_date: date
    note: str = Field("", max_length=500)
    lines: list[OrderLineIn] = Field(default_factory=list, max_length=200)


class OrderPatchIn(BaseModel):
    """Sửa nhanh đầu đơn (mục 6.5). Ô không gửi là giữ nguyên."""

    owner_id: int | None = None
    order_date: date | None = None
    plan_change_note: str | None = Field(None, max_length=1000)
    processor_note: str | None = Field(None, max_length=500)
    note: str | None = Field(None, max_length=500)


class OrderDatesIn(BaseModel):
    """Ba ngày mốc (mục 6.5). Gửi `null` là xóa; ô không gửi là giữ nguyên (xét `model_fields_set`)."""

    sent_date: date | None = None
    material_ready_date: date | None = None
    expected_date: date | None = None


class OrderLinePatchIn(BaseModel):
    qty_ordered: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3)
    qty_sample: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3)
    note: str | None = Field(None, max_length=500)


class OrderStatusIn(BaseModel):
    status: int
    reason: str = Field(min_length=1, max_length=500)

    _strip_reason = field_validator("reason")(_not_blank)


class OrderCloseIn(BaseModel):
    reason: str = Field("", max_length=500)


class OrderSplitIn(BaseModel):
    line_ids: list[int] = Field(min_length=1, max_length=200)
    target_order_id: int | None = None
