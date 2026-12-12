"""Danh sách định mức (lõi báo cáo B05, duoc-CR-814): lọc, xếp TẠI MÁY CHỦ theo luật mục 8 của quy ước đặt tên.

Nhận `query` đã qua `apply_scope` (controller làm). Số truy vấn cố định bất kể số dòng của trang: đếm, trang, bốn truy vấn tên
(mã, nơi làm, công ty, đơn vị), một truy vấn gom số dòng và số dòng chưa có mã.

Xếp: ô trống xuống cuối cả hai chiều, khóa phụ `id` (`core/sort_order.py`); `status` xếp theo số (1 đến 4 chính là dòng đời: Nháp, Chờ
duyệt, Hiệu lực, Hết hiệu lực). Khóa xếp lạ là 422 (không âm thầm bỏ qua như `apply_sort`).
"""
from fastapi import HTTPException
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.sort_order import build_blank_last_order, with_stable_tiebreak
from app.modules.catalog.model import Unit
from app.modules.company.model import Company
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .model import Bom, BomLine
from .serializer import bom_out

SORT_KEYS = {"updated_at": Bom.updated_at, "code": Bom.code, "product_code": Bom.product_code, "status": Bom.status,
             "valid_from": Bom.valid_from, "version_no": Bom.version_no}
MIN_SEARCH_CHARS = 2
SHARED_PROCESSOR = 0          # `processor_id=0` trong bộ lọc nghĩa là nơi làm DÙNG CHUNG (trống)


def sort_clauses(sort_by: str | None, sort_dir: str | None) -> list:
    """ORDER BY theo khóa; trống thì `updated_at` giảm dần. Khóa lạ 422."""
    direction = (sort_dir or "desc").lower()
    if direction not in ("asc", "desc"):
        raise HTTPException(422, "sort_dir phải là asc hoặc desc")
    key = (sort_by or "").strip() or "updated_at"
    if key not in SORT_KEYS:
        raise HTTPException(422, "Khóa xếp không hợp lệ: " + ", ".join(sorted(SORT_KEYS)))
    if not sort_by:
        direction = "desc"
    return with_stable_tiebreak(build_blank_last_order(SORT_KEYS[key], direction), Bom.id)


def apply_filters(query, *, product_id=None, statuses=None, processor_id=None, purpose=None, company_id=None, is_default=None,
                  q: str = ""):
    if product_id is not None:
        query = query.filter(Bom.product_id == product_id)
    if statuses:
        query = query.filter(Bom.status.in_(statuses))
    if processor_id is not None:
        query = query.filter(Bom.processor_id.is_(None) if processor_id == SHARED_PROCESSOR else Bom.processor_id == processor_id)
    if purpose is not None:
        query = query.filter(Bom.purpose == purpose)
    if company_id is not None:
        query = query.filter(Bom.company_id == company_id)
    if is_default is not None:
        query = query.filter(Bom.is_default.is_(is_default))
    text = (q or "").strip()
    if len(text) >= MIN_SEARCH_CHARS:
        like = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        query = query.filter(or_(Bom.code.like(like, escape="\\"), Bom.product_code.like(like, escape="\\")))
    return query


def _names(db: Session, model, ids: set[int]) -> dict[int, str]:
    return {r.id: r.name for r in db.execute(select(model.id, model.name).where(model.id.in_(ids)))} if ids else {}


def list_boms(db: Session, query, sort_by: str | None, sort_dir: str | None, offset: int, limit: int) -> dict:
    """`{total, items}` của trang. `query` là truy vấn Bom đã lọc phạm vi và bộ lọc."""
    order = sort_clauses(sort_by, sort_dir)
    total = query.count()
    rows = query.order_by(*order).offset(offset).limit(limit).all()
    ids = [b.id for b in rows]
    counts: dict[int, tuple[int, int]] = {}
    if ids:
        unnamed = case((BomLine.component_id.is_(None) & (BomLine.supplied_by != bc.BomSupplier.PROCESSOR), 1), else_=0)
        counts = {r.bom_id: (int(r.n), int(r.u or 0)) for r in db.execute(
            select(BomLine.bom_id, func.count(BomLine.id).label("n"), func.sum(unnamed).label("u"))
            .where(BomLine.bom_id.in_(ids)).group_by(BomLine.bom_id))}
    products = _names(db, Product, {b.product_id for b in rows})
    suppliers = _names(db, Supplier, {b.processor_id for b in rows if b.processor_id})
    companies = _names(db, Company, {b.company_id for b in rows if b.company_id})
    units = _names(db, Unit, {b.base_unit_id for b in rows})
    items = [bom_out(b, product_name=products.get(b.product_id, ""), processor_name=suppliers.get(b.processor_id, ""),
                     unit_name=units.get(b.base_unit_id, ""), company_name=companies.get(b.company_id, ""),
                     line_count=counts.get(b.id, (0, 0))[0], unnamed_line_count=counts.get(b.id, (0, 0))[1]) for b in rows]
    return {"total": total, "items": items}
