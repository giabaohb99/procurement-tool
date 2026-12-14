"""Schema của giấy phép nơi gia công và hàm kiểm (bao-CR-818). Chuỗi có trần độ dài (luật `backend-input-limits`)."""
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.supplier_license_codes import SUPPLIER_LICENSE_TYPE_SET, SupplierLicenseType
from app.modules.employee.field_limits import Str10, Str100, Str255, Str500

MIN_YEAR, MAX_YEAR = 1990, 2100
MAX_CHECK_PRODUCTS = 200


def _check_type(v: int | None) -> int | None:
    if v is None:
        return v
    if str(int(v)) not in SUPPLIER_LICENSE_TYPE_SET.labels:
        raise ValueError(f"Loại giấy phép không hợp lệ: {v}")
    return int(v)


def _check_year(v: date | None) -> date | None:
    if v is not None and not (MIN_YEAR <= v.year <= MAX_YEAR):
        raise ValueError(f"Năm phải trong khoảng {MIN_YEAR} đến {MAX_YEAR}")
    return v


class SupplierLicenseIn(BaseModel):
    """Thân thêm giấy (và thân giấy mới khi gia hạn)."""

    license_type: int
    license_name: Str255 = ""
    license_no: Str100 = ""
    issuer: Str255 = ""
    issued_date: date | None = None
    valid_to: date | None = None
    #  Không gửi thì theo loại: loại *không xét hạn* (đăng ký doanh nghiệp) đặt sẵn `true`.
    is_perpetual: bool | None = None
    is_renewing: bool = False
    renewal_note: Str255 = ""
    note: Str500 = ""

    _v_type = field_validator("license_type")(_check_type)
    _v_issued = field_validator("issued_date")(_check_year)
    _v_valid = field_validator("valid_to")(_check_year)

    @model_validator(mode="after")
    def _check_pair(self):
        if self.license_type == SupplierLicenseType.OTHER and not self.license_name.strip():
            raise ValueError("Loại Khác phải ghi tên giấy")
        if self.issued_date and self.valid_to and self.valid_to < self.issued_date:
            raise ValueError("Ngày hết hạn phải sau ngày cấp")
        return self


class SupplierLicenseUpdate(BaseModel):
    """Sửa giấy đang dùng; chỉ trường gửi lên mới đổi. Đánh dấu *đang gia hạn* dùng đường này (`is_renewing`, `renewal_note`)."""

    license_type: int | None = None
    license_name: Str255 | None = None
    license_no: Str100 | None = None
    issuer: Str255 | None = None
    issued_date: date | None = None
    valid_to: date | None = None
    is_perpetual: bool | None = None
    is_renewing: bool | None = None
    renewal_note: Str255 | None = None
    note: Str500 | None = None

    _v_type = field_validator("license_type")(_check_type)
    _v_issued = field_validator("issued_date")(_check_year)
    _v_valid = field_validator("valid_to")(_check_year)


class DeactivateIn(BaseModel):
    reason: Str500 = ""


class ProcessorCheckIn(BaseModel):
    """Thân của `POST /api/processor-checks`."""

    supplier_id: int
    product_ids: list[int] = Field(default_factory=list, max_length=MAX_CHECK_PRODUCTS)
    company_id: int | None = None
    on_date: date | None = None

    _v_date = field_validator("on_date")(_check_year)


class ProcessingFlagsIn(BaseModel):
    """Thân của `PATCH /api/contracts/{cid}/processing-flags` (đường riêng phòng Sản xuất, phase-01 mục 2.4).

    CHỈ bốn trường; trường khác (`name`, `company_id`, `signed`, `party_code`...) là 422 nhờ `extra="forbid"`.
    """

    model_config = ConfigDict(extra="forbid")

    is_processing: bool | None = None
    is_renewing: bool | None = None
    renewal_note: Str255 | None = None
    end_date: Str10 | None = None


class ProcessorFlagIn(BaseModel):
    """Thân của `PATCH /api/suppliers/{sid}/processor-flag`: chỉ BẬT cờ nơi gia công (S2, S7)."""

    model_config = ConfigDict(extra="forbid")

    is_processor: bool

    @field_validator("is_processor")
    @classmethod
    def _only_on(cls, v: bool) -> bool:
        if v is not True:
            raise ValueError("Tắt cờ nơi gia công ở biểu mẫu nhà cung cấp (cần quyền sửa nhà cung cấp)")
        return v
