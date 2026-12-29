"""Dựng JSON trả về của định mức (duoc-CR-814): số truy vấn CỐ ĐỊNH, không tăng theo số dòng.

Số kèm nhãn (R2): `status` + `status_label`... Công thức (dòng) chỉ trả ở chi tiết một bản và thẻ sản phẩm, mà cả hai đều đã gác
`bom.read` (thẻ bỏ dòng khi thiếu quyền).
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.audit import resolve_actor
from app.modules.company.model import Company
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .formula_access import split_formula_lines
from .lines_signature import lines_signature
from .model import Bom, BomLine
from .production_usage import is_in_production
from .quantity_math import load_units
from .warnings import collect_bom_warnings


def _date(value) -> str | None:
    return value.isoformat() if value else None


def bom_out(b: Bom, *, product_name: str = "", processor_name: str = "", unit_name: str = "", company_name: str = "",
            line_count: int = 0, unnamed_line_count: int = 0, in_production: bool = False) -> dict:
    """Đầu phiếu một bản. `unnamed_line_count` = số dòng chưa có mã (không tính dòng nơi gia công lo): việc cần bổ sung."""
    return {
        "id": b.id, "code": b.code, "product_id": b.product_id, "product_code": b.product_code, "product_name": product_name,
        "version_no": b.version_no, "replaces_bom_id": b.replaces_bom_id,
        "status": b.status, "status_label": bc.BOM_STATUS_SET.label_of(str(b.status)), "is_default": bool(b.is_default),
        "processor_id": b.processor_id, "processor_name": processor_name,
        "carton_qty": b.carton_qty, "box_qty": b.box_qty, "base_qty": b.base_qty,
        "base_unit_id": b.base_unit_id, "base_unit_name": unit_name, "density": b.density,
        "purpose": b.purpose, "purpose_label": bc.BOM_PURPOSE_SET.label_of(str(b.purpose)),
        "company_id": b.company_id, "company_name": company_name,
        "valid_from": _date(b.valid_from), "valid_to": _date(b.valid_to), "note": b.note,
        "line_count": line_count, "unnamed_line_count": unnamed_line_count,
        "in_production": in_production,         # bản hiệu lực còn đơn sản xuất mở: không sửa thẳng (duoc-CR-921, 926)
        "created_at": b.created_at, "updated_at": b.updated_at,
        "updated_by": b.updated_by,
    }


def line_out(ln: BomLine, *, component_name: str = "", unit_name: str = "", same_as_product_code: str = "",
             same_as_product_name: str = "", component_bom_code: str = "") -> dict:
    return {
        "id": ln.id, "bom_id": ln.bom_id, "line_no": ln.line_no,
        "line_role": ln.line_role, "line_role_label": bc.BOM_LINE_ROLE_SET.label_of(str(ln.line_role)),
        "component_id": ln.component_id, "component_code": ln.component_code, "component_name": component_name,
        "component_text": ln.component_text, "component_bom_id": ln.component_bom_id,
        "qty": ln.qty, "qty_basis": ln.qty_basis, "qty_basis_label": bc.BOM_QTY_BASIS_SET.label_of(str(ln.qty_basis)),
        "unit_id": ln.unit_id, "unit_name": unit_name, "density": ln.density, "loss_pct": ln.loss_pct,
        "supplied_by": ln.supplied_by, "supplied_by_label": bc.BOM_SUPPLIER_SET.label_of(str(ln.supplied_by)),
        "same_as_product_id": ln.same_as_product_id, "note": ln.note,
        "same_as_product_code": same_as_product_code, "same_as_product_name": same_as_product_name,   # duoc-CR-824 BE-10
        "component_bom_code": component_bom_code,
    }


def serialize_lines(db: Session, lines: list[BomLine]) -> list[dict]:
    """Dòng kèm tên thành phần, tên đơn vị, mã / tên mã cùng ruột, mã bản ghim: bốn truy vấn gom, không tăng theo số dòng."""
    prod_ids = {ln.component_id for ln in lines if ln.component_id} | {ln.same_as_product_id for ln in lines if ln.same_as_product_id}
    prods = {r.id: (r.code, r.name) for r in db.execute(select(Product.id, Product.code, Product.name)
                                                          .where(Product.id.in_(prod_ids)))} if prod_ids else {}
    pin_ids = {ln.component_bom_id for ln in lines if ln.component_bom_id}
    pins = {r.id: r.code for r in db.execute(select(Bom.id, Bom.code).where(Bom.id.in_(pin_ids)))} if pin_ids else {}
    units = load_units(db)
    return [line_out(ln, component_name=prods.get(ln.component_id, ("", ""))[1],
                     unit_name=units[ln.unit_id].name if ln.unit_id in units else "",
                     same_as_product_code=prods.get(ln.same_as_product_id, ("", ""))[0],
                     same_as_product_name=prods.get(ln.same_as_product_id, ("", ""))[1],
                     component_bom_code=pins.get(ln.component_bom_id, "")) for ln in lines]


def serialize_bom_detail(db: Session, bom: Bom, extra_warnings: list[dict] | None = None, *, with_formula: bool) -> dict:
    """Một bản kèm dòng và cảnh báo (B04 một tầng): số truy vấn cố định bất kể số dòng.

    `with_formula` = người nhận có `bom_formula.read`. Thiếu thì bỏ dòng công thức, tỷ trọng, và mọi số đếm, cảnh báo tính từ dòng đó;
    `formula_hidden` báo là bản có phần đang giấu. Không có giá trị mặc định để nơi gọi mới không quên hỏi quyền (duoc-CR-927).
    """
    lines = list(db.execute(select(BomLine).where(BomLine.bom_id == bom.id).order_by(BomLine.line_no, BomLine.id)).scalars())
    signature = lines_signature(lines)          # tính trên ĐỦ dòng: khóa lạc quan phải thấy cả thay đổi ở phần đang giấu
    hidden: list[BomLine] = []
    if not with_formula:
        lines, hidden = split_formula_lines(db, lines)
    product_name = db.execute(select(Product.name).where(Product.id == bom.product_id)).scalar() or ""
    proc_name = (db.execute(select(Supplier.name).where(Supplier.id == bom.processor_id)).scalar() or "") if bom.processor_id else ""
    comp_name = (db.execute(select(Company.name).where(Company.id == bom.company_id)).scalar() or "") if bom.company_id else ""
    unit = load_units(db).get(bom.base_unit_id)
    unnamed = sum(1 for ln in lines if ln.component_id is None and ln.supplied_by != bc.BomSupplier.PROCESSOR)
    out = bom_out(bom, product_name=product_name, processor_name=proc_name, unit_name=unit.name if unit else "",
                  company_name=comp_name, line_count=len(lines), unnamed_line_count=unnamed,
                  in_production=is_in_production(db, bom))
    out["updated_by_name"] = resolve_actor(db, bom.updated_by) if bom.updated_by else ""     # duoc-CR-824 BE-2
    out["lines_signature"] = signature
    out["formula_hidden"] = bool(hidden)
    if not with_formula:
        out["density"] = None
    out["lines"] = serialize_lines(db, lines)
    out["warnings"] = collect_bom_warnings(db, bom, lines) + (extra_warnings or [])
    return out
