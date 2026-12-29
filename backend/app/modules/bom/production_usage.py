"""Bản định mức có đang được sản xuất dùng tới hay không (duoc-CR-921, tính gom cho nhiều bản ở duoc-CR-926).

Đơn hàng sản xuất KHÔNG ghi bản định mức, nên xét theo mã: còn đơn chưa đóng nào có mã mà bản làm ra, hoặc có thành phẩm dùng mã đó
làm ruột (đi ngược lên tối đa 10 tầng qua các bản đang hiệu lực). Đơn chưa duyệt cũng tính. Mỗi tầng một câu truy vấn cho MỌI bản
cần xét, thêm một câu tìm đơn: số truy vấn theo số tầng, không theo số bản, số dòng hay số đơn.
"""
from collections.abc import Iterable
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.production_codes import CLOSED_ORDER_STATUSES
from app.modules.production.model import ProductionOrder, ProductionOrderLine

from .model import Bom, BomLine

MAX_LEVELS = 10


@dataclass
class _Trace:
    """Đường đi ngược của một bản: mọi mã đã gặp, và mã cùng bản của tầng đang xét."""

    seen: set[int]
    product_ids: set[int]
    bom_ids: set[int]


def _run(db: Session, stmt, lock: bool) -> list:
    return list(db.execute(stmt.with_for_update(read=True) if lock else stmt).all())


def _trace_finished_products(db: Session, boms: list[Bom], lock: bool) -> dict[int, set[int]]:
    """`{id bản: mã bản làm ra cùng mọi mã chứa nó}`. Dòng ghim một bản khác của thành phần thì không tính là dùng bản này."""
    traces = {b.id: _Trace({b.product_id}, {b.product_id}, {b.id}) for b in boms}
    active = list(traces.values())
    for _ in range(MAX_LEVELS):
        wanted = {pid for t in active for pid in t.product_ids}
        if not wanted:
            break
        parents: dict[int, list] = {}
        for row in _run(db, select(Bom.id, Bom.product_id, BomLine.component_id, BomLine.component_bom_id)
                        .join(BomLine, BomLine.bom_id == Bom.id)
                        .where(BomLine.component_id.in_(wanted), Bom.status == bc.BomStatus.ACTIVE), lock):
            parents.setdefault(row.component_id, []).append(row)
        for t in active:
            fresh = [r for pid in t.product_ids for r in parents.get(pid, ())
                     if r.product_id not in t.seen and (r.component_bom_id is None or r.component_bom_id in t.bom_ids)]
            t.bom_ids, t.product_ids = {r.id for r in fresh}, {r.product_id for r in fresh}
            t.seen |= t.product_ids
        active = [t for t in active if t.product_ids]
    return {bom_id: t.seen for bom_id, t in traces.items()}


def find_boms_in_production(db: Session, boms: Iterable[Bom], *, lock: bool = False) -> set[int]:
    """Id các bản ĐANG HIỆU LỰC còn đơn hàng sản xuất chưa đóng (chưa hoàn tất, chưa hủy) dùng tới; bản khác không xét.

    `lock` cho đường GHI: đọc khóa chia sẻ nên thấy đơn vừa lưu xong (ảnh chụp của giao dịch lập từ bước xác thực, xem
    `core/row_locking.py`) và chặn đơn mới của các mã đó cho tới khi lưu xong định mức.
    """
    traced = _trace_finished_products(db, [b for b in boms if b.status == bc.BomStatus.ACTIVE], lock)
    wanted = set().union(*traced.values())
    if not wanted:
        return set()
    ordered = {r.product_id for r in _run(
        db, select(ProductionOrderLine.product_id).join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
        .where(ProductionOrderLine.product_id.in_(wanted), ProductionOrder.is_deleted.is_(False),
               ProductionOrder.closed_at.is_(None), ProductionOrder.status.not_in(CLOSED_ORDER_STATUSES)), lock)}
    return {bom_id for bom_id, products in traced.items() if products & ordered}


def is_in_production(db: Session, bom: Bom, *, lock: bool = False) -> bool:
    """Một bản: xem `find_boms_in_production`."""
    return bom.id in find_boms_in_production(db, [bom], lock=lock)
