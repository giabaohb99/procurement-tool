from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.production_codes import FinishedBomRole, SupplySource
from app.modules.employee.field_limits import Str25, Str50, Str255, Str500

MAX_LINES = 50


class FinishedBomLineIn(BaseModel):
    material_code: Str50
    role: FinishedBomRole = FinishedBomRole.OTHER
    #  Số dùng cho 1 thành phẩm: thùng 400 gói = 0,0025; BTP 15 g = 0,015 kg. Trần 6 số lẻ như cột.
    qty_per_unit: Decimal = Field(gt=0, lt=Decimal(1_000_000), decimal_places=6)
    unit: Str25 = ""
    supply_source: SupplySource = SupplySource.COMPANY
    note: Str255 = ""

    @field_validator("material_code")
    @classmethod
    def _code_required(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Chọn mã vật tư cho mọi dòng")
        return v.strip()


class FinishedBomIn(BaseModel):
    note: Str500 = ""
    lines: list[FinishedBomLineIn] = Field(min_length=1, max_length=MAX_LINES)
