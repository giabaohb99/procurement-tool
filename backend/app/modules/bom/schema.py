"""Schema ghi của định mức (duoc-CR-814). Độ dài khớp cột ở `model.py`: chuỗi dài hơn cột là 422, không phải 500.

Đường API gọi `model_dump(exclude_unset=True)` rồi đưa `dict` cho service (service tự kiểm lại dải số, nên gọi thẳng từ script nạp
P7 cũng được kiểm). Số dùng `Decimal` có `max_digits` / `decimal_places` đúng cột; `NaN`, `Infinity` bị từ chối (422).
"""
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

Str500 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
Code64 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=64)]

MAX_PACK = 1_000_000        # quy cách thùng / hộp tối đa (chai một thùng)
MAX_EXPLODE_QTY = 10 ** 9   # lượng cần làm tối đa của một lần bung (đơn vị tồn của mã đầu ra)


class BomCreate(BaseModel):
    """Lập bản định mức NHÁP mới hẳn. `code` trống thì hệ thống sinh `BDM_<mã>_<NN>`; `base_unit_id` trống thì lấy đơn vị tồn của mã."""

    product_id: int
    code: Code64 = ""
    processor_id: int | None = None
    carton_qty: int = Field(0, ge=0, le=MAX_PACK)
    box_qty: int = Field(0, ge=0, le=MAX_PACK)
    base_qty: Decimal = Field(Decimal(1), gt=0, max_digits=18, decimal_places=4)
    base_unit_id: int | None = None
    density: Decimal | None = Field(None, gt=0, max_digits=10, decimal_places=4)
    purpose: int = Field(1, ge=1, le=2)
    company_id: int | None = None
    valid_from: date | None = None
    valid_to: date | None = None
    note: Str500 = ""


class BomUpdate(BaseModel):
    """Sửa đầu phiếu: chỉ cột được gửi mới đổi. Bản đang hiệu lực chỉ nhận `note`, `valid_to`; bản hết hiệu lực chỉ nhận `note`."""

    code: Code64 | None = None
    processor_id: int | None = None
    carton_qty: int | None = Field(None, ge=0, le=MAX_PACK)
    box_qty: int | None = Field(None, ge=0, le=MAX_PACK)
    base_qty: Decimal | None = Field(None, gt=0, max_digits=18, decimal_places=4)
    base_unit_id: int | None = None
    density: Decimal | None = Field(None, gt=0, max_digits=10, decimal_places=4)
    purpose: int | None = Field(None, ge=1, le=2)
    company_id: int | None = None
    valid_from: date | None = None
    valid_to: date | None = None
    note: Str500 | None = None


class BomRetire(BaseModel):
    """Cho hết hiệu lực: ghi chú lý do là BẮT BUỘC (1 đến 500 ký tự)."""

    note: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class BomExplodeRequest(BaseModel):
    """Bung `qty` (theo đơn vị tồn của mã đầu ra) thành vật tư từng tầng. `levels` trống là mọi tầng (tối đa 10)."""

    qty: Decimal = Field(gt=0, le=MAX_EXPLODE_QTY, max_digits=20, decimal_places=6)
    levels: int | None = Field(None, ge=1, le=10)
    order_brand_id: int | None = None      # nhận và CHƯA dùng (hao hụt theo thương hiệu là Kho K3)


class BomFeeItem(BaseModel):
    """Phí gia công một loại (duoc-CR-876): `amount` là tiền cho 1 đơn vị đầu ra, chưa VAT; trống là chưa nhập, 0 là không có phí."""

    fee_role: int = Field(ge=11, le=13, description="11 phí phối, 12 phí đóng gói, 13 chi phí khác")
    amount: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=2)


class BomFeesSave(BaseModel):
    items: list[BomFeeItem] = Field(min_length=1, max_length=3)
