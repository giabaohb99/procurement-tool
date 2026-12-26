"""B07 *Các mã cùng ruột* (duoc-CR-915): những định mức đang hiệu lực dùng chung một mã ruột, để gom đơn phối một mẻ.

Ruột đã có mã thì gom theo mã đó; chưa có mã thì theo `same_as_product_id` (*cùng ruột với mã khác*). Chỉ đọc dòng vai RUỘT (8), không trả
nguyên liệu, phụ gia, nên không có gì để che hay ghi dấu *Xem công thức* (duoc-CR-816). Một câu dò nhóm khi có mã đầu vào, một câu đếm, một câu trang.
"""
from fastapi import HTTPException
from sqlalchemy import and_, case, func, or_, select
from sqlalchemy.orm import Session, aliased

from app.core.bom_codes import BomLineRole, BomQtyBasis, BomStatus
from app.core.export_xlsx import MAX_ROWS, Col, check_row_limit
from app.core.sort_order import build_blank_last_order, with_stable_tiebreak
from app.modules.bom.model import Bom, BomLine
from app.modules.catalog.model import Unit
from app.modules.export_log.xlsx_log import finish_xlsx_export
from app.modules.product.item_role_filter import build_search_condition
from app.modules.product.model import Product, ProductBrand
from app.modules.supplier.model import Supplier

Core, BaseUnit = aliased(Product), aliased(Unit)
#  Mã đại diện của nhóm: mã ruột; chưa có mã ruột thì mã được ghi *cùng ruột với*, không ghi thì chính nó.
_GROUP_ID = func.coalesce(BomLine.component_id, BomLine.same_as_product_id, Bom.product_id)
_DIVISOR = case((BomLine.qty_basis == int(BomQtyBasis.PER_CARTON), Bom.carton_qty),
                (BomLine.qty_basis == int(BomQtyBasis.PER_BOX), Bom.box_qty), else_=Bom.base_qty)
_QTY = BomLine.qty / func.nullif(_DIVISOR, 0)
SORT_KEYS = {"core_code": Core.code, "code": Product.code, "name": Product.name, "brand_name": ProductBrand.name,
             "legal_name": Product.legal_name, "qty_per_unit": _QTY, "carton_qty": Bom.carton_qty, "processor_name": Supplier.name}


def _group_condition(db: Session, product_id: int, conds: list):
    """Điều kiện các dòng cùng nhóm ruột với `product_id`, dù đó là mã ruột hay mã dùng ruột."""
    links = db.execute(select(BomLine.component_id, BomLine.same_as_product_id, Bom.product_id).join(Bom, Bom.id == BomLine.bom_id).where(
        *conds, or_(BomLine.component_id == product_id, Bom.product_id == product_id, BomLine.same_as_product_id == product_id))).all()
    cores = {product_id} | {r.component_id for r in links if r.component_id}
    roots = {product_id} | {r.same_as_product_id for r in links if r.same_as_product_id and r.product_id == product_id}
    return or_(BomLine.component_id.in_(cores),
               and_(BomLine.component_id.is_(None), or_(BomLine.same_as_product_id.in_(roots), Bom.product_id.in_(roots))))


def _order(sort_by: str | None, sort_dir: str | None) -> list:
    key, direction = (sort_by or "").strip() or "core_code", (sort_dir or "asc").lower()
    if direction not in ("asc", "desc"):
        raise HTTPException(422, "sort_dir phải là asc hoặc desc")
    if key not in SORT_KEYS:
        raise HTTPException(422, "Khóa xếp không hợp lệ: " + ", ".join(sorted(SORT_KEYS)))
    order = build_blank_last_order(SORT_KEYS[key], direction)
    #  Xếp theo ruột thì trong một ruột xếp tiếp theo mã hàng, các dòng của nhóm đứng liền nhau.
    return with_stable_tiebreak([*order, Product.code.asc()] if key == "core_code" else order, BomLine.id)


TOP_CORES = 10


def _count_cores(db: Session, conds: list) -> dict:
    """Số liệu biểu đồ: mỗi ruột đang nuôi bao nhiêu mã hàng. Một truy vấn."""
    used = func.count(func.distinct(Bom.product_id))
    rows = db.execute(select(_GROUP_ID, Core.code, Core.name, used).select_from(BomLine).join(Bom, Bom.id == BomLine.bom_id)
                      .join(Product, Product.id == Bom.product_id).outerjoin(Core, Core.id == _GROUP_ID).where(*conds)
                      .group_by(_GROUP_ID, Core.code, Core.name).order_by(used.desc(), Core.code, _GROUP_ID)).all()
    return {"cores": len(rows), "shared": sum(1 for r in rows if r[3] > 1),
            "top": [{"core_id": r[0], "code": r[1] or "", "name": r[2] or "", "count": r[3]} for r in rows[:TOP_CORES]]}


def list_same_core(db: Session, bom_cond: list, product_id: int | None, q: str, sort_by, sort_dir, offset: int, limit: int) -> dict:
    """`{total, items}`; không có `product_id` thì mọi nhóm ruột."""
    order = _order(sort_by, sort_dir)
    conds = [Bom.status == int(BomStatus.ACTIVE), BomLine.line_role == int(BomLineRole.INTERMEDIATE), *bom_cond]
    text = q.strip()
    matches_text = [or_(build_search_condition(text), Core.code.contains(text, autoescape=True), Core.name.contains(text, autoescape=True))] if text else []
    charts = _count_cores(db, conds + matches_text)
    if product_id is not None:
        conds.append(_group_condition(db, product_id, conds))
    conds += matches_text

    def joined(stmt):
        return (stmt.select_from(BomLine).join(Bom, Bom.id == BomLine.bom_id).join(Product, Product.id == Bom.product_id)
                .outerjoin(Core, Core.id == _GROUP_ID).where(*conds))

    total = int(db.scalar(joined(select(func.count(BomLine.id)))) or 0)
    stmt = (joined(select(
        BomLine.id, BomLine.component_id, Bom.id.label("bom_id"), Bom.code.label("bom_code"), Bom.is_default, Bom.carton_qty,
        Bom.processor_id, Product.id.label("product_id"), Product.code, Product.name, Product.legal_name, Product.legal_name_id,
        Core.id.label("core_id"), Core.code.label("core_code"), Core.name.label("core_name"), _QTY.label("qty_per_unit"),
        Unit.name.label("unit_name"), BaseUnit.name.label("base_unit_name"), ProductBrand.name.label("brand_name"),
        Supplier.name.label("processor_name")))
        .outerjoin(ProductBrand, ProductBrand.id == Product.brand_id).outerjoin(Supplier, Supplier.id == Bom.processor_id)
        .outerjoin(Unit, Unit.id == BomLine.unit_id).outerjoin(BaseUnit, BaseUnit.id == Bom.base_unit_id)
        .order_by(*order).offset(offset).limit(limit))
    items = []
    for r in db.execute(stmt).mappings():
        row = {k: ("" if v is None and k.endswith("_name") else v) for k, v in r.items()}
        row["has_core_code"] = row.pop("component_id") is not None
        row["is_default"] = bool(r["is_default"])
        row["qty_per_unit"] = None if r["qty_per_unit"] is None else round(float(r["qty_per_unit"]), 6)
        items.append(row)
    return {"total": total, "items": items, "charts": charts}


COLUMNS = [
    Col("core_code", "Mã ruột", width=18), Col("core_name", "Tên ruột", width=30), Col("has_core_code", "Ruột đã có mã", kind="bool", width=14),
    Col("code", "Mã hàng", width=18), Col("name", "Tên hàng", width=32), Col("brand_name", "Thương hiệu", width=16),
    Col("legal_name", "Tên pháp lý", width=28), Col("qty_per_unit", "Lượng ruột", kind="qty", width=14),
    Col("unit_name", "Đơn vị", width=10), Col("base_unit_name", "Tính cho 1", width=12),
    Col("carton_qty", "Quy cách thùng", kind="int", width=14), Col("processor_name", "Nơi làm", width=26), Col("bom_code", "Định mức", width=22),
]


def export_same_core(db: Session, user, bom_cond: list, product_id: int | None, q: str, sort_by, sort_dir):
    result = list_same_core(db, bom_cond, product_id, q, sort_by, sort_dir, 0, MAX_ROWS)
    check_row_limit(result["total"])
    return finish_xlsx_export(db, user, "bom", "ma-cung-ruot", COLUMNS, result["items"], "Cung ruot",
                              {"product_id": product_id, "q": q.strip(), "sort_by": sort_by, "sort_dir": sort_dir})
