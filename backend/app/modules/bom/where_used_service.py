"""Tra ngược MỘT tầng: mã X đang nằm trong định mức nào (T6, báo cáo B06, duoc-CR-814). Nhiều tầng là việc của P9
(dùng lại chiều lên của `cycle_check`).

Mặc định chỉ bản đang hiệu lực (3); tùy chọn chỉ bản mặc định, một nơi làm. Phân trang 50, xếp theo mã sản phẩm rồi `id`. Hai
truy vấn cố định: một câu đếm, một câu trang (nối bản, mã được làm ra, nơi làm, đơn vị: BE-8 duoc-CR-824).
"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.modules.catalog.model import Unit
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .formula_access import hidden_line_condition
from .model import Bom, BomLine

PAGE_SIZE = 50
MAX_PAGE_SIZE = 200


def count_where_used(db: Session, component_id: int, scope_cond=None, *, with_formula: bool) -> int:
    """Số dòng của bản ĐANG HIỆU LỰC có dùng mã, bằng `total` mặc định của `where_used` (thẻ đóng ở trang mã, duoc-CR-897)."""
    stmt = (select(func.count(BomLine.id)).join(Bom, Bom.id == BomLine.bom_id)
            .where(BomLine.component_id == component_id, Bom.status == int(bc.BomStatus.ACTIVE)))
    if scope_cond is not None:
        stmt = stmt.where(scope_cond)
    if not with_formula:
        stmt = stmt.where(~hidden_line_condition())
    return int(db.execute(stmt).scalar() or 0)


def where_used(db: Session, component_id: int, *, scope_cond=None, statuses=None, default_only: bool = False,
               processor_id: int | None = None, offset: int = 0, limit: int = PAGE_SIZE, with_formula: bool) -> dict:
    """`{total, items}`. `scope_cond` (nếu có) là điều kiện phạm vi trên `Bom` do controller lấy từ `scope_condition`."""
    conds = [BomLine.component_id == component_id, Bom.status.in_(tuple(statuses) if statuses else (int(bc.BomStatus.ACTIVE),))]
    if default_only:
        conds.append(Bom.is_default.is_(True))
    if processor_id is not None:
        conds.append(Bom.processor_id.is_(None) if processor_id == 0 else Bom.processor_id == processor_id)
    if scope_cond is not None:
        conds.append(scope_cond)
    if not with_formula:
        conds.append(~hidden_line_condition())
    base = select(BomLine.id).join(Bom, Bom.id == BomLine.bom_id).where(*conds)
    total_query = select(func.count()).select_from(base.subquery())
    stmt = (select(Bom.id.label("bom_id"), Bom.code, Bom.product_id, Bom.product_code, Product.name.label("product_name"),
                   Bom.version_no, Bom.status, Bom.is_default, Bom.processor_id, Bom.purpose,
                   BomLine.id.label("line_id"), BomLine.line_no, BomLine.line_role, BomLine.qty, BomLine.qty_basis,
                   BomLine.unit_id, BomLine.supplied_by, Supplier.name.label("processor_name"), Unit.name.label("unit_name"))
            .join(BomLine, BomLine.bom_id == Bom.id).join(Product, Product.id == Bom.product_id)
            .outerjoin(Supplier, Supplier.id == Bom.processor_id).outerjoin(Unit, Unit.id == BomLine.unit_id)
            .where(*conds).order_by(Bom.product_code, Bom.id, BomLine.id).offset(offset).limit(min(limit, MAX_PAGE_SIZE)))
    total = db.execute(total_query).scalar() or 0
    items = [{"bom_id": r.bom_id, "bom_code": r.code, "product_id": r.product_id, "product_code": r.product_code,
              "product_name": r.product_name, "version_no": r.version_no, "status": r.status,
              "status_label": bc.BOM_STATUS_SET.label_of(str(r.status)), "is_default": bool(r.is_default),
              "processor_id": r.processor_id, "purpose": r.purpose, "line_id": r.line_id, "line_no": r.line_no,
              "line_role": r.line_role, "line_role_label": bc.BOM_LINE_ROLE_SET.label_of(str(r.line_role)),
              "qty": r.qty, "qty_basis": r.qty_basis, "unit_id": r.unit_id, "supplied_by": r.supplied_by,
              "processor_name": r.processor_name or "", "unit_name": r.unit_name or ""}
             for r in db.execute(stmt)]
    return {"total": int(total), "items": items}
