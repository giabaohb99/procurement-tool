"""Bản định mức đã từng được sản xuất dùng tới hay chưa (duoc-CR-937), để quyết có cho sửa nhãn thẳng trên bản đang hiệu lực không.

Đơn hàng sản xuất KHÔNG ghi bản định mức, nên xét theo mã: có đơn nào (kể cả đã hoàn tất, trừ đơn hủy và đơn đã xóa) của mã mà bản làm
ra, hoặc của thành phẩm dùng mã đó làm ruột (đi ngược lên tối đa 10 tầng qua các bản đang hiệu lực). Mỗi tầng một câu truy vấn cho MỌI
bản cần xét, thêm một câu tìm đơn: số truy vấn theo số tầng, không theo số bản hay số đơn.
"""
from collections.abc import Iterable
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.production_codes import ProductionOrderStatus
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


def find_used_boms(db: Session, boms: Iterable[Bom], *, lock: bool = False) -> set[int]:
    """Id các bản đã có đơn hàng sản xuất dùng tới. `lock` cho đường GHI: thấy cả đơn vừa lưu xong và chặn đơn mới tới khi ghi xong."""
    traced = _trace_finished_products(db, list(boms), lock)
    wanted = set().union(*traced.values())
    if not wanted:
        return set()
    ordered = {r.product_id for r in _run(
        db, select(ProductionOrderLine.product_id).join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
        .where(ProductionOrderLine.product_id.in_(wanted), ProductionOrder.is_deleted.is_(False),
               ProductionOrder.status != int(ProductionOrderStatus.CANCELLED)), lock)}
    return {bom_id for bom_id, products in traced.items() if products & ordered}
