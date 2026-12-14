from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.core.production_codes import Priority, QcKind
from app.modules.employee.field_limits import Str50, Str100, Str500

_QTY_MAX = Decimal("1e14")


class QcRequestCreate(BaseModel):
    receipt_id: int = Field(gt=0)
    kind: QcKind = QcKind.KCS
    qty_requested: Decimal | None = Field(None, gt=0, lt=_QTY_MAX)
    due_date: date | None = None
    assignee_user_id: int = Field(0, ge=0)
    priority: Priority = Priority.MEDIUM
    multi_inspection: bool = False
    note: Str500 = ""


class CriterionIn(BaseModel):
    name: Str100
    passed: bool = True
    note: Str500 = ""


class QcInspectionCreate(BaseModel):
    inspected_at: date
    qty_received: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    qty_passed: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    qty_failed: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    accessories_ok: bool = True
    appearance_ok: bool = True
    documents_match: bool = True
    lot_no: Str50 = ""
    mfg_date: date | None = None
    expiry_date: date | None = None
    sample_qty: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    sample_failed: Decimal = Field(Decimal(0), ge=0, lt=_QTY_MAX)
    criteria: list[CriterionIn] = Field(default_factory=list, max_length=50)
    accept_stock: bool | None = None
    defect_reason: Str500 = ""
    note: Str500 = ""
    complete: bool = False


class QcInspectionUpdate(QcInspectionCreate):
    inspected_at: date | None = None


class StockInIn(BaseModel):
    warehouse_code: Str50
