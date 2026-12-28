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


#  Phiếu nhận, phiếu hao hụt của một phiếu gửi CHỈ là phiếu chuyển / phiếu xuất (bản rà phần A, C2): phiếu điều chỉnh giá trị ở
#  Đang vận chuyển có chứng từ gốc là phiếu gửi KHÔNG phải phiếu nhận.
FOLLOWUP_TYPES = (int(StockDocType.TRANSFER), int(StockDocType.ISSUE))


def _locked(query, lock: bool):
    """`lock=True` (đã khóa đầu phiếu gửi, đang ghi): đọc có khóa chia sẻ để thấy dữ liệu MỚI NHẤT đã commit. Ở MySQL REPEATABLE
    READ câu đọc thường sau khóa vẫn đọc ảnh lập từ câu đọc đầu giao dịch, nên số đếm có thể cũ (bản rà phần A, C1).

    Khóa chia sẻ khóa cả khoảng trống chỉ mục bên cạnh: hai lượt ghi khác chuyến chặn câu chèn của nhau rồi kẹt (1213). Vì vậy
    chỉ dùng khi giao dịch đã đọc gì đó TRƯỚC khóa đầu phiếu gửi; xem `_count_lock`. Ba đường ghi vẫn bắt lỗi kẹt khóa và chạy
    lại cả lượt (`posting_service.is_lock_conflict`), K1 đến K3.
    `populate_existing()` ghi đè thay đổi chưa đẩy của đối tượng đọc lại (phiên `autoflush=False`): chỉ gọi SAU `flush` (K6)."""
    return query.with_for_update(read=True).populate_existing() if lock else query


_FRESH_KEY = "transit_send_locked_first"


def _count_lock(db: Session, send_id: int, lock: bool) -> bool:
    """Câu đếm của chuyến `send_id` có cần đọc có khóa không. Khóa đầu phiếu gửi là câu ĐẦU TIÊN của giao dịch đang mở (đường
    *Nhận hàng*) thì không: MySQL lập ảnh đọc ở câu đọc thường đầu tiên, tức sau khi đã giữ khóa, và mọi đường đổi số của chuyến
    (nhận, hao hụt, điều chỉnh giá trị, hủy) đều giữ khóa đó tới lúc commit, nên đọc thường đã thấy đủ."""
    if not lock:
        return False
    transaction, locked_id = db.info.get(_FRESH_KEY, (None, None))
    return transaction is None or transaction is not db.get_transaction() or locked_id != send_id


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
                  .filter(StockDoc.warehouse_id.in_(transit_sub_ids), StockDoc.doc_type.in_(FOLLOWUP_TYPES),
                          StockDoc.source_type == int(StockSourceType.STOCK_DOC),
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


# ── Chuyển hai bước: số và tiền còn lại của từng dòng gửi (phase-02 mục 4, 5.5) ──────────────────────

@dataclass
class SendLineState:
    """Một dòng của phiếu gửi: đã gửi, đã nhận (dùng được / lỗi), hao hụt, còn phải nhận và giá trị còn lại ở Đang vận chuyển."""

    line: StockDocLine
    sent: Decimal
    received: Decimal = ZERO
    defect: Decimal = ZERO
    lost: Decimal = ZERO
    value_in: Decimal = ZERO       # phần vào tồn của các phiếu điều chỉnh giá trị trỏ dòng này
    value_out: Decimal = ZERO      # giá trị đã chuyển ra bằng phiếu nhận, phiếu hao hụt

    @property
    def remaining(self) -> Decimal:
        return self.sent - self.received - self.defect - self.lost

    @property
    def remaining_value(self) -> Decimal:
        return _dec(self.line.amount) + self.value_in - self.value_out


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO


def is_send_doc(doc: StockDoc | None) -> bool:
    """Phiếu gửi = phiếu chuyển mã 3 và KHÔNG phải phiếu hủy (mục 4, bản rà C2)."""
    from app.core.stock_codes import TransferKind

    return (doc is not None and int(doc.doc_type) == int(StockDocType.TRANSFER) and doc.reverses_doc_id is None
            and int(doc.transfer_kind or 0) == int(TransferKind.SEND))


def lock_send_doc(db: Session, send_id: int) -> StockDoc | None:
    """`SELECT ... FOR UPDATE` đầu phiếu gửi: chỗ khóa chung của đường nhận, đường hủy và luật 23 (mục 6, bản rà C3).
    Là câu đầu tiên của giao dịch thì ghi nhớ lại, để câu đếm sau đó khỏi khóa khoảng trống chỉ mục (`_count_lock`)."""
    first_statement = not db.in_transaction()
    send = db.query(StockDoc).filter(StockDoc.id == send_id).with_for_update().populate_existing().first()
    if first_statement:
        db.info[_FRESH_KEY] = (db.get_transaction(), send_id)
    return send


def followup_docs(db: Session, send: StockDoc, *, exclude_doc_id: int | None = None, lock: bool = False) -> list[StockDoc]:
    """Phiếu nhận, phiếu hao hụt ĐANG HIỆU LỰC của một phiếu gửi: phiếu chuyển / phiếu xuất đã xác nhận, không phải phiếu hủy,
    chứng từ gốc là phiếu gửi và đi ra khỏi kho con Đang vận chuyển. Theo thứ tự xác nhận. `lock`: xem `_locked`."""
    from .warehouse_tree import is_transit_sub

    query = _posted(db.query(StockDoc)).filter(StockDoc.source_type == int(StockSourceType.STOCK_DOC),
                                               StockDoc.source_id == send.id, StockDoc.doc_type.in_(FOLLOWUP_TYPES))
    if exclude_doc_id is not None:
        query = query.filter(StockDoc.id != exclude_doc_id)
    docs = _locked(query.order_by(StockDoc.posted_at, StockDoc.id), lock).all()
    from app.modules.catalog.model import Warehouse

    return [d for d in docs if is_transit_sub(db, db.get(Warehouse, d.warehouse_id))]


def matches_receiving_side(sent: StockDocLine, line: StockDocLine) -> bool:
    """Dòng ở Đang vận chuyển đúng dòng tồn phía nhận của dòng gửi: mã, thương hiệu nhận, tình trạng nhận, lô nhận, chủ hàng
    (luật 23 và cách chia phiếu nhận cũ không trỏ dòng)."""
    return (sent.product_id == line.product_id and sent.to_brand_id == line.brand_id
            and int(sent.to_condition or 1) == int(line.condition or 1) and sent.to_lot_id == line.lot_id
            and int(sent.owner_type or 1) == int(line.owner_type or 1) and int(sent.owner_id or 0) == int(line.owner_id or 0))


def _is_defect_receipt(db: Session, doc: StockDoc, line: StockDocLine) -> bool:
    from app.core.product_codes import StockCondition
    from app.core.stock_codes import SubWarehouseKind
    from app.modules.catalog.model import Warehouse

    target = db.get(Warehouse, doc.to_warehouse_id) if doc.to_warehouse_id else None
    return (target is not None and int(target.sub_kind or 0) == int(SubWarehouseKind.DEFECT)) or \
        int(line.to_condition or 0) == int(StockCondition.DEFECT)


def send_line_states(db: Session, send: StockDoc, *, exclude_doc_id: int | None = None,
                     lock: bool = False) -> dict[int, SendLineState]:
    """id dòng gửi -> `SendLineState`. Dòng nhận, hao hụt có `ref_line_id` trỏ đúng dòng; phiếu nhận cũ lập tay không trỏ dòng
    thì chia cho các dòng gửi CÙNG KHÓA (mã, thương hiệu nhận, tình trạng nhận, lô nhận, chủ hàng) theo thứ tự dòng gửi (mục 4).
    `exclude_doc_id`: bỏ một phiếu (phiếu đang xác nhận, đã giành nên đã mang trạng thái đã xác nhận). `lock=True`: mọi câu
    đếm thấy số mới nhất (gọi SAU `lock_send_doc`, xem `_locked`, `_count_lock`)."""
    lock = _count_lock(db, send.id, lock)
    lines = _locked(db.query(StockDocLine).filter(StockDocLine.doc_id == send.id)
                    .order_by(StockDocLine.line_no, StockDocLine.id), lock).all()
    states = {ln.id: SendLineState(ln, _dec(ln.qty)) for ln in lines}
    if not states:
        return states

    def bump(state: SendLineState, doc: StockDoc, line: StockDocLine, qty: Decimal) -> None:
        if int(doc.doc_type) == int(StockDocType.ISSUE):
            state.lost += qty
        elif _is_defect_receipt(db, doc, line):
            state.defect += qty
        else:
            state.received += qty

    loose: list[tuple[StockDoc, StockDocLine]] = []
    for doc in followup_docs(db, send, exclude_doc_id=exclude_doc_id, lock=lock):
        for line in _locked(db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no),
                            lock).all():
            state = states.get(line.ref_line_id) if line.ref_line_id else None
            if state is None:
                loose.append((doc, line))
                continue
            bump(state, doc, line, _dec(line.qty))
            state.value_out += abs(_dec(line.amount))
    for doc, line in loose:
        need = _dec(line.qty)
        value = abs(_dec(line.amount))
        for state in states.values():
            if not matches_receiving_side(state.line, line) or need <= 0 or state.remaining <= 0:
                continue
            take = min(need, state.remaining)
            share = value if take == need else (value * take / need).quantize(Decimal("0.01"))
            bump(state, doc, line, take)
            state.value_out += share
            need -= take
            value -= share
    adjust_rows = (_posted(db.query(StockDocLine.ref_line_id, StockDocLine.amount).select_from(StockDocLine)
                           .join(StockDoc, StockDoc.id == StockDocLine.doc_id))
                   .filter(StockDoc.doc_type == int(StockDocType.ADJUSTMENT), StockDocLine.ref_line_id.in_(list(states)),
                           StockDocLine.qty == 0))
    if exclude_doc_id is not None:
        adjust_rows = adjust_rows.filter(StockDoc.id != exclude_doc_id)
    for ref_id, amount in _locked(adjust_rows, lock).all():
        states[ref_id].value_in += _dec(amount)
    return states


def value_adjustment_docs(db: Session, send: StockDoc, *, lock: bool = False) -> list[StockDoc]:
    """Phiếu điều chỉnh giá trị đang hiệu lực có dòng trỏ dòng của phiếu gửi (chặn hủy phiếu gửi, mục 9)."""
    line_ids = [i for (i,) in _locked(db.query(StockDocLine.id).filter(StockDocLine.doc_id == send.id), lock).all()]
    if not line_ids:
        return []
    doc_ids = {d for (d,) in _locked(db.query(StockDocLine.doc_id).filter(StockDocLine.ref_line_id.in_(line_ids)), lock).all()}
    if not doc_ids:
        return []
    return _locked(_posted(db.query(StockDoc)).filter(StockDoc.id.in_(doc_ids),
                                                      StockDoc.doc_type == int(StockDocType.ADJUSTMENT))
                   .order_by(StockDoc.id), lock).all()


def _transit_sub_ids(db: Session) -> list[int]:
    from app.core.stock_codes import WarehouseLevel
    from app.modules.catalog.model import Warehouse

    site_ids = [i for (i,) in db.query(Warehouse.id).filter(Warehouse.level == int(WarehouseLevel.SITE),
                                                            Warehouse.warehouse_type == int(WarehouseType.TRANSIT)).all()]
    if not site_ids:
        return []
    return [i for (i,) in db.query(Warehouse.id).filter(Warehouse.parent_id.in_(site_ids)).all()]


def in_transit_send_ids(db: Session, doc_ids=None):
    """Câu chọn id các phiếu gửi CÒN hàng trên đường (mục 4). Gộp theo phiếu: tổng gửi lớn hơn tổng nhận và hao hụt đang hiệu
    lực. Đúng theo phiếu vì luật 23 không cho nhận vượt từng dòng; phiếu nhận cũ không trỏ dòng cũng được tính. `doc_ids` giới
    hạn trong một tập phiếu (trang danh sách)."""
    from sqlalchemy import and_, select

    from app.core.stock_codes import TransferKind

    L = StockDocLine
    sends = select(StockDoc.id).where(StockDoc.doc_type == int(StockDocType.TRANSFER),
                                      StockDoc.transfer_kind == int(TransferKind.SEND), StockDoc.reverses_doc_id.is_(None),
                                      StockDoc.status == int(StockDocStatus.POSTED))
    if doc_ids is not None:
        sends = sends.where(StockDoc.id.in_(list(doc_ids)))
    sent = (select(L.doc_id.label("doc_id"), func.sum(L.qty).label("qty")).where(L.doc_id.in_(sends)).group_by(L.doc_id)
            .subquery())
    transit_subs = _transit_sub_ids(db) or [-1]
    got = (select(StockDoc.source_id.label("send_id"), func.sum(L.qty).label("qty")).join(L, L.doc_id == StockDoc.id)
           .where(StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None),
                  StockDoc.doc_type.in_(FOLLOWUP_TYPES), StockDoc.source_type == int(StockSourceType.STOCK_DOC),
                  StockDoc.warehouse_id.in_(transit_subs))
           .group_by(StockDoc.source_id).subquery())
    return (select(sent.c.doc_id).select_from(sent.outerjoin(got, got.c.send_id == sent.c.doc_id))
            .where(and_(sent.c.qty > func.coalesce(got.c.qty, 0))))


def lost_qty_by_send(db: Session, send_ids) -> dict[int, Decimal]:
    """id phiếu gửi -> tổng hao hụt đang hiệu lực (phiếu xuất hao hụt đã xác nhận, chưa hủy, đi ra từ Đang vận chuyển, chứng từ
    gốc là phiếu gửi). Một câu cho cả trang danh sách (demo 21/12, N9: chuyến xong có hao hụt ghi *Đã nhận xong (hao hụt N)*).
    Cùng điều kiện `followup_docs` và `send_line_states` tính `lost`; phiếu gửi không có hao hụt thì không có trong kết quả."""
    ids = list(send_ids)
    if not ids:
        return {}
    rows = (_posted(db.query(StockDoc.source_id, func.sum(StockDocLine.qty)).join(StockDocLine, StockDocLine.doc_id == StockDoc.id))
            .filter(StockDoc.doc_type == int(StockDocType.ISSUE), StockDoc.source_type == int(StockSourceType.STOCK_DOC),
                    StockDoc.source_id.in_(ids), StockDoc.warehouse_id.in_(_transit_sub_ids(db) or [-1]))
            .group_by(StockDoc.source_id).all())
    return {int(send_id): _dec(qty) for send_id, qty in rows if _dec(qty) > 0}


def transit_block(db: Session, doc: StockDoc, user=None) -> dict | None:
    """Khối `transit` của `GET /docs/{id}` (`schema.TransitBlockOut`): phiếu gửi đã xác nhận, hoặc phiếu nhận / hao hụt trỏ về một
    phiếu gửi. Phiếu khác, phiếu nháp, phiếu đã hủy của phiếu gửi, phiếu hủy: None."""
    from app.core.stock_codes import TransitState
    from app.modules.catalog.model import Warehouse
    from app.modules.product.model import Product

    from fastapi import HTTPException

    from .warehouse_tree import is_transit_sub, parent_site, route_receipt_line

    if doc.reverses_doc_id:
        return None
    send, send_ref = None, False
    if is_send_doc(doc) and int(doc.status) == int(StockDocStatus.POSTED):
        send = doc
    elif (int(doc.source_type or 0) == int(StockSourceType.STOCK_DOC) and doc.source_id
          and int(doc.doc_type) in FOLLOWUP_TYPES
          and is_transit_sub(db, db.get(Warehouse, doc.warehouse_id) if doc.warehouse_id else None)):
        send, send_ref = db.get(StockDoc, doc.source_id), True
        if not is_send_doc(send):
            return None
    if send is None:
        return None
    states = send_line_states(db, send)
    remaining = any(st.remaining > 0 for st in states.values())
    if int(send.status) != int(StockDocStatus.POSTED):
        state = None
    else:
        state = int(TransitState.IN_TRANSIT) if remaining else int(TransitState.RECEIVED)
    dest = db.get(Warehouse, send.dest_warehouse_id) if send.dest_warehouse_id else None
    dest_site = parent_site(db, dest)
    default_sub = None
    if dest is not None and dest_site is not None and dest.id != dest_site.id:
        default_sub = dest
    elif dest_site is not None and states:
        first = next(iter(states.values())).line
        product = db.get(Product, first.product_id)
        try:      # plan 261216 mục 7 điểm 6: một hàm xếp kho con cho mọi lối nhập
            default_sub = route_receipt_line(db, dest_site.id, product, None)    # ô *Kho con nhận* phần dùng được
        except HTTPException:
            default_sub = None
    from .doc_service import _user_names

    rows = (_posted_or_cancelled(db).filter(StockDoc.source_type == int(StockSourceType.STOCK_DOC),
                                            StockDoc.source_id == send.id, StockDoc.doc_type.in_(FOLLOWUP_TYPES))
            .order_by(StockDoc.posted_at, StockDoc.id).all())
    rows = [d for d in rows if is_transit_sub(db, db.get(Warehouse, d.warehouse_id))]
    targets = {w.id: w for w in db.query(Warehouse).filter(
        Warehouse.id.in_({d.to_warehouse_id for d in rows if d.to_warehouse_id} or {-1})).all()}
    people = _user_names(db, {d.posted_by for d in rows if d.posted_by})
    can_receive = False
    if user is not None and state == int(TransitState.IN_TRANSIT):
        from app.core.auth import user_has_permission

        from .scope_guard import get_receive_error

        from .rules import production_chain_block

        can_receive = (user_has_permission(db, user, "stock_doc", "approve") and get_receive_error(db, send, user) is None
                       and production_chain_block(db, send) is None)    # phiếu gửi do Sản xuất sinh: Sản xuất tự nhận
    return {
        "state": state,
        "days": (vn_today() - send.doc_date).days,
        "dest_site_id": dest_site.id if dest_site is not None else None,
        "dest_site_name": dest_site.name if dest_site is not None else "",
        "send_doc_id": send.id if send_ref else None,
        "send_doc_no": (send.doc_no or send.code) if send_ref else "",
        "default_sub_id": default_sub.id if default_sub is not None else None,
        "lines": [{"line_id": st.line.id, "sent_qty": st.sent, "received_qty": st.received, "defect_qty": st.defect,
                   "lost_qty": st.lost, "remaining_qty": st.remaining} for st in states.values()],
        "followups": [{"id": d.id, "doc_no": d.doc_no or d.code, "doc_type": int(d.doc_type),
                       "transfer_kind": int(d.transfer_kind or 0),
                       "to_warehouse_name": targets[d.to_warehouse_id].name if d.to_warehouse_id in targets else "",
                       "to_warehouse_kind": int(targets[d.to_warehouse_id].sub_kind or 0) if d.to_warehouse_id in targets else None,
                       "to_warehouse_id": d.to_warehouse_id, "doc_date": d.doc_date, "posted_by_name": people.get(d.posted_by, "") if d.posted_by else "",
                       "posted_at": d.posted_at, "status": int(d.status)} for d in rows],
        "can_receive": can_receive,
    }


def _posted_or_cancelled(db: Session):
    return db.query(StockDoc).filter(StockDoc.status.in_([int(StockDocStatus.POSTED), int(StockDocStatus.CANCELLED)]),
                                     StockDoc.reverses_doc_id.is_(None))
