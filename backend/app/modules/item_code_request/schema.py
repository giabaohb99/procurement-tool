from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.core.item_master_codes import ItemCodeRequestReason
from app.modules.employee.field_limits import Str25, Str50, Str255, Str500
from app.modules.item_master.schema import MAX_PRODUCT_VALUES, ProductAttributeValueIn


def _strip_required(v: str) -> str:
    v = (v or "").strip()
    if not v:
        raise ValueError("Không được để trống")
    return v


class ItemCodeRequestCreate(BaseModel):
    code_type_id: int = Field(gt=0)
    name: Str255
    invoice_name: Str255 = ""
    unit: Str25 = ""
    hh_code: Str50 = ""
    attributes: list[ProductAttributeValueIn] = Field(default_factory=list, max_length=MAX_PRODUCT_VALUES)
    reason_kind: ItemCodeRequestReason = ItemCodeRequestReason.NEW_ITEM
    note: Str500 = ""

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        return _strip_required(v)


class ItemCodeRequestUpdate(BaseModel):
    """Sửa phiếu nháp / bị trả lại. Không đổi được loại mã (đổi loại = lập phiếu khác, vì bộ thuộc tính khác hẳn)."""

    name: Str255 | None = None
    invoice_name: Str255 | None = None
    unit: Str25 | None = None
    hh_code: Str50 | None = None
    attributes: list[ProductAttributeValueIn] | None = Field(default=None, max_length=MAX_PRODUCT_VALUES)
    reason_kind: ItemCodeRequestReason | None = None
    note: Str500 | None = None

    @field_validator("name")
    @classmethod
    def _name(cls, v):
        return None if v is None else _strip_required(v)


class ReasonIn(BaseModel):
    reason: Str500 = ""


class MisaCodeIn(BaseModel):
    misa_code: Str50

    @field_validator("misa_code")
    @classmethod
    def _code(cls, v: str) -> str:
        return _strip_required(v).upper()


class ItemCodeRequestOut(BaseModel):
    id: int
    code: str
    code_type_id: int
    proposed_code: str
    name: str
    invoice_name: str
    unit: str
    hh_code: str
    attributes: list | None
    reason_kind: int
    note: str
    status: int
    requester_employee_id: int
    department_id: int
    company_id: int
    approval_instance_id: int
    decision_note: str
    misa_code: str
    misa_by: int
    misa_at: datetime | None
    product_id: int
    created_by: int
    created_at: datetime | None
    updated_at: datetime | None

    model_config = {"from_attributes": True}
