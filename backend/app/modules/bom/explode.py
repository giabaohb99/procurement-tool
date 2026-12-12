"""Bung lượng của một bản định mức (duoc-CR-814, tệp 01 mục 6.7, plan quyết 9 đến 11, 22, 23).

`explode_bom(db, bom_id, qty, *, levels=None, order_brand_id=None) -> ExplodeResult` — HÀM CHỈ ĐỌC: không ghi, không commit,
không lấy khóa tên, chạy được trong giao dịch của Kho. HỢP ĐỒNG VỚI KHO K2: `app.modules.bom.explode.explode_bom`, đầu ra
`ExplodedLine` (xem `explode_types.py`).

  * `qty` theo ĐƠN VỊ TỒN của mã đầu ra (0 < qty <= 10^9). `levels=1` chỉ trả tầng trực tiếp (Kho K2 chỉ giữ và xuất tầng này);
    `None` là mọi tầng (tối đa 10). `order_brand_id` được nhận và CHƯA DÙNG: hao hụt để trống tính 0 tới Kho K3 (mục 11.6).
  * Bước 1 đổi Q sang `base_unit_id`; 2 đến 4 nhân trước chia sau: theo đầu ra `Q_base x qty x (100 + hao hụt) / (base_qty x 100)`,
    theo thùng / hộp `Q x qty x (100 + hao hụt) / (carton_qty hay box_qty x 100)` (số thùng để lẻ); 5 đổi về đơn vị tồn của thành
    phần (`quantity_math.convert`); 6 cộng theo (bản cha, mã thành phần, bên lo); 7 làm tròn sau khi cộng; 8 lượng sau làm tròn là Q
    của tầng dưới, hao hụt nhân dồn. Nơi làm, mục đích, công ty của tầng dưới lấy của bản CHA.
  * Truy vấn: một câu bản gốc kèm đơn vị tồn, một câu bảng đơn vị, rồi MỖI TẦNG HAI CÂU (dòng của các bản trong tầng; các bản của
    thành phần có mã để chọn bản) — số truy vấn không tăng theo số dòng.
  * Ba trần: lượng vượt 10^15 / lỗi số học -> `BomOverflow`; quá 5.000 dòng đầu ra hay 2.000 bản ở một tầng -> `BomTooLarge`;
    tầng thứ 11 -> `BomTooDeep`. Cả ba là `BomExplodeError`, đường API trả 400.
"""
import decimal
from collections import OrderedDict
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.modules.product.model import Product

from .explode_types import (MAX_DEPTH, MAX_INPUT_QTY, MAX_NODES_PER_TIER, MAX_OUTPUT_LINES, ExplodedLine, ExplodeResult)
from .model import Bom, BomLine
from .pick import _COLS, BomRow, load_bom_rows, row_from, select_bom
from .quantity_math import (BomExplodeError, BomOverflow, BomTooDeep, BomTooLarge, UnitInfo, convert, guard,
                            load_units, precise_context, round_quantity)

HUNDRED = Decimal(100)
_INHERITING = (bc.BomSupplier.CLIENT, bc.BomSupplier.PROCESSOR)
_WARN_TEXT = {
    "pack_qty_zero": "Dòng theo thùng / hộp nhưng quy cách bằng 0, dòng không ra lượng",
    "unit_category_mismatch": "Đơn vị của dòng khác nhóm đơn vị tồn của thành phần, giữ đơn vị của dòng",
    "missing_density": "Thiếu tỷ trọng để đổi thể tích sang khối lượng, giữ đơn vị của dòng",
    "unit_no_factor": "Đơn vị chưa có hệ số quy đổi, giữ đơn vị của dòng",
    "component_no_stock_unit": "Thành phần chưa có đơn vị tồn, giữ đơn vị của dòng",
    "product_no_stock_unit": "Mã được làm ra chưa có đơn vị tồn, dùng nguyên lượng cần làm",
    "unit_missing": "Dòng chưa có đơn vị để đổi, giữ nguyên lượng",
    "pinned_bom_retired": "Bản ghim đã hết hiệu lực và chuỗi thay thế bị đứt, đã chọn theo bản mặc định",
}


class _Node:
    """Một bản được bung ở một tầng cùng lượng Q (theo đơn vị tồn của mã nó làm ra)."""

    __slots__ = ("row", "code", "unit", "qty", "inherited")

    def __init__(self, row: BomRow, code: str, unit: UnitInfo | None, qty: Decimal, inherited: int):
        self.row, self.code, self.unit, self.qty, self.inherited = row, code, unit, qty, inherited


class _Collector:
    def __init__(self):
        self.result = ExplodeResult()
        self._seen: set = set()

    def warn(self, code: str, product_code: str, bom_id: int, line_codes: list[str] | None = None) -> None:
        if line_codes is not None:
            line_codes.append(code)
        key = (code, product_code, bom_id)
        if key not in self._seen:
            self._seen.add(key)
            self.result.warnings.append({"code": code, "message": _WARN_TEXT.get(code, code), "product_code": product_code})


def _load_root(db: Session, bom_id: int, units: dict[int, UnitInfo]):
    r = db.execute(select(*_COLS, Product.code.label("pcode"), Product.stock_unit_id.label("stock_unit_id"))
                   .join(Product, Product.id == Bom.product_id).where(Bom.id == bom_id)).first()
    if r is None:
        raise BomExplodeError("Không tìm thấy bản định mức")
    return row_from(r), r.pcode, units.get(r.stock_unit_id) if r.stock_unit_id else None


def _tier_lines(db: Session, bom_ids: list[int]) -> dict[int, list]:
    stmt = (select(BomLine.id, BomLine.bom_id, BomLine.line_no, BomLine.line_role, BomLine.component_id, BomLine.component_text,
                   BomLine.component_bom_id, BomLine.qty, BomLine.qty_basis, BomLine.unit_id, BomLine.density, BomLine.loss_pct,
                   BomLine.supplied_by, Product.code.label("ccode"), Product.stock_unit_id.label("cunit"),
                   Product.is_stock_item.label("cstock"))
            .outerjoin(Product, Product.id == BomLine.component_id).where(BomLine.bom_id.in_(bom_ids))
            .order_by(BomLine.bom_id, BomLine.line_no, BomLine.id))
    out: dict[int, list] = {i: [] for i in bom_ids}
    for r in db.execute(stmt):
        out[r.bom_id].append(r)
    return out


def _line_amount(node: _Node, line, q_base: Decimal) -> Decimal | None:
    """Bước 2 đến 4. Trả None khi quy cách thùng / hộp bằng 0."""
    factor = HUNDRED + (Decimal(line.loss_pct) if line.loss_pct is not None else Decimal(0))
    qty = Decimal(line.qty)
    if line.qty_basis == bc.BomQtyBasis.PER_OUTPUT:
        return guard(q_base * qty * factor / (Decimal(node.row.base_qty) * HUNDRED))
    pack = node.row.carton_qty if line.qty_basis == bc.BomQtyBasis.PER_CARTON else node.row.box_qty
    if not pack:
        return None
    return guard(node.qty * qty * factor / (Decimal(pack) * HUNDRED))


def _process_node(node: _Node, lines: list, rows_by_product: dict, units: dict, level: int, last: bool, col: _Collector,
                  nxt: list[_Node]) -> None:
    base_unit = units.get(node.row.base_unit_id)
    conv = convert(node.qty, node.unit, base_unit)
    if not conv.ok and conv.warning == "unit_missing":
        col.warn("product_no_stock_unit", node.code, node.row.id)
    elif not conv.ok:
        col.warn(conv.warning, node.code, node.row.id)
    q_base = conv.value
    agg: "OrderedDict[tuple, dict]" = OrderedDict()
    for idx, line in enumerate(lines):
        if line.qty is None:
            continue
        amount = _line_amount(node, line, q_base)
        label = line.ccode or line.component_text
        if amount is None:
            col.warn("pack_qty_zero", label, node.row.id)
            continue
        line_unit = units.get(line.unit_id or line.cunit) if (line.unit_id or line.cunit) else None
        entry_warn: list[str] = []
        pick = None
        if line.component_id is None:
            key, dest, out_unit = ("text", idx), None, line_unit
        else:
            pick = select_bom(rows_by_product.get(line.component_id, []), node.row.processor_id, node.row.purpose,
                              node.row.company_id, line.component_bom_id)
            if pick.warnings:
                col.warn("pinned_bom_retired", line.ccode, node.row.id, entry_warn)
            dest = units.get(line.cunit) if line.cunit else None
            density = line.density if line.density is not None else (pick.row.density if pick.row else None)
            cv = convert(amount, line_unit, dest, Decimal(density) if density is not None else None)
            if cv.ok:
                amount, out_unit = cv.value, dest
            else:
                out_unit = line_unit
                col.warn("component_no_stock_unit" if dest is None else cv.warning, line.ccode, node.row.id, entry_warn)
            key = (line.component_id, line.supplied_by, out_unit.id if out_unit else None, pick.bom_id if pick else None)   # hai dòng ghim hai bản khác nhau là hai dòng
        entry = agg.get(key)
        if entry is None:
            entry = agg[key] = {"line": line, "sum": Decimal(0), "roles": [], "unit": out_unit, "pick": pick, "warn": []}
        entry["sum"] = guard(entry["sum"] + amount)
        if int(line.line_role) not in entry["roles"]:
            entry["roles"].append(int(line.line_role))
        entry["warn"].extend(w for w in entry_warn if w not in entry["warn"])
    for entry in agg.values():
        line, unit, pick = entry["line"], entry["unit"], entry["pick"]
        qty = round_quantity(entry["sum"], unit)
        eff = node.inherited or int(line.supplied_by)
        col.result.lines.append(ExplodedLine(
            level=level, parent_product_id=node.row.product_id, parent_product_code=node.code, parent_bom_id=node.row.id,
            component_id=line.component_id, component_code=line.ccode or "", component_text=line.component_text or "",
            line_roles=entry["roles"], supplied_by=int(line.supplied_by), qty=qty, unit_id=unit.id if unit else None,
            unit_name=unit.name if unit else "", is_stock_item=bool(line.cstock) if line.component_id else False,
            child_bom_id=pick.bom_id if pick else None, effective_supplied_by=eff, warnings=entry["warn"]))
        if len(col.result.lines) > MAX_OUTPUT_LINES:
            raise BomTooLarge("Định mức quá lớn để bung")
        if pick is not None and pick.row is not None and not last:
            nxt.append(_Node(pick.row, line.ccode, unit, qty, eff if eff in _INHERITING else 0))


def explode_bom(db: Session, bom_id: int, qty, *, levels: int | None = None, order_brand_id: int | None = None) -> ExplodeResult:
    """Bung `qty` (đơn vị tồn của mã đầu ra) của bản `bom_id` thành danh sách vật tư từng tầng. `order_brand_id` chưa dùng (Kho K3)."""
    try:
        q = Decimal(str(qty))
    except decimal.InvalidOperation:
        raise BomExplodeError("Lượng cần làm không hợp lệ") from None
    if not q.is_finite() or q <= 0 or q > MAX_INPUT_QTY:
        raise BomExplodeError("Lượng cần làm phải lớn hơn 0 và không quá 1.000.000.000")
    if levels is not None and not 1 <= levels <= MAX_DEPTH:
        raise BomExplodeError(f"Số tầng phải từ 1 đến {MAX_DEPTH}")
    units = load_units(db)
    root, root_code, root_unit = _load_root(db, bom_id, units)
    col = _Collector()
    nodes, level = [_Node(root, root_code, root_unit, q, 0)], 1
    try:
        with decimal.localcontext(precise_context()):
            while nodes and (levels is None or level <= levels):
                if level > MAX_DEPTH:
                    raise BomTooDeep(f"Định mức sâu quá {MAX_DEPTH} tầng, dừng ở tầng {level}")
                if len(nodes) > MAX_NODES_PER_TIER:
                    raise BomTooLarge("Định mức quá lớn để bung")
                by_bom = _tier_lines(db, [n.row.id for n in nodes])
                comps = {ln.component_id for ls in by_bom.values() for ln in ls if ln.component_id}
                rows_by_product = load_bom_rows(db, comps)
                nxt: list[_Node] = []
                for node in nodes:
                    _process_node(node, by_bom[node.row.id], rows_by_product, units, level,
                                  levels is not None and level >= levels, col, nxt)
                nodes, level = nxt, level + 1
    except (decimal.InvalidOperation, decimal.DivisionByZero, decimal.Overflow):
        raise BomOverflow("Lượng tính ra vượt giới hạn cho phép, kiểm tra lại định mức") from None
    return col.result
