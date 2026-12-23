"""Tính giá thành trên dữ liệu đã nạp của mọi tầng (duoc-CR-876). Thuần Python, trừ `load_tiers` đọc định mức. Luật ở `cost_service.py`."""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.product_codes import UnitCategory
from app.modules.product_price.price_state_service import PriceState

from .cost_types import (CHILD_BOM, CORE_ROLES, EXCLUDED, FEE_ROLES, MISSING, OK, ONE, PURCHASE, QUOTE, BomCost, CostFee, CostLine,
                         UnitPrice, record_source)
from .explode import _line_amount, _Node, _tier_lines
from .explode_types import MAX_DEPTH, MAX_NODES_PER_TIER
from .pick import BomRow, load_bom_rows, select_bom
from .quantity_math import BomTooDeep, BomTooLarge, UnitInfo, convert


class CostCalculator:
    """Giữ dữ liệu đã nạp của mọi tầng; `cost_of` đi từ gốc xuống và nhớ kết quả từng bản."""

    def __init__(self, units: dict[int, UnitInfo]):
        self.units = units
        self.unit_by_name = {u.name.strip().casefold(): u for u in units.values()}
        self.rows: dict[int, BomRow] = {}
        self.stock_units: dict[int, UnitInfo | None] = {}
        self.codes: dict[int, str] = {}
        self.lines: dict[int, list] = {}
        self.picks: dict[int, BomRow | None] = {}           # id dòng -> bản con đã chọn
        self.fees: dict[int, dict[int, Decimal]] = {}
        self.prices: dict[str, PriceState] = {}
        self._done: dict[int, BomCost] = {}
        self._open: set[int] = set()

    def load_tiers(self, db: Session, root: BomRow, code: str, stock_unit: UnitInfo | None) -> None:
        self.rows[root.id], self.codes[root.id], self.stock_units[root.id] = root, code, stock_unit
        tier, level = [root.id], 1
        while tier:
            if level > MAX_DEPTH:
                raise BomTooDeep(f"Định mức sâu quá {MAX_DEPTH} tầng")
            if len(tier) > MAX_NODES_PER_TIER:
                raise BomTooLarge("Định mức quá lớn để tính giá thành")
            by_bom = _tier_lines(db, tier)
            self.lines.update(by_bom)
            comps = {ln.component_id for ls in by_bom.values() for ln in ls if ln.component_id}
            candidates = load_bom_rows(db, comps) if comps else {}
            nxt: list[int] = []
            for bom_id in tier:
                parent = self.rows[bom_id]
                for ln in by_bom[bom_id]:
                    pick = select_bom(candidates.get(ln.component_id, []), parent.processor_id, parent.purpose, parent.company_id,
                                      ln.component_bom_id).row if ln.component_id else None
                    self.picks[ln.id] = pick
                    if pick is not None and pick.id not in self.rows:
                        self.rows[pick.id], self.codes[pick.id] = pick, ln.ccode
                        self.stock_units[pick.id] = self.units.get(ln.cunit) if ln.cunit else None
                        nxt.append(pick.id)
            tier, level = nxt, level + 1

    def component_codes(self) -> set[str]:
        return {ln.ccode for ls in self.lines.values() for ln in ls if ln.ccode}

    # ── một bản ────────────────────────────────────────────────────────────────
    def cost_of(self, bom_id: int) -> BomCost | None:
        """Giá thành cho 1 đơn vị đầu ra của bản; None khi đang tính dở chính nó (định mức vòng)."""
        if bom_id in self._done:
            return self._done[bom_id]
        if bom_id in self._open:
            return None
        self._open.add(bom_id)
        row, out = self.rows[bom_id], BomCost()
        base_unit, stock_unit = self.units.get(row.base_unit_id), self.stock_units[bom_id]
        in_stock = convert(ONE, base_unit, stock_unit, Decimal(row.density) if row.density else None)
        node = _Node(row, self.codes[bom_id], stock_unit, in_stock.value, 0)
        fee_lines: dict[int, list[CostLine]] = {r: [] for r in FEE_ROLES}
        for ln in self.lines[bom_id]:
            line = self._cost_line(node, ln)
            if line.line_role in fee_lines:
                fee_lines[line.line_role].append(line)
                continue
            out.lines.append(line)
            out.has_core = out.has_core or line.line_role in CORE_ROLES
            if line.status == MISSING:
                out.missing_count += 1
            elif line.status == OK:
                if line.line_role in CORE_ROLES:
                    out.core += line.amount
                else:
                    out.materials += line.amount
        for role in FEE_ROLES:
            fee = _merge_fee(role, self.fees.get(bom_id, {}).get(role), fee_lines[role])
            out.fees.append(fee)
            if fee.amount is not None:
                out.fees_total += fee.amount
                out.has_fee = True
            elif fee.status == MISSING:
                out.missing_count += 1
        out.unit_cost = out.materials + out.core + out.fees_total
        out.is_complete = out.missing_count == 0
        self._open.discard(bom_id)
        self._done[bom_id] = out
        return out

    # ── một dòng ───────────────────────────────────────────────────────────────
    def _cost_line(self, node: _Node, ln) -> CostLine:
        child = self.picks.get(ln.id)
        out = CostLine(line_id=ln.id, line_no=ln.line_no, line_role=int(ln.line_role), component_id=ln.component_id,
                       component_code=ln.ccode or "", component_text=ln.component_text or "", status=MISSING)
        if ln.supplied_by == bc.BomSupplier.CLIENT:
            out.status, out.reason = EXCLUDED, "Khách lo, không tính tiền"
            return out
        if ln.supplied_by == bc.BomSupplier.PROCESSOR:
            out.status, out.reason = EXCLUDED, "Nơi gia công lo, tiền nằm trong phí gia công"
            return out
        if ln.component_id is None:
            out.reason = "Chưa gắn mã nên chưa tra được giá"
            return out
        if ln.qty is None:
            out.reason = "Chưa có lượng cần"
            return out
        amount = _line_amount(node, ln, ONE)
        if amount is None:
            out.reason = ("Bản chưa khai quy cách thùng" if ln.qty_basis == bc.BomQtyBasis.PER_CARTON
                          else "Bản chưa khai quy cách hộp")
            return out
        reasons: list[str] = []
        for price in self._price_candidates(out.component_code, child, reasons):
            cost, note = self._multiply(amount, ln, price, child)
            if cost is None:
                reasons.append(note)
                continue
            out.status, out.amount, out.note = OK, cost, note
            out.price, out.price_unit, out.price_source, out.price_date = price.value, price.unit_name, price.source, price.day
            if price.point is not None:
                record_source(out, price.point)
            if price.source == CHILD_BOM:
                out.child_bom_id = child.id
            return out
        out.reason = reasons[0] if reasons else "Chưa có giá mua"
        if child is not None:
            out.child_bom_id = child.id
        return out

    def _price_candidates(self, code: str, child: BomRow | None, reasons: list[str]):
        """Các đơn giá theo thứ tự ưu tiên; lý do bản con chưa dùng được được ghi vào `reasons`."""
        state = self.prices.get(code)
        if state is not None and state.new is not None and state.new > 0:
            unit_name = (state.p1.unit if state.p1 and state.p1.unit else state.unit) or ""
            unit = self.unit_by_name.get(unit_name.strip().casefold())
            if state.quote is not None:
                yield UnitPrice(state.new, unit, unit_name, QUOTE, state.quote.valid_from, state.quote)
            else:
                yield UnitPrice(state.new, unit, unit_name, PURCHASE, state.p1.date, state.p1)
        if child is not None:
            cost = self.cost_of(child.id)
            if cost is None:
                reasons.append("Định mức bị vòng, không tính được giá")
            elif not cost.is_complete:
                reasons.append(f"Bản định mức của mã này còn thiếu {cost.missing_count} khoản giá")
            elif cost.unit_cost > 0:
                unit = self.units.get(child.base_unit_id)
                yield UnitPrice(cost.unit_cost, unit, unit.name if unit else "", CHILD_BOM)

    def _multiply(self, amount: Decimal, ln, price: UnitPrice, child: BomRow | None) -> tuple[Decimal | None, str]:
        """`(tiền, ghi chú)`, hoặc `(None, lý do)` khi không đổi được đơn vị của lượng sang đơn vị của giá."""
        unit = self.units.get(ln.unit_id or ln.cunit) if (ln.unit_id or ln.cunit) else None
        if unit is None or price.unit is None:
            if price.unit_name and unit is not None:
                return None, f"Giá tính theo {price.unit_name}, không đổi được sang {unit.name}"
            if int(ln.line_role) in CORE_ROLES:
                return None, "Chưa có đơn vị để đối chiếu với giá mua"
            #  Dòng bao bì nạp từ sổ cũ không ghi đơn vị: lượng hiểu theo đơn vị lúc mua, như cụm Giá nguyên vật liệu.
            return amount * price.value, "" if unit is None else f"Giá mua chưa ghi đơn vị, hiểu là {unit.name}"
        density = ln.density if ln.density is not None else (child.density if child else None)
        done = convert(amount, unit, price.unit, Decimal(density) if density is not None else None)
        if done.ok:
            return done.value * price.value, ""
        if unit.category == price.unit.category == UnitCategory.COUNT:
            return amount * price.value, f"Giá mua theo {price.unit.name}, tạm tính 1 {unit.name} bằng 1 {price.unit.name}"
        if done.warning == "missing_density":
            return None, f"Thiếu tỷ trọng để đổi {unit.name} sang {price.unit.name}"
        return None, f"Giá tính theo {price.unit.name}, không đổi được sang {unit.name}"


def _merge_fee(role: int, entered: Decimal | None, lines: list[CostLine]) -> CostFee:
    label = bc.BOM_LINE_ROLE_LABELS[bc.BomLineRole(role)]
    if entered is not None:
        return CostFee(role, label, entered, entered, OK)
    own = [ln for ln in lines if ln.status != EXCLUDED]
    if not own:
        return CostFee(role, label, None, None, "none")
    if all(ln.status == OK for ln in own):
        return CostFee(role, label, sum((ln.amount for ln in own), Decimal(0)), None, OK)
    return CostFee(role, label, None, None, MISSING)
