"""Hệ số lượng của một dòng định mức chung khi tính chi phí bao bì (duoc-CR-825, phase 01 mục 2 và 5).

`compute_product_cost` cộng giá từng vai theo nghĩa cũ: vai 1 đến 3 lấy nguyên giá (tính theo một đơn vị thành phẩm), vai 4, 5 chia quy
cách thùng. Bảng chung có lượng, cách tính lượng và đơn vị, nên mỗi dòng cho ra một HỆ SỐ nhân vào giá, giữ đúng nghĩa cũ:
`C` = quy cách thùng, `B` = quy cách hộp, `Q0` = lượng cơ sở của bản đổi về đơn vị tồn của mã được làm ra, `q` = lượng dòng đổi về
đơn vị tồn của thành phần.

    cách tính lượng    vai 1, 2, 3     vai 4, 5 (hàm tính chia C)
    1 theo đầu ra      q / Q0          q x C / Q0
    2 theo thùng       q / C           q
    3 theo hộp         q / B           q x C / B

Nhân trước, chia sau, `Decimal` độ chính xác 60 (khuôn `quantity_math`); không làm tròn. Đổi đơn vị đi qua `quantity_math.convert`.
Không đổi được (thiếu đơn vị, khác nhóm, thiếu hệ số, thiếu quy cách, lượng trống) thì KHÔNG rơi về hệ số 1: trả `None` kèm lý do,
nơi tính tiền loại dòng đó và cảnh báo (Q11).
"""
import decimal
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal

from app.core.packaging_price_codes import PackagingRole
from app.modules.bom.quantity_math import BomExplodeError, UnitInfo, convert, precise_context

PER_CARTON_ROLES = frozenset({int(PackagingRole.CARTON_LABEL), int(PackagingRole.CARTON)})
BASIS_OUTPUT, BASIS_CARTON, BASIS_BOX = 1, 2, 3


@dataclass(frozen=True)
class LineFacts:
    """Dữ kiện của một dòng đã chọn, đủ để tính hệ số."""

    role: int
    qty: Decimal | None
    basis: int
    unit_id: int | None
    comp_unit_id: int | None
    carton_qty: int
    box_qty: int
    base_qty: Decimal
    base_unit_id: int | None
    stock_unit_id: int | None


@dataclass(frozen=True)
class Factor:
    value: Decimal | None
    reason: str = ""     # rỗng khi tính được; ngược lại là lý do (`unit_missing`, `unit_no_factor`, `box_qty_missing`...)


def _to_unit(qty: Decimal, src: int | None, dst: int | None, units: Callable[[], dict[int, UnitInfo]]) -> Factor:
    """Đổi `qty` từ đơn vị `src` sang `dst`; trùng id thì khỏi tải bảng đơn vị."""
    if src is None or dst is None:
        return Factor(None, "unit_missing")
    if src == dst:
        return Factor(qty)
    table = units()
    try:
        done = convert(qty, table.get(src), table.get(dst))
    except BomExplodeError:
        return Factor(None, "overflow")
    return Factor(done.value, "") if done.ok else Factor(None, done.warning or "unit_unknown")


def line_factor(facts: LineFacts, units: Callable[[], dict[int, UnitInfo]]) -> Factor:
    """Hệ số của một dòng vai 1 đến 5 bên mình lo (xem bảng đầu tệp). `units` tải bảng đơn vị khi thật sự cần."""
    if facts.qty is None:
        return Factor(None, "qty_missing")
    per_carton = facts.role in PER_CARTON_ROLES
    with decimal.localcontext(precise_context()):
        try:
            if facts.unit_id is not None and facts.comp_unit_id != facts.unit_id:
                q = _to_unit(Decimal(facts.qty), facts.unit_id, facts.comp_unit_id, units)
                if q.value is None:
                    return q
                qty = q.value
            else:
                qty = Decimal(facts.qty)
            carton = Decimal(facts.carton_qty or 0)
            if facts.basis == BASIS_OUTPUT:
                base = _to_unit(Decimal(facts.base_qty), facts.base_unit_id, facts.stock_unit_id, units)
                if base.value is None:
                    return base
                if base.value <= 0:
                    return Factor(None, "base_qty_missing")
                return Factor(qty * carton / base.value if per_carton else qty / base.value)
            if facts.basis == BASIS_CARTON:
                if per_carton:
                    return Factor(qty)
                return Factor(qty / carton) if carton > 0 else Factor(None, "carton_qty_missing")
            if facts.basis == BASIS_BOX:
                if (facts.box_qty or 0) <= 0:
                    return Factor(None, "box_qty_missing")
                box = Decimal(facts.box_qty)
                return Factor(qty * carton / box if per_carton else qty / box)
            return Factor(None, "qty_basis_unknown")
        except decimal.DecimalException:
            return Factor(None, "overflow")


def factor_text(value: Decimal | None) -> str:
    """Chuỗi số của hệ số cho API (`"1"`, `"0.5"`, `"0.041666667"`); không dùng ký hiệu khoa học."""
    if value is None:
        return "1"
    text = format(value.quantize(Decimal("0.000000001")).normalize(), "f")
    return text if text not in ("", "-0") else "0"
