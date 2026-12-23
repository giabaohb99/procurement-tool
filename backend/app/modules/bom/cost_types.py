"""Kiểu dữ liệu và gói trả API của giá thành định mức (duoc-CR-876). Luật tính ở `cost_calculator.py`."""
import decimal
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from app.core import bom_codes as bc

from .pick import BomRow
from .quantity_math import UnitInfo, precise_context

ONE = Decimal(1)
CENT = Decimal("0.01")
OK, MISSING, EXCLUDED = "ok", "missing", "excluded"
PURCHASE, QUOTE, CHILD_BOM = "purchase", "quote", "child_bom"
CORE_ROLES = frozenset({int(bc.BomLineRole.INTERMEDIATE), int(bc.BomLineRole.RAW_MATERIAL), int(bc.BomLineRole.ADDITIVE)})
FEE_ROLES = tuple(int(r) for r in bc.COST_ROLES)


@dataclass
class CostLine:
    line_id: int
    line_no: int
    line_role: int
    component_id: int | None
    component_code: str
    component_text: str
    status: str
    amount: Decimal | None = None
    reason: str = ""                      # vì sao thiếu giá / không cộng
    note: str = ""                        # điều đã giả định khi tính
    price: Decimal | None = None
    price_unit: str = ""
    price_source: str = ""
    price_date: date | None = None
    child_bom_id: int | None = None


@dataclass
class CostFee:
    fee_role: int
    label: str
    amount: Decimal | None                # số đang cộng vào giá thành
    entered: Decimal | None               # số người dùng nhập (None: chưa nhập)
    status: str                           # ok / missing (có dòng phí mà chưa có tiền) / none (không khai)


@dataclass
class BomCost:
    unit_cost: Decimal = Decimal(0)
    is_complete: bool = True
    has_core: bool = False                # có dòng ruột / nguyên liệu (kể cả bên khác lo); bản bao bì nạp từ sổ cũ thì không
    has_fee: bool = False
    missing_count: int = 0
    materials: Decimal = Decimal(0)
    core: Decimal = Decimal(0)
    fees_total: Decimal = Decimal(0)
    lines: list[CostLine] = field(default_factory=list)
    fees: list[CostFee] = field(default_factory=list)


@dataclass
class UnitPrice:
    value: Decimal
    unit: UnitInfo | None
    unit_name: str
    source: str
    day: date | None = None


def _money(value: Decimal | None) -> str | None:
    return None if value is None else str(value.quantize(CENT, rounding=decimal.ROUND_HALF_UP))


def _price_text(value: Decimal | None) -> str | None:
    """Đơn giá tối đa 4 số lẻ như sổ giá, bỏ số 0 thừa."""
    return None if value is None else format(value.quantize(Decimal("0.0001"), rounding=decimal.ROUND_HALF_UP).normalize(), "f")


def serialize_cost(cost: BomCost, row: BomRow, unit_name: str) -> dict:
    """Gói trả cho API: tiền là chuỗi 2 số lẻ, tổng cộng từ số chưa làm tròn."""
    with decimal.localcontext(precise_context()):
        return {
            "bom_id": row.id, "unit_name": unit_name, "carton_qty": row.carton_qty,
            "unit_cost": _money(cost.unit_cost),
            "is_complete": cost.is_complete, "has_core": cost.has_core, "has_fee": cost.has_fee, "missing_count": cost.missing_count,
            "materials": _money(cost.materials), "core": _money(cost.core), "fees_total": _money(cost.fees_total),
            "lines": [{**ln.__dict__, "amount": _money(ln.amount), "price": _price_text(ln.price),
                       "line_role_label": bc.BOM_LINE_ROLE_LABELS[bc.BomLineRole(ln.line_role)]} for ln in cost.lines],
            "fees": [{**f.__dict__, "amount": _money(f.amount), "entered": _money(f.entered)} for f in cost.fees],
        }
