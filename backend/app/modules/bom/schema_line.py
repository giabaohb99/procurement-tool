"""Schema dòng định mức (duoc-CR-814). `PUT /api/boms/{id}/lines` gửi CẢ BỘ dòng (tối đa 200): có `id` thì sửa, không `id` thì thêm,
dòng cũ vắng mặt thì bỏ. Độ dài khớp cột `tab_bom_line`; số có `max_digits` / `decimal_places` đúng cột."""
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

Str255 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=255)]

MAX_BOM_LINES = 200


class BomLineItem(BaseModel):
    """Một dòng. `qty` được trống CHỈ khi dòng không mã do nơi gia công lo (`supplied_by = 3`)."""

    id: int | None = None
    line_no: int | None = Field(None, ge=1, le=32767)
    line_role: int = Field(7, ge=1, le=13)
    component_id: int | None = None
    component_text: Str255 = ""
    component_bom_id: int | None = None
    qty: Decimal | None = Field(None, gt=0, le=Decimal("999999999999.999999"), max_digits=18, decimal_places=6)
    qty_basis: int = Field(1, ge=1, le=3)
    unit_id: int | None = None
    density: Decimal | None = Field(None, gt=0, max_digits=10, decimal_places=4)
    loss_pct: Decimal | None = Field(None, ge=0, le=100, max_digits=5, decimal_places=2)
    supplied_by: int = Field(0, ge=0, le=3)
    same_as_product_id: int | None = None
    note: Str255 = ""


class BomLinesSave(BaseModel):
    """Bộ dòng đầy đủ của một bản nháp."""

    items: list[BomLineItem] = Field(max_length=MAX_BOM_LINES)
    expected_signature: str | None = Field(None, max_length=64, description="Chữ ký dòng (`lines_signature` lúc mở bản) để chặn ghi đè dòng người khác vừa sửa; không gửi thì không kiểm")


class BomLabelItem(BaseModel):
    """Một nhãn sửa thẳng: `line_id` trống là thêm dòng Nhãn mới."""

    line_id: int | None = None
    component_id: int


class BomLabelsFix(BaseModel):
    """Mã nhãn mới của bản đang hiệu lực (duoc-CR-937)."""

    items: list[BomLabelItem] = Field(min_length=1, max_length=20)
