"""Schema ghi của Yêu cầu sản xuất và Đơn hàng sản xuất (hop-dong-api.md mục 5, 6).

Ô chữ có `max_length` đúng cột (bài canh cr538). Số âm chặn ở đây; luật nghiệp vụ (ngày cần, mã hàng có thật...) kiểm ở
service để trả lỗi theo ô (`lines[1].need_date`).
"""
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.production_codes import ProductionRequestKind


class RequestLineIn(BaseModel):
    id: int | None = None
    product_id: int
    qty_carton: Decimal = Field(ge=0, max_digits=18, decimal_places=3)
    #  Plan điều 59: số chai, gói là số gốc. Có thì máy chủ lưu đúng số này và tính số thùng; không có thì tính từ số thùng.
    qty: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3)
    pack_size: int = Field(ge=0, le=1_000_000)   # nháp được 0 (mã chưa có quy cách); gửi duyệt đòi từ 1
    need_date: date | None = None
    wish_processor_id: int | None = None
    #  1 Mới, 2 Xử lý (`ProductionRequestKind`); chữ hay số khác trả 422.
    request_kind: ProductionRequestKind = ProductionRequestKind.NEW

    @field_validator("request_kind", mode="before")
    @classmethod
    def _kind_from_text(cls, value):
        """Màn cũ (0f0b42186, chủ dự án chốt 30/12 erp-v2 dùng lại) gửi ô chữ: *Xử lý* là 2, chữ khác hoặc trống là 1. Màn mới gửi
        số 1, 2; số khác vẫn 422."""
        if value is None:
            return ProductionRequestKind.NEW
        if isinstance(value, str) and not value.strip().isdigit():
            return ProductionRequestKind.REWORK if value.strip().lower() == "xử lý" else ProductionRequestKind.NEW
        return value
    bdm_btp_code: str = Field("", max_length=50)
    other_material_note: str = Field("", max_length=500)
    customer_material_note: str = Field("", max_length=500)
    #  Plan điều 59 bản 0.10, 61 L05: bốn ô duyệt nhãn, khảo sát, dự trù ghi trên dòng đơn; màn cũ gửi kèm thì bỏ qua.
    min_sale_price: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=4)
    note: str = Field("", max_length=500)


class RequestIn(BaseModel):
    company_id: int
    brand_id: int | None = None
    request_date: date | None = None   # L08: máy đặt ngày lập, giá trị gửi lên bị bỏ qua (giữ ô cho màn cũ)
    note: str = Field("", max_length=500)
    submit: bool = False
    #  Plan điều 61 L25: `content_version` màn đọc lúc tải; khác số đang lưu thì 409 `stale_document`. Không gửi thì không kiểm.
    content_version: int | None = Field(None, ge=1)
    lines: list[RequestLineIn] = Field(default_factory=list, max_length=200)


class FreshIn(BaseModel):
    """Thân tùy chọn của Gửi duyệt (plan điều 61 L25): `content_version` màn đọc lúc tải."""

    content_version: int | None = Field(None, ge=1)


class ReasonIn(BaseModel):
    """Lý do bắt buộc kiểm ở service, trả 400 theo ô `reason` (plan điều 37); toàn khoảng trắng coi như thiếu."""

    reason: str = Field("", max_length=500)


class OrderLineIn(BaseModel):
    """Một dòng đơn ở trang tạo / sửa (mục 6.3). `request_line_id` trống là dòng không từ yêu cầu."""

    id: int | None = None
    request_line_id: int | None = None
    product_id: int
    #  Số đặt (chai, gói) là số gốc. L11 (hợp đồng 0.9): gửi `qty` (tên khác) hoặc chỉ `qty_carton` cũng được, máy chủ quy về
    #  `qty_ordered` trước khi kiểm (`order_service.normalize_lines`).
    qty_ordered: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3)
    qty: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3)
    qty_carton: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3)
    qty_sample: Decimal = Field(Decimal("0"), ge=0, max_digits=18, decimal_places=3)
    pack_size: int | None = Field(None, ge=1, le=1_000_000)   # L12: không gửi thì điền sẵn theo mã
    #  Các ô dưới: không gửi (hoặc null) là giữ số đang lưu; dòng mới lấy mặc định. Đơn giá và bốn ô nhãn ghi theo quyền từng
    #  ô, không có quyền thì bỏ qua (hợp đồng 0.9 mục 6.3, 6.11).
    note: str | None = Field(None, max_length=500)
    unit_price: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=4)
    label_approval: int | None = Field(None, ge=0, le=1)
    packaging_survey: int | None = Field(None, ge=0, le=1)
    label_plan_ref: str | None = Field(None, max_length=100)
    semi_plan_ref: str | None = Field(None, max_length=100)


class OrderLineChecksIn(BaseModel):
    """Đổi bốn ô nhãn, khảo sát, dự trù của một dòng đơn (hợp đồng 0.9 mục 6.11). Ô không gửi thì giữ nguyên."""

    label_approval: int | None = Field(None, ge=0, le=1)
    packaging_survey: int | None = Field(None, ge=0, le=1)
    label_plan_ref: str | None = Field(None, max_length=100)
    semi_plan_ref: str | None = Field(None, max_length=100)


class OrderIn(BaseModel):
    company_id: int
    processor_id: int
    order_date: date | None = None   # L24: máy đặt ngày đơn, giá trị gửi lên bị bỏ qua (giữ ô cho màn cũ)
    note: str = Field("", max_length=500)
    #  Hợp đồng 0.9 (điều 67): ghi cùng giao dịch với cả đơn; không gửi là giữ nguyên.
    processor_note: str | None = Field(None, max_length=500)
    plan_change_note: str | None = Field(None, max_length=1000)
    content_version: int | None = Field(None, ge=1)   # plan điều 61 L25, như `RequestIn`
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
    reason: str = Field("", max_length=500)


class OrderCloseIn(BaseModel):
    reason: str = Field("", max_length=500)


class OrderSplitIn(BaseModel):
    line_ids: list[int] = Field(min_length=1, max_length=200)
    target_order_id: int | None = None


class DeptRowIn(BaseModel):
    """Một dòng của khung ghi bộ phận (mục 6.9). `values` khóa theo `field_key`, kiểm theo kiểu ô ở service."""

    order_line_id: int
    state: int = Field(0, ge=0, le=99)
    ready_date_internal: date | None = None
    ready_date_tax: date | None = None
    values: dict = Field(default_factory=dict)


class DeptSaveIn(BaseModel):
    rows: list[DeptRowIn] = Field(default_factory=list, max_length=200)


class DeptApproveIn(BaseModel):
    rows: list[DeptRowIn] = Field(default_factory=list, max_length=200)
    comment: str = Field("", max_length=1000)


class ReceiptFields(BaseModel):
    """Ô của một lần nhập (hợp đồng 7.2). Ô không gửi khi sửa là giữ nguyên (xét `model_fields_set`)."""

    kind: int | None = Field(None, ge=1, le=5)
    doc_date: date | None = None
    qty: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3)
    from_warehouse_id: int | None = None
    to_warehouse_id: int | None = None
    lot_no: str | None = Field(None, max_length=50)
    mfg_date: date | None = None
    exp_date: date | None = None
    invoice_no: str | None = Field(None, max_length=255)
    invoice_date: date | None = None
    lab_request_code: str | None = Field(None, max_length=50)
    lab_sent_date: date | None = None
    lab_reply_date: date | None = None
    lab_result: int | None = Field(None, ge=0, le=2)
    lab_resolved: bool | None = None
    vehicle_no: str | None = Field(None, max_length=30)
    driver_name: str | None = Field(None, max_length=100)
    note: str | None = Field(None, max_length=500)


class ReceiptUpdateIn(ReceiptFields):
    id: int


class ReceiptBatchIn(BaseModel):
    """Lưu một lượt các lần nhập của một dòng đơn (hợp đồng 7.2)."""

    qty_ordered: Decimal | None = Field(None, gt=0, max_digits=18, decimal_places=3)
    qty_sample: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3)
    create: list[ReceiptFields] = Field(default_factory=list, max_length=100)
    update: list[ReceiptUpdateIn] = Field(default_factory=list, max_length=100)
    cancel: list[int] = Field(default_factory=list, max_length=100)
    #  Thôi bỏ: lần đã bỏ mà phiếu chưa gỡ được (state 1 hoặc 4) thì trả lại như chưa bỏ (rà ráp của Agent 6).
    restore: list[int] = Field(default_factory=list, max_length=100)


class PriceIn(BaseModel):
    """Đơn giá gia công của dòng (hợp đồng 8.1). `null` là xóa đơn giá. Thuế suất theo nơi gia công, không nhận ở đây (điều 49)."""

    unit_price: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=4)


class DeptReadyDateRowIn(BaseModel):
    """Một dòng sửa ngày đủ sau khi khối đã duyệt (plan điều 61, L16). Khóa không gửi thì giữ ngày cũ, `null` là xóa."""

    order_line_id: int
    ready_date_internal: date | None = None
    ready_date_tax: date | None = None


class DeptReadyDatesIn(BaseModel):
    rows: list[DeptReadyDateRowIn] = Field(default_factory=list, max_length=200)
