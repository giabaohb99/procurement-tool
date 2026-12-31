"""Phần *Tính vật tư* của một bản định mức: phải cấp bao nhiêu mỗi thứ cho một số lượng sản xuất (duoc-CR-920, 924).

HÀM CHỈ ĐỌC, chỉ phục vụ phần xem này và tệp Excel xuất từ đó: yêu cầu, đơn hàng sản xuất và kho vẫn gọi `explode_bom` với đúng số cần
làm, không có phần làm thêm. Luật:
  * Mỗi khoản *Hao hụt* là số THÀNH PHẨM phải làm bù. Làm thêm = tổng số lượng x số lần của cách tính: cố định mỗi đợt là 1, mỗi đơn vị
    thành phẩm là số cần làm, phần trăm là một phần trăm số cần làm, mỗi thùng và mỗi hộp là số thùng, số hộp của số cần làm GỐC, làm tròn lên theo quy cách của bản. Tổng chỉ
    làm tròn một lần sau khi cộng. Bản chưa
    khai quy cách thì khoản đó không tính.
  * Vật tư tính bằng `explode_bom` cho (số cần làm + làm thêm), nên *Hao hụt %* của dòng, quy cách thùng và ruột nhiều tầng tự đúng.
  * Khoản cộng thêm của riêng lần tính (`extras`, không lưu) cộng chung với khoản của định mức, phần trăm đều tính trên số cần làm GỐC nên
    không chồng lên nhau. Khoản có `line_role` chỉ cộng cho vật tư tầng một thuộc loại đó: phần trăm tính trên lượng theo định mức.
  * Khoản khai ở định mức của ruột không cộng sang bản này. Dòng chỉ có vai phí không phải vật tư nên không nằm trong kết quả.
"""
import decimal
from collections.abc import Sequence
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

from sqlalchemy import Row, select
from sqlalchemy.orm import Session

from app.core.bom_codes import COST_ROLES, BomWasteBasis
from app.modules.product.model import Product

from .explode import explode_bom
from .explode_types import ExplodedLine
from .formula_access import prune_exploded
from .model import Bom
from .schema_waste import MaterialExtraItem
from .quantity_math import BomOverflow, UnitInfo, guard, load_units, precise_context, round_quantity
from .waste_model import BomWasteItem


def _count_times(basis: int, qty: Decimal, bom: Row) -> Decimal | None:
    """Số lần nhân số lượng của một khoản; `None` khi bản chưa khai quy cách thùng (hộp) mà khoản cần."""
    if basis == BomWasteBasis.PER_RUN:
        return Decimal(1)
    if basis == BomWasteBasis.PER_UNIT:
        return qty
    if basis == BomWasteBasis.PERCENT:
        return qty / 100
    pack = bom.carton_qty if basis == BomWasteBasis.PER_CARTON else bom.box_qty
    return (qty / pack).to_integral_value(rounding=ROUND_CEILING) if pack else None


def calculate_extra(db: Session, bom_id: int, qty: Decimal, extras: Sequence[MaterialExtraItem] = ()) -> tuple[Decimal, UnitInfo | None, list[dict]]:
    """Số thành phẩm làm thêm khi cần `qty`, đơn vị thành phẩm, và từng khoản thành bao nhiêu. Đơn vị phải nguyên thì làm tròn lên."""
    bom = db.execute(select(Bom.carton_qty, Bom.box_qty, Product.stock_unit_id).join(Product, Bom.product_id == Product.id).where(Bom.id == bom_id)).one()
    unit = load_units(db).get(bom.stock_unit_id)
    try:
        with decimal.localcontext(precise_context()):
            own = [(item, True) for item in db.scalars(select(BomWasteItem).where(BomWasteItem.bom_id == bom_id))]
            added = [(item, False) for item in extras if item.line_role is None]
            extra, parts = Decimal(0), []
            for item, from_bom in own + added:
                amount = guard(item.qty * (_count_times(item.basis, qty, bom) or 0))
                extra += amount
                parts.append({"name": item.name, "from_bom": from_bom, "line_role": None, "qty": round_quantity(amount, None), "unit_name": unit.name if unit else ""})
            return round_quantity(guard(extra), unit), unit, parts
    except (decimal.InvalidOperation, decimal.Overflow):
        raise BomOverflow("Số lượng tính ra vượt giới hạn cho phép, kiểm tra lại các khoản hao hụt") from None


def _add_role_extras(db: Session, rows: list[dict], extras: Sequence[MaterialExtraItem]) -> list[dict]:
    """Cộng các khoản riêng cho một loại vật tư vào đúng dòng của nó, trả từng khoản thành bao nhiêu (loại không có trong định mức thì 0)."""
    units, parts = load_units(db), []
    try:
        with decimal.localcontext(precise_context()):
            for item in (i for i in extras if i.line_role is not None):
                total, unit_name = Decimal(0), ""
                for row in rows:
                    if row["level"] != 1 or int(item.line_role) not in row["line_roles"]:
                        continue
                    is_percent = item.basis == BomWasteBasis.PERCENT
                    amount = round_quantity(guard(row["net_qty"] * item.qty / 100 if is_percent else item.qty), units.get(row["unit_id"]))
                    row["qty"] = guard(row["qty"] + amount)
                    row["waste_qty"] += amount
                    if is_percent:
                        row["loss_pct"] += item.qty.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                    total, unit_name = total + amount, row["unit_name"]
                parts.append({"name": item.name, "from_bom": False, "line_role": int(item.line_role), "qty": total, "unit_name": unit_name})
    except (decimal.InvalidOperation, decimal.Overflow):
        raise BomOverflow("Số lượng tính ra vượt giới hạn cho phép, kiểm tra lại các khoản cộng thêm") from None
    return parts


def _line_dict(ln: ExplodedLine, net_qty: Decimal, loss_pct: Decimal, names: dict[int, str]) -> dict:
    return {"level": ln.level, "parent_bom_id": ln.parent_bom_id, "parent_product_code": ln.parent_product_code, "component_id": ln.component_id,
            "component_code": ln.component_code, "component_name": names.get(ln.component_id, ""), "component_text": ln.component_text,
            "line_roles": ln.line_roles, "effective_supplied_by": ln.effective_supplied_by, "unit_id": ln.unit_id, "unit_name": ln.unit_name,
            "qty": ln.qty, "net_qty": net_qty, "waste_qty": ln.qty - net_qty, "loss_pct": loss_pct.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            "warnings": ln.warnings}


def calculate_materials(db: Session, bom_id: int, qty: Decimal, *, with_formula: bool, extras: Sequence[MaterialExtraItem] = ()) -> dict:
    """Vật tư phải cấp để có `qty` đơn vị tồn của mã đầu ra, tính cho cả số làm thêm."""
    extra, unit, parts = calculate_extra(db, bom_id, qty, extras)
    make_qty = qty + extra
    exploded = explode_bom(db, bom_id, make_qty)
    if not with_formula:
        exploded = prune_exploded(db, bom_id, exploded)
    materials = [row for row in zip(exploded.lines, exploded.net_qtys, exploded.loss_pcts, strict=True) if not set(row[0].line_roles) <= set(COST_ROLES)]
    comp_ids = {ln.component_id for ln, _, _ in materials if ln.component_id}
    names = {r.id: r.name for r in db.execute(select(Product.id, Product.name).where(Product.id.in_(comp_ids)))} if comp_ids else {}
    lines = [_line_dict(ln, net, pct, names) for ln, net, pct in materials]
    parts += _add_role_extras(db, lines, extras)
    return {
        "bom_id": bom_id, "qty": qty, "extra_qty": extra, "make_qty": make_qty, "unit_name": unit.name if unit else "",
        "extras": parts,
        "lines": lines,
        "warnings": exploded.warnings,
    }
