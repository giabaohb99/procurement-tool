"""Hàng đang vận chuyển giữa hai kho vật lý (bao-CR-810 phần A, plan mục 4.2): đọc phiếu gửi còn hàng trên đường.

Quy ước dữ liệu (cụm c sẽ lập phiếu theo đúng quy ước này):
- **Phiếu gửi**: phiếu chuyển đã xác nhận, kho đi là kho con của kho vật lý, kho nhận (`to_warehouse_id`) là kho con của
  Đang vận chuyển, `dest_warehouse_id` là kho vật lý (hoặc kho con) đến.
- **Phiếu nhận / phiếu hao hụt**: phiếu đã xác nhận có kho đi (`warehouse_id`) là kho con của Đang vận chuyển, chứng từ gốc
  `source_type` = phiếu kho, `source_id` = id phiếu gửi.
- Phiếu đã hủy và phiếu hủy (`reverses_doc_id`) không tính.
Số còn trên đường của một dòng = số gửi − số đã nhận, hao hụt theo cùng mã, thương hiệu, tình trạng, chủ hàng.
"""
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.stock_codes import StockDocStatus, StockDocType, StockSourceType, WarehouseType
from app.core.vn_time import vn_today

from .model import StockDoc, StockDocLine
from .warehouse_tree import WarehouseTree

ZERO = Decimal("0")


@dataclass
class OpenLine:
    product_id: int
    brand_id: int | None
    condition: int
    owner_type: int
    qty: Decimal            # còn trên đường


@dataclass
class OpenTransit:
    doc: StockDoc
    from_site_id: int | None
    to_site_id: int | None
    days: int
    lines: list[OpenLine] = field(default_factory=list)

    @property
    def qty(self) -> Decimal:
        return sum((ln.qty for ln in self.lines), ZERO)


def _posted(query):
    return query.filter(StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None))


def open_transits(db: Session, tree: WarehouseTree, *, product_id: int | None = None, company_id: int | None = None,
                  today: date | None = None, scope=None) -> list[OpenTransit]:
    """Các phiếu gửi còn hàng trên đường, mới nhất trước.

    `scope`: điều kiện phạm vi trên `StockDoc` của người xem (bản rà cụm a, C3); `None` là không lọc (việc nội bộ của máy).
    Số gửi và số đã nhận / hao hụt gộp trong SQL theo (phiếu gửi, mã, thương hiệu, tình trạng, chủ hàng) (N2-3 bản rà vòng 2): một
    dòng còn thiếu vẫn hiện dù tổng phiếu đã đủ; không phải nạp từng dòng phiếu vào bộ nhớ (N-e). Luật cấm nhận vượt số gửi của từng
    dòng làm ở cụm (c).
    """
    transit_sub_ids = [sub.id for site in tree.system_sites if int(site.warehouse_type or 0) == int(WarehouseType.TRANSIT)
                       for sub in tree.subs_of.get(site.id, [])]
    if not transit_sub_ids:
        return []
    send_filter = _posted(db.query(StockDoc.id)).filter(StockDoc.doc_type == int(StockDocType.TRANSFER),
                                                        StockDoc.to_warehouse_id.in_(transit_sub_ids),
                                                        StockDoc.warehouse_id.notin_(transit_sub_ids))
    if company_id is not None:
        send_filter = send_filter.filter(StockDoc.company_id == company_id)
    if scope is not None:
        send_filter = send_filter.filter(scope)
    L = StockDocLine
    #  Khóa phía nhận giống hệt `posting_service._line_key(receiving=True)`: to_brand_id, to_condition (0 = Bình thường).
    sent_key = (L.doc_id, L.product_id, L.to_brand_id, func.coalesce(func.nullif(L.to_condition, 0), 1),
                func.coalesce(func.nullif(L.owner_type, 0), 1))
    sent_query = db.query(*sent_key, func.sum(L.qty)).filter(L.doc_id.in_(send_filter.statement))
    if product_id is not None:
        sent_query = sent_query.filter(L.product_id == product_id)
    remaining: dict[int, dict[tuple, Decimal]] = defaultdict(lambda: defaultdict(lambda: ZERO))
    for doc_id, pid, brand, cond, owner, qty in sent_query.group_by(*sent_key).all():
        remaining[doc_id][(pid, brand, int(cond), int(owner))] += Decimal(str(qty or 0))
    if not remaining:
        return []
    recv_key = (StockDoc.source_id, L.product_id, L.brand_id, func.coalesce(func.nullif(L.condition, 0), 1),
                func.coalesce(func.nullif(L.owner_type, 0), 1))
    recv_query = (_posted(db.query(*recv_key, func.sum(L.qty))).join(L, L.doc_id == StockDoc.id)
                  .filter(StockDoc.warehouse_id.in_(transit_sub_ids), StockDoc.source_type == int(StockSourceType.STOCK_DOC),
                          StockDoc.source_id.in_(list(remaining))))
    if product_id is not None:
        recv_query = recv_query.filter(L.product_id == product_id)
    for src, pid, brand, cond, owner, qty in recv_query.group_by(*recv_key).all():
        remaining[src][(pid, brand, int(cond), int(owner))] -= Decimal(str(qty or 0))
    open_ids = [d for d, keys in remaining.items() if any(q > 0 for q in keys.values())]
    if not open_ids:
        return []
    sends = (db.query(StockDoc).filter(StockDoc.id.in_(open_ids))
             .order_by(StockDoc.doc_date.desc(), StockDoc.id.desc()).all())
    today = today or vn_today()
    result = []
    for doc in sends:
        lines = [OpenLine(p, b, c, o, q) for (p, b, c, o), q in remaining[doc.id].items() if q > 0]
        from_site = tree.site_of(doc.warehouse_id)
        to_site = tree.site_of(doc.dest_warehouse_id) if doc.dest_warehouse_id else None
        result.append(OpenTransit(doc=doc, from_site_id=from_site.id if from_site else None,
                                  to_site_id=to_site.id if to_site else None, days=(today - doc.doc_date).days, lines=lines))
    return result
