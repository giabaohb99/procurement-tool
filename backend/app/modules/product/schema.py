from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.core.code_format import NewCode
from app.core.required_name import required_name
from app.core.product_codes import ItemRole, ProductBizStatus, ProductDesignStatus, ProductLegalStatus
from app.modules.employee.field_limits import Str25, Str50, Str100, Str255, Str500

from .code_rules import PRODUCT_CODE_MESSAGE, is_valid_product_code, normalize_product_code


class ProductBase(BaseModel):
    code: Str50
    name: Str255
    invoice_name: Str255 = ""
    legal_name: Str255 = ""
    item_group: Str100 = ""
    unit: Str100 = ""
    hh_code: Str50 = ""
    hh_name: Str255 = ""
    specs: Str255 = ""
    is_active: bool = True


class ProductCreate(ProductBase):
    # duoc-CR-809 (P1). KHÔNG có `legal_name_id` (P3), `search_text`, ba trạng thái (đi qua đường đổi trạng thái).
    item_role: ItemRole | None = None
    item_group_id: int | None = None
    stock_unit_id: int | None = None
    brand_id: int | None = None
    trade_name: Str255 | None = None
    tax_code: Str50 | None = None
    is_stock_item: bool | None = None
    track_lot: bool | None = None
    shelf_life_days: int | None = Field(None, ge=0, le=36500)
    design_note: Str500 | None = None
    barcode: Str50 | None = None   # duoc-CR-889; chuỗi rỗng là bỏ mã vạch


class ProductCreateRequest(ProductCreate):
    """Thân của `POST /api/products` (bao-CR-810, biên bản 21/12/2026): mã chuẩn hóa; loại mã bắt buộc ở giao diện v2, máy chủ nhận thiếu (Chưa phân loại).

    Chỉ đường HTTP tạo mã dùng lớp này. Bộ nạp dữ liệu Misa vẫn dùng `ProductCreate` (mã giữ nguyên như phần mềm kế toán,
    loại mã có thể bỏ trống). Mã đã có trong DB không bao giờ đi qua đây nên không bị đổi.
    """

    code: Str50 = Field(title="Mã hàng")
    #  Loại mã bắt buộc ở giao diện v2; máy chủ vẫn nhận thiếu / 0 (Chưa phân loại) vì giao diện cũ thumua (frontend/,
    #  đang chạy prod) tạo mã không gửi ô này — chặn ở đây là gãy việc tạo mã bên đó. Giá trị lạ vẫn 422.
    item_role: ItemRole = Field(default=ItemRole.UNCLASSIFIED, title="Loại mã")

    @field_validator("code", mode="before")
    @classmethod
    def _normalize_code(cls, value):
        #  Bỏ mọi khoảng trắng (đầu, cuối, giữa) rồi viết hoa; trần 50 ký tự tính SAU khi bỏ.
        return normalize_product_code(value) if isinstance(value, str) else value

    @field_validator("code")
    @classmethod
    def _require_code(cls, value: str) -> str:
        if not value:
            raise ValueError("Mã hàng là bắt buộc")
        if not is_valid_product_code(value):
            raise ValueError(PRODUCT_CODE_MESSAGE)
        return value


class ProductCodeCheckOut(BaseModel):
    """Kết quả kiểm mã khi tạo mới: mã sau chuẩn hóa và mã đã có (nếu trùng)."""

    code: str
    exists: bool
    product_id: int | None = None
    product_code: str = ""
    product_name: str = ""


class ProductCodeSuggestionOut(BaseModel):
    """Mã kế tiếp gợi ý theo phân loại hoặc loại mã; `code` null khi không suy ra được tiền tố."""

    code: str | None = None
    prefix: str | None = None
    basis: str | None = None


class ProductScanOut(BaseModel):
    """Mã hàng ứng với chuỗi vừa quét; `matched_by` là `code` (tem công ty in) hoặc `barcode` (mã vạch của nhà sản xuất)."""

    id: int
    code: str
    name: str
    matched_by: str
    biz_status: int
    biz_status_label: str
    thumbnail_url: str = ""
    thumbnail_link_id: int | None = None
    barcode: str = ""
    specs: str = ""
    shelf_life_days: int | None = None


class ProductUpdate(BaseModel):
    name: Str255 | None = None
    invoice_name: Str255 | None = None
    legal_name: Str255 | None = None
    item_group: Str100 | None = None
    unit: Str100 | None = None
    hh_code: Str50 | None = None
    hh_name: Str255 | None = None
    specs: Str255 | None = None
    is_active: bool | None = None
    item_role: ItemRole | None = None
    item_group_id: int | None = None
    stock_unit_id: int | None = None
    brand_id: int | None = None
    trade_name: Str255 | None = None
    tax_code: Str50 | None = None
    is_stock_item: bool | None = None
    track_lot: bool | None = None
    shelf_life_days: int | None = Field(None, ge=0, le=36500)
    design_note: Str500 | None = None
    barcode: Str50 | None = None   # duoc-CR-889; chuỗi rỗng là bỏ mã vạch


class ProductOut(ProductBase):
    id: int
    updated_at: datetime | None = None   # bao-CR-294 — cột "Ngày cập nhật" ở màn danh sách
    # duoc-CR-809 (P1): chỉ THÊM trường, không bỏ trường cũ. Không trả `search_text`.
    item_role: int = 0
    item_group_id: int | None = None
    stock_unit_id: int | None = None
    brand_id: int | None = None
    legal_name_id: int | None = None   # chỉ đọc ở P1
    trade_name: str = ""
    tax_code: str = ""
    biz_status: int = 1
    design_status: int = 0
    legal_status: int = 0
    is_stock_item: bool = True
    track_lot: bool = False
    shelf_life_days: int | None = None
    design_note: str = ""
    barcode: str | None = None
    item_role_label: str = ""
    biz_status_label: str = ""
    design_status_label: str = ""
    legal_status_label: str = ""
    model_config = {"from_attributes": True}


BrandName = required_name("Tên thương hiệu", 100)   # duoc-CR-829: strip + không rỗng (L21)


class ProductBrandCreate(BaseModel):
    code: NewCode     # bao-CR-810: mã MỚI chỉ chữ và số viết liền (`core/code_format.py`)
    name: BrandName
    order_dept_code: Str25 = ""
    default_company_id: int | None = None   # duoc-CR-915: trống là NULL; công ty có thật kiểm ở `brand_controller`
    is_active: bool = True


class ProductBrandUpdate(BaseModel):
    name: BrandName | None = None
    order_dept_code: Str25 | None = None
    default_company_id: int | None = None   # gửi null là bỏ trống lại
    is_active: bool | None = None


class ProductBrandOut(ProductBrandCreate):
    id: int
    code: str = ""   # bản đọc ra không áp luật mã mới: mã CŨ có gạch vẫn hiện được
    name: str = ""   # duoc-CR-829: đọc ra không áp luật tên, dòng cũ tên trống vẫn hiện được
    default_company_name: str = ""   # gắn ở `brand_controller._attach_company_names`
    model_config = {"from_attributes": True}


class ProductStatusChange(BaseModel):
    """Thân của `POST /api/products/{id}/status` (duoc-CR-809): chỉ đổi những trạng thái được gửi; ghi chú bắt buộc khi chuyển xấu hơn."""

    biz_status: ProductBizStatus | None = None
    design_status: ProductDesignStatus | None = None
    legal_status: ProductLegalStatus | None = None
    note: Str500 = ""


class ProductBulkIds(BaseModel):
    """Các mã đã tick ở danh sách (duoc-CR-909)."""

    ids: list[int] = Field(min_length=1, max_length=500)


class ProductBulkStatusChange(ProductBulkIds):
    """Thân của `POST /api/products/bulk/status`: đổi trạng thái sử dụng của nhiều mã, một ghi chú dùng chung."""

    biz_status: ProductBizStatus
    note: Str500 = ""
