from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.production_codes import BtpSource, CheckStatus, ProductionLineStage, ReceiptInvoiceStatus
from app.modules.employee.field_limits import Str10, Str50, Str100, Str255, Str500, Str1000

_QTY_MAX = Decimal("1e14")


class ProductionOrderLineUpdate(BaseModel):
    qty_sample: Decimal | None = Field(None, ge=0, lt=_QTY_MAX)
    sample_note: Str500 | None = None
    qty_reserved: Decimal | None = Field(None, ge=0, lt=_QTY_MAX)
    reserve_warehouse_code: Str50 | None = None
    release_reservation: bool | None = None
    #  Sổ điều phối theo dòng (sheet ĐIỀU PHỐI, 10/12/2026).
    actual_supplier_id: int | None = Field(None, ge=0)
    stage: ProductionLineStage | None = None
    materials_ready_date: date | None = None
    qty_materials_ready: Decimal | None = Field(None, ge=0, lt=_QTY_MAX)
    supplier_ready_date: date | None = None
    plan_note: Str1000 | None = None
    invoice_status: ReceiptInvoiceStatus | None = None
    qty_sent_to_supplier: Decimal | None = Field(None, ge=0, lt=_QTY_MAX)
    receive_plan_date: date | None = None
    receive_vehicle: Str255 | None = None
    lot_no: Str100 | None = None
    lot_date: date | None = None
    stock_out_no: Str100 | None = None
    btp_source: BtpSource | None = None
    coordinator_note: Str1000 | None = None


class ProductionOrderCheckIn(BaseModel):
    status: CheckStatus
    note: Str500 = ""
    data: dict | None = None


class ConfirmIn(BaseModel):
    supplier_id: int = Field(gt=0)


class ReasonIn(BaseModel):
    reason: Str500

    @field_validator("reason")
    @classmethod
    def _required(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Nhập lý do")
        return v.strip()


class FlagIn(BaseModel):
    value: bool


class MaterialRequestItemIn(BaseModel):
    material_code: Str50
    qty: Decimal = Field(gt=0, lt=_QTY_MAX)


class MaterialRequestIn(BaseModel):
    items: list[MaterialRequestItemIn] = Field(min_length=1, max_length=100)
    need_date: Str10 = ""


class SupplierProductionProfileUpdate(BaseModel):
    lead_days_own_materials: int | None = Field(None, ge=0, le=365)
    lead_days_supplier_btp: int | None = Field(None, ge=0, le=365)
    lead_days_all_supplier: int | None = Field(None, ge=0, le=365)
    tolerance_pct: Decimal | None = Field(None, ge=0, le=100)
    require_materials_before_send: bool | None = None
    qc_before_stock: bool | None = None
    consume_whole_packs: bool | None = None
    warehouse_code: Str50 | None = None
    holidays: list[date] | None = Field(None, max_length=120)
    notice_days: int | None = Field(None, ge=0, le=60)
    working_hours: Str100 | None = None
    note: Str500 | None = None


class DispatchNoteIn(BaseModel):
    """Admin sản xuất duyệt tiếp nhận đơn sản xuất (bước 1) — ghi chú tùy chọn."""

    note: Str500 = ""


class CoordinatorAssignIn(BaseModel):
    line_id: int = Field(gt=0)
    coordinator_employee_id: int = Field(gt=0)


class DispatchAssignIn(BaseModel):
    """QLSX duyệt (bước 2) và phân bổ nhân viên điều phối cho từng dòng; dòng không gửi lấy người gợi ý (CVSX phụ trách NCC)."""

    note: Str500 = ""
    assignments: list[CoordinatorAssignIn] = Field(default_factory=list, max_length=300)


class CoordinatorReassignIn(BaseModel):
    """QLSX đổi nhân viên điều phối của các dòng sau khi đã phân bổ."""

    assignments: list[CoordinatorAssignIn] = Field(min_length=1, max_length=300)


class CoordinatorAssignmentIn(BaseModel):
    """Phân công chuyên viên điều phối cho một NCC: người chính, người dự phòng (tùy chọn), phòng phụ trách (bỏ trống = phòng của
    người chính), ghi chú."""

    employee_id: int = Field(gt=0)
    backup_employee_id: int = Field(0, ge=0)
    department_id: int = Field(0, ge=0)
    note: Str500 = ""
    is_active: bool = True
