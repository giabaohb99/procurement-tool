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
    Lọc trước bằng tổng số gửi và tổng số đã nhận / hao hụt theo phiếu (một truy vấn gộp mỗi phía), rồi mới đọc dòng của các
    phiếu còn hàng (N-e): phiếu đã nhận đủ không phải nạp vào bộ nhớ.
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
    sent = dict(db.query(StockDocLine.doc_id, func.sum(StockDocLine.qty))
                .filter(StockDocLine.doc_id.in_(send_filter.statement)).group_by(StockDocLine.doc_id).all())
    if not sent:
        return []
    received = dict(_posted(db.query(StockDoc.source_id, func.sum(StockDocLine.qty)))
                    .join(StockDocLine, StockDocLine.doc_id == StockDoc.id)
                    .filter(StockDoc.warehouse_id.in_(transit_sub_ids), StockDoc.source_type == int(StockSourceType.STOCK_DOC),
                            StockDoc.source_id.in_(list(sent)))
                    .group_by(StockDoc.source_id).all())
    open_ids = [d for d, q in sent.items() if Decimal(str(q or 0)) > Decimal(str(received.get(d) or 0))]
    if not open_ids:
        return []
    sends = (db.query(StockDoc).filter(StockDoc.id.in_(open_ids))
             .order_by(StockDoc.doc_date.desc(), StockDoc.id.desc()).all())
    send_ids = [d.id for d in sends]
    out_docs = _posted(db.query(StockDoc.id, StockDoc.source_id)).filter(
        StockDoc.warehouse_id.in_(transit_sub_ids), StockDoc.source_type == int(StockSourceType.STOCK_DOC),
        StockDoc.source_id.in_(send_ids)).all()
    source_of = {doc_id: src for doc_id, src in out_docs}
    line_query = db.query(StockDocLine).filter(StockDocLine.doc_id.in_(send_ids + list(source_of)))
    if product_id is not None:
        line_query = line_query.filter(StockDocLine.product_id == product_id)
    remaining: dict[int, dict[tuple, Decimal]] = defaultdict(lambda: defaultdict(lambda: ZERO))
    for line in line_query.all():
        if line.doc_id in source_of:
            key = (line.product_id, line.brand_id, int(line.condition or 1), int(line.owner_type or 1))
            remaining[source_of[line.doc_id]][key] -= Decimal(str(line.qty or 0))
        else:
            key = (line.product_id, line.to_brand_id if line.to_brand_id is not None else line.brand_id,
                   int(line.to_condition or line.condition or 1), int(line.owner_type or 1))
            remaining[line.doc_id][key] += Decimal(str(line.qty or 0))
    today = today or vn_today()
    result = []
    for doc in sends:
        lines = [OpenLine(p, b, c, o, q) for (p, b, c, o), q in remaining.get(doc.id, {}).items() if q > 0]
        if not lines:
            continue
        from_site = tree.site_of(doc.warehouse_id)
        to_site = tree.site_of(doc.dest_warehouse_id) if doc.dest_warehouse_id else None
        result.append(OpenTransit(doc=doc, from_site_id=from_site.id if from_site else None,
                                  to_site_id=to_site.id if to_site else None, days=(today - doc.doc_date).days, lines=lines))
    return result
