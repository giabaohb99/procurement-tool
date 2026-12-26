"""Schema ghi của Yêu cầu sản xuất và Đơn hàng sản xuất (hop-dong-api.md mục 5, 6).

Ô chữ có `max_length` đúng cột (bài canh cr538). Số âm chặn ở đây; luật nghiệp vụ (ngày cần, mã hàng có thật...) kiểm ở
service để trả lỗi theo ô (`lines[1].need_date`).
"""
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field


class RequestLineIn(BaseModel):
    id: int | None = None
    product_id: int
    qty_carton: Decimal = Field(ge=0, max_digits=18, decimal_places=3)
    pack_size: int = Field(ge=1, le=1_000_000)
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


class ReasonIn(BaseModel):
    reason: str = Field(min_length=1, max_length=500)
