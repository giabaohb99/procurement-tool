"""Schema ghi của cặp mã nhà cung cấp (duoc-CR-815). Độ dài khớp cột ở `model.py`: chuỗi dài hơn cột là 422, không phải 500.

Đường API gọi `model_dump(exclude_unset=True)` rồi đưa `dict` cho service (service tự bỏ ký tự vô hình khỏi mã bên họ và kiểm lại
dải số, nên script nạp P7 gọi thẳng service cũng được kiểm). Thân SỬA không có `product_id`, `supplier_id`, `stock_condition` (là bộ của
dòng mặc định, quyết 5), cũng không có `status`, `is_default`, `approved_*` (service gán): gửi thừa thì 422 (`extra="forbid"`).
`conversion_factor` không nhận `null`: không gửi thì service tự tính (cùng nhóm vật lý) hay lấy 1.
`NaN`, `Infinity` bị từ chối (422).
"""
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from .unit_factor import FACTOR_MAX

Str255 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=255)]
Str500 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
Code100 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)]
Str200 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)]

MAX_APPROVE_IDS = 500
#  `lượng của mình = lượng bên họ x conversion_factor`; DECIMAL(18,6) nên tối đa 6 số lẻ và đúng giá trị lớn nhất của cột.
Factor = Annotated[Decimal, Field(gt=0, le=FACTOR_MAX, max_digits=18, decimal_places=6)]


class PairCreate(BaseModel):
    """Thêm một cặp mã (vào chờ duyệt). `supplier_item_code` trống là 400 (duoc-CR-914). `stock_condition` chỉ 1 (thường), 2 (lỗi), 3 (thu hồi); không gửi là 1."""

    model_config = ConfigDict(extra="forbid")

    product_id: int = Field(gt=0)
    supplier_id: int = Field(gt=0)
    supplier_item_code: Code100 = ""
    supplier_item_name: Str255 = ""
    supplier_unit_id: int | None = Field(None, gt=0)
    conversion_factor: Factor = Decimal(1)
    stock_condition: Literal[1, 2, 3] = 1
    note: Str500 = ""


class PairUpdate(BaseModel):
    """Sửa cặp: chỉ cột được gửi mới đổi. Cặp ĐÃ DUYỆT đổi mã bên họ, đơn vị hay hệ số thì về chờ duyệt."""

    model_config = ConfigDict(extra="forbid")

    supplier_item_code: Code100 = ""
    supplier_item_name: Str255 = ""
    supplier_unit_id: int | None = Field(None, gt=0)
    conversion_factor: Factor = Decimal(1)
    note: Str500 = ""


class PairStop(BaseModel):
    """Ngưng cặp; ghi chú ngưng tùy chọn, tối đa 200 ký tự (chép vào đầu ghi chú của cặp)."""

    model_config = ConfigDict(extra="forbid")

    note: Str200 = ""


class PairApprove(BaseModel):
    """Duyệt một hay nhiều cặp: 1 đến 500 id, cả lô hoặc không gì."""

    model_config = ConfigDict(extra="forbid")

    ids: list[Annotated[int, Field(gt=0)]] = Field(min_length=1, max_length=MAX_APPROVE_IDS)
