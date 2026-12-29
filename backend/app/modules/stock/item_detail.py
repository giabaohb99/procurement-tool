"""Màn 7 *Chi tiết một mã* (bao-CR-810 phần A, thay màn Thẻ kho): `GET /api/stock/items/{product_code}?site_id=`.

Không có `site_id` là xem ở Kho tổng. Số theo kho con, *Tiền trong kỳ*, các lần nhập xuất kèm tiền, các ĐMH của mã. Dạng trả về:
`warehouse_schema.ItemDetailOut`. `brand_id` (quét seri, plan 261223 mục 3): trống là mọi thương hiệu, 0 là hàng chưa có thương
hiệu; lọc ô số, kho con, hàng đang chuyển, Tiền trong kỳ và các lần nhập xuất, KHÔNG lọc bảng ĐMH. Tiền theo luật mục 3.2 của plan: dòng gộp nhiều công ty chỉ có tiền khi người xem được xem tiền
mọi công ty trong dòng. Phần ĐMH cần thêm quyền xem ĐMH và yêu cầu thanh toán (G5), thiếu thì `purchase_orders` là `None`.
"""
from collections import defaultdict
from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import case, func, or_
from sqlalchemy.orm import Session

from app.core.auth import user_has_permission
from app.core.scoping import scope_condition
from app.core.stock_codes import StockDocStatus, StockDocType, StockSourceType, SubWarehouseKind
from app.core.vn_time import vn_today
from app.modules.product.model import Product

from . import item_serials
from .counted_rows import counted_cond, counted_warehouse_ids, is_counted
from .incoming_split import delivers_to, load_deliveries, normalize_code, normalized, split_remaining, stock_factors, unconverted_rows
from .model import StockDoc, StockDocLine, StockLedger, StockReason
from .serial_service import compact_ranges
from .stock_matrix import (LINE_OPEN_EXCLUDE, ZERO, Viewer, _total_rows, open_po_line, param_int, build_site_matrix, sub_rows, transit_lines)
from .warehouse_admin import load_site
from .warehouse_tree import load_tree

_KPI_SUM = ("usable_qty", "defect_qty", "arriving_qty", "incoming_qty")


def _parse_date(raw, default: date) -> date:
    raw = str(raw or "").strip()
    if not raw:
        return default
    try:
        return date.fromisoformat(raw)
    except ValueError:
        raise HTTPException(400, f"Ngày không hợp lệ: {raw}") from None


def _sum_rows(rows: list[dict], keys) -> dict:
    out = {}
    for key in keys:
        values = [r.get(key) for r in rows]
        out[key] = None if any(v is None for v in values) else sum((v for v in values), ZERO)
    return out


def _kpi(viewer: Viewer, product: Product, site, params: dict, tree) -> dict:
    query = {"q": product.code, "page_size": 5000, "company_id": params.get("company_id"), "brand_id": params.get("brand_id"),
             "_serial_hits": set()}     # đã biết mã, không tra sổ seri
    if site is not None:
        rows = [r for r in build_site_matrix(viewer, site, query)["items"] if r["product_id"] == product.id]
        qty_key, transit_key = "on_hand_qty", "arriving_qty"
    else:   # chỉ dựng dòng của một mã (bản rà cụm a, N-e)
        rows, _, _ = _total_rows(viewer, query, product_ids={product.id}, tree=tree)
        rows = [r for r in rows if r["product_id"] == product.id]
        qty_key, transit_key = "total_qty", "transit_qty"
    sums = _sum_rows(rows, (qty_key, transit_key, "value", *_KPI_SUM))
    mins = [r["min_qty"] for r in rows if r.get("min_qty") is not None]
    shorts = [r["short_qty"] for r in rows if r.get("short_qty") is not None]
    qty, value = sums[qty_key] or ZERO, sums["value"]
    short = sum(shorts, ZERO) if shorts else None
    other: dict[str, Decimal] = defaultdict(lambda: ZERO)
    for part in (u for r in rows for u in r["incoming_unconverted"]):
        other[part["unit_name"]] += part["qty"]
    return {"qty": qty, "usable_qty": sums["usable_qty"] or ZERO, "defect_qty": sums["defect_qty"] or ZERO,
            "transit_qty": sums[transit_key] or ZERO, "arriving_qty": sums["arriving_qty"] or ZERO,
            "incoming_qty": (sums["incoming_qty"] or ZERO) if viewer.can_incoming else None,
            "incoming_unconverted": unconverted_rows(other),
            "avg_cost": (value / qty).quantize(Decimal("0.0001")) if value is not None and qty > 0 else None,
            "value": value if rows else (ZERO if viewer.can_value else None),
            "min_qty": sum(mins, ZERO) if mins else None, "short_qty": short,
            #  Ô mức có phần mức chung (không thương hiệu) thì giao diện ghi *mức chung*, cùng nghĩa cờ của dòng.
            "level_common": any(r.get("level_common") for r in rows if r.get("min_qty") is not None),
            "reorder_qty": max(ZERO, short - (sums["incoming_qty"] or ZERO)) if short is not None and viewer.can_incoming else None}


_brand_cond = item_serials.brand_cond


def _ledger_query(viewer: Viewer, product: Product, warehouse_ids: list[int] | None, company_id: int | None,
                  brand_id: int | None = None):
    query = viewer.db.query(StockLedger).filter(StockLedger.product_id == product.id)
    brand = _brand_cond(StockLedger.brand_id, brand_id)
    if brand is not None:
        query = query.filter(brand)
    cond = scope_condition(StockLedger, "stock", viewer.user, viewer.profile, "read")
    if cond is not None:
        query = query.filter(cond)
    if warehouse_ids is not None:
        query = query.filter(StockLedger.warehouse_id.in_(warehouse_ids or [0]))
    if company_id is not None:
        query = query.filter(StockLedger.company_id == company_id)
    return query


def internal_doc_ids(rows) -> set[int]:
    """Phiếu chuyển nội bộ: mọi dòng chuyển NGƯỜI XEM THẤY của phiếu cộng lại bằng 0, nên không đổi tồn đang xem. Người chỉ thấy
    một đầu (thủ kho một kho xem Kho tổng) thì phiếu là nhập hoặc xuất (M2 rà 22/12). Dùng chung với biểu đồ `item_flow`."""
    net: dict[int, Decimal] = defaultdict(lambda: ZERO)
    for r in rows:
        if r.is_transfer_leg:
            net[r.doc_id] += Decimal(str(r.qty or 0))
    return {doc_id for doc_id, qty in net.items() if qty == 0}


def _period_expense(db: Session, product: Product, base, date_from, date_to, brand_id: int | None = None) -> Decimal:
    """Phần vào chi phí trong kỳ (G3 chạy thử giá kho 15/12): tổng `expense_amount` của các dòng chỉ đổi giá trị của phiếu điều
    chỉnh đã xác nhận (cả phiếu đã hủy và phiếu hủy của nó, như sổ kho) theo ngày phiếu. Dòng chỉ vào chi phí không có dòng sổ kho,
    nên đọc từ dòng phiếu; chỉ tính ở các cặp (công ty, kho) mà người xem thấy sổ kho của mã (`base`, đã qua phạm vi và bộ lọc)."""
    pairs = set(base.with_entities(StockLedger.company_id, StockLedger.warehouse_id).distinct())
    if not pairs:
        return ZERO
    query = (db.query(StockDoc.company_id, StockDoc.warehouse_id, StockDocLine.expense_amount)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDocLine.product_id == product.id, StockDocLine.qty == 0, StockDocLine.expense_amount.isnot(None),
                    StockDoc.doc_type == int(StockDocType.ADJUSTMENT),
                    StockDoc.status.in_((int(StockDocStatus.POSTED), int(StockDocStatus.CANCELLED))),
                    StockDoc.doc_date >= date_from, StockDoc.doc_date <= date_to,
                    StockDoc.warehouse_id.in_({w for _, w in pairs})))
    brand = _brand_cond(StockDocLine.brand_id, brand_id)
    rows = (query.filter(brand) if brand is not None else query).all()
    return sum((Decimal(str(e)) for c, w, e in rows if (c, w) in pairs), ZERO)


def _period_and_moves(viewer: Viewer, product: Product, tree, warehouse_ids: list[int] | None, params: dict,
                      with_serials: bool = False, with_moves: bool = True):
    db = viewer.db
    today = vn_today()
    date_from = _parse_date(params.get("date_from"), today.replace(day=1))
    date_to = _parse_date(params.get("date_to"), today)
    if date_to < date_from:
        raise HTTPException(400, "Đến ngày phải sau từ ngày")
    company_id = param_int(params, "company_id")
    brand_id = param_int(params, "brand_id")
    base = _ledger_query(viewer, product, warehouse_ids, company_id, brand_id)
    #  L-4 (A1 chốt 29/12): cả trang chi tiết mã một cách tính: ô tồn, biểu đồ, *Tồn sau* và khối *Tiền trong kỳ* chỉ cộng các
    #  ngăn tính vào tồn (`counted_rows`: không Chờ hủy, Giữ hộ), đúng câu trên thẻ (*Hàng Hủy không tính vào giá trị*, *đưa sang
    #  Hủy mới làm đổi*). Phiếu nội bộ chỉ xét các dòng được tính, nên chuyển Dùng được sang Chờ hủy là *Xuất ra*. `scrap_value`
    #  đọc riêng ngăn Chờ hủy, `expense_value` không đổi. Báo cáo KB02 giữ cách tính riêng từng ô hàng.
    counted_ids = counted_warehouse_ids(tree)
    counted = counted_cond(StockLedger, counted_ids)
    opening_qty, opening_value = base.filter(StockLedger.doc_date < date_from, counted).with_entities(
        func.coalesce(func.sum(StockLedger.qty), 0), func.coalesce(func.sum(StockLedger.amount), 0)).one()
    opening_qty, opening_value = Decimal(str(opening_qty)), Decimal(str(opening_value))
    rows = (base.filter(StockLedger.doc_date >= date_from, StockLedger.doc_date <= date_to)
            .order_by(StockLedger.doc_date, StockLedger.posted_at, StockLedger.id).all())
    own = {r.id: is_counted(r.warehouse_id, r.owner_type, counted_ids) for r in rows}
    scope_ids = set(warehouse_ids) if warehouse_ids is not None else None
    internal = internal_doc_ids([r for r in rows if own[r.id]])
    companies = {r.company_id for r in rows} | {c for (c,) in base.with_entities(StockLedger.company_id).distinct()}
    money = viewer.sees_money(companies)
    scrap_ids = [w.id for w in tree.by_id.values() if int(w.sub_kind or 0) == int(SubWarehouseKind.SCRAP)
                 and (scope_ids is None or w.id in scope_ids)]
    #  Chạy thử giá kho 15/12 (G1): dòng chỉ đổi giá trị (`qty` 0: phiếu điều chỉnh giá trị, phiếu ngầm theo giá ĐMH và phiếu hủy
    #  của chúng) cộng riêng vào `adjust_value` (có dấu), không làm phồng cả cột nhập lẫn cột xuất.
    #  M1 rà 22/12 (thiết kế 01, quy ước 4): phiếu hủy trừ ngược đúng cột của phiếu gốc, như KB03 và biểu đồ `item_flow`. Phiếu gốc ở
    #  kỳ trước mà hủy trong kỳ này thì cột đó âm.
    in_value = out_value = adjust_value = ZERO
    for r in rows:
        if r.doc_id in internal or not own[r.id]:
            continue
        qty, amount = Decimal(str(r.qty or 0)), Decimal(str(r.amount or 0))
        if not qty:
            adjust_value += amount
        elif (qty > 0) != bool(r.is_reversal):   # dòng nhập, hoặc dòng hủy của phiếu nhập
            in_value += amount
        else:
            out_value -= amount
    period = None
    if money:
        scrap_value = (base.filter(StockLedger.doc_date <= date_to, StockLedger.warehouse_id.in_(scrap_ids or [0]))
                       .with_entities(func.coalesce(func.sum(StockLedger.amount), 0)).scalar())
        period = {"date_from": date_from, "date_to": date_to, "opening_qty": opening_qty, "opening_value": opening_value,
                  "in_value": in_value, "out_value": out_value, "adjust_value": adjust_value,
                  "expense_value": _period_expense(db, product, base, date_from, date_to, brand_id),
                  "closing_value": opening_value + in_value - out_value + adjust_value,
                  "scrap_value": Decimal(str(scrap_value or 0))}

    if not with_moves:     # màn Lô hàng đợt 1 đọc bảng phiếu ở `GET items/{code}/moves`
        return period, None, None, {"qty": None, "value": None}

    #  *Tồn sau* cùng luật (L-4): dòng chỉ chạm Chờ hủy, Giữ hộ vẫn liệt kê với `counted` false, tồn không đổi.
    #  R7 (plan 261223 bản 0.4): lọc `serial` ở bảng phiếu là lịch sử vào ra của một cái, bỏ giới hạn kỳ. Cột *Tồn sau* tính trên
    #  mọi dòng sổ của mã (đúng phạm vi, bộ lọc) rồi mới giữ các dòng có seri đó, nên số tồn vẫn đúng; không có dòng tồn đầu kỳ.
    keep_lines = None
    if str(params.get("serial") or "").strip():
        keep_lines = item_serials.serial_line_ids(db, product.id, str(params["serial"]))
        rows = base.order_by(StockLedger.doc_date, StockLedger.posted_at, StockLedger.id).all() if keep_lines else []
        opening_qty = opening_value = ZERO
        own = {r.id: is_counted(r.warehouse_id, r.owner_type, counted_ids) for r in rows}
        internal = internal_doc_ids([r for r in rows if own[r.id]])

    describe = doc_describer(db, rows)
    moves, balance_qty, balance_value = [], opening_qty, opening_value
    for r in rows:
        prev_qty, prev_value = balance_qty, balance_value
        if own[r.id]:
            balance_qty += Decimal(str(r.qty or 0))
            balance_value += Decimal(str(r.amount or 0))
        move = move_dict(viewer, tree, r, describe, balance_qty, balance_value, money, internal)
        move["counted"] = own[r.id]
        move["_before"] = (prev_qty, prev_value)
        moves.append(move)
    if keep_lines is not None:
        moves = [m for m in moves if m["doc_line_id"] in keep_lines]
    #  Trang 1 = các dòng MỚI nhất của kỳ, trang sau lùi dần; trong trang xếp cũ trước (ngày, giờ ghi sổ, id tăng dần) để cột
    #  *Tồn sau* đọc từ trên xuống. Mỗi trang trả tồn đầu của chính trang đó (rà phần C vòng 2, mục 1).
    page = max(1, param_int(params, "page") or 1)
    size = min(500, max(1, param_int(params, "page_size") or 50))
    end = max(0, len(moves) - (page - 1) * size)
    chunk = moves[max(0, end - size): end]
    page_opening = chunk[0]["_before"] if chunk else (opening_qty, opening_value)   # G2-1: trang rỗng trả tồn đầu kỳ
    serials = item_serials.line_serials(db, {m["doc_line_id"] for m in chunk}) if with_serials else {}
    for m in chunk:
        m.pop("_before", None)
        m["serial_ranges"] = serials.get(m["doc_line_id"])     # S5: dải gọn seri của mã trên dòng phiếu; vắng seri là None
    opening = {"qty": page_opening[0], "value": page_opening[1] if money else None}
    if keep_lines is not None:
        opening = {"qty": None, "value": None}
    return period, chunk, len(moves), opening


def doc_describer(db: Session, rows):
    """Phiếu và lý do của các dòng sổ: trả hàm `doc_id -> (phiếu, chữ lý do)`. Dùng chung cho chi tiết mã và đường `moves`."""
    docs = {d.id: d for d in db.query(StockDoc).filter(StockDoc.id.in_({r.doc_id for r in rows} or {0})).all()}
    reasons = dict(db.query(StockReason.id, StockReason.name).filter(
        StockReason.id.in_({d.reason_id for d in docs.values() if d.reason_id} or {0})).all())
    #  L8 chạy thử 14/12: dòng của phiếu hủy ghi *Hủy phiếu <số gốc>*, không mang nhãn loại của phiếu gốc (tồn đi ngược chiều).
    origin_ids = {d.reverses_doc_id for d in docs.values() if d.reverses_doc_id}
    origins = {i: (n or c) for i, n, c in db.query(StockDoc.id, StockDoc.doc_no, StockDoc.code)
               .filter(StockDoc.id.in_(origin_ids or {0}))}

    def describe(doc_id):
        doc = docs.get(doc_id)
        if doc is None:
            return None, ""
        if doc.reverses_doc_id:
            return doc, f"Hủy phiếu {origins.get(doc.reverses_doc_id, '')}".strip()
        return doc, reasons.get(doc.reason_id, "")

    return describe


def move_dict(viewer: Viewer, tree, r, describe, balance_qty: Decimal, balance_value: Decimal, money: bool,
              internal: set[int]) -> dict:
    """Một dòng bảng phiếu của mã (chưa có `serial_ranges`). Tiền của dòng theo quyền công ty của dòng; `balance_value` theo
    quyền xem tiền của cả bảng (`money`)."""
    qty, amount = Decimal(str(r.qty or 0)), Decimal(str(r.amount or 0))
    doc, reason = describe(r.doc_id)
    row_money = viewer.sees_money({r.company_id})
    sub = tree.by_id.get(r.warehouse_id)
    return {"id": r.id, "date": r.doc_date, "doc_id": r.doc_id, "doc_code": (doc.doc_no or doc.code) if doc else "",
            "reason": reason, "is_reversal": bool(doc and doc.reverses_doc_id),
            "reverses_doc_id": doc.reverses_doc_id if doc else None, "sub_label": sub.name if sub else "",
            "in_qty": qty if qty > 0 else ZERO, "out_qty": -qty if qty < 0 else ZERO, "balance_qty": balance_qty,
            "unit_cost": Decimal(str(r.unit_cost or 0)) if row_money else None,
            "in_value": amount if row_money and amount > 0 else (ZERO if row_money else None),
            "out_value": -amount if row_money and amount < 0 else (ZERO if row_money else None),
            "balance_value": balance_value if money else None, "internal": r.doc_id in internal,
            "source_label": doc.source_code if doc else "", "source_url": _source_url(doc),
            "doc_line_id": r.doc_line_id}


def _source_url(doc: StockDoc | None) -> str:
    if doc is None or not doc.source_id:
        return ""
    if int(doc.source_type or 0) == int(StockSourceType.PURCHASE_ORDER):
        return f"/procurement/purchase-orders/{doc.source_id}"
    if int(doc.source_type or 0) == int(StockSourceType.STOCK_DOC):
        return f"/inventory/docs/{doc.source_id}"
    return ""


PO_ROWS = 20    # số dòng ĐMH gần nhất; dòng còn về thì luôn có đủ, kể cả khi quá số này


def _closed_label(po, item) -> str:
    """Vì sao dòng ĐMH không còn về: theo tiến độ dòng trước, rồi tới đơn đã hoàn thành; rỗng là dòng còn mở."""
    from app.core.status_codes import PO_PROGRESS_STATUS

    if item.progress_status in LINE_OPEN_EXCLUDE:
        return PO_PROGRESS_STATUS.label_of(item.progress_status)
    return PO_PROGRESS_STATUS.label_of("completed") if po.status == "completed" else ""


def can_see_orders(viewer: Viewer, money_visible: bool) -> bool:
    """Bảng ĐMH của mã cần xem tiền, quyền xem ĐMH và yêu cầu thanh toán (G5)."""
    db, user = viewer.db, viewer.user
    return bool(money_visible and user_has_permission(db, user, "purchase_order", "read")
                and user_has_permission(db, user, "payment_request", "read"))


def po_lines(viewer: Viewer, product: Product, company_id: int | None, warehouse_codes: list[str] | None,
             date_from: date | None = None, date_to: date | None = None, recent_only: bool = True) -> list[tuple]:
    """Các dòng ĐMH của mã trong phạm vi `purchase_order.read`, mới nhất trước: `(dòng, đơn, còn về ở đây, còn về kho khác)`.
    `recent_only`: chỉ `PO_ROWS` dòng gần nhất cộng mọi dòng còn về (thẻ ĐMH của chi tiết mã); không thì mọi dòng trong kỳ
    `date_from`..`date_to` theo Ngày đặt (đường `items/{code}/purchase-orders`)."""
    from app.core.scoping import apply_scope
    from app.modules.purchase_order.model import POItem, PurchaseOrder

    db, user = viewer.db, viewer.user
    is_open = case((open_po_line(), 1), else_=0)
    query = (db.query(POItem, PurchaseOrder, is_open).join(PurchaseOrder, PurchaseOrder.id == POItem.po_id)
             .filter(normalized(POItem.product_code) == normalize_code(product.code),
                     PurchaseOrder.status.notin_(("draft", "cancelled", "rejected"))))
    query = apply_scope(query, PurchaseOrder, "purchase_order", user, viewer.profile, "read")
    if company_id is not None:
        query = query.filter(PurchaseOrder.company_id == company_id)
    if date_from is not None:
        query = query.filter(PurchaseOrder.order_date >= date_from.isoformat())
    if date_to is not None:
        query = query.filter(PurchaseOrder.order_date <= date_to.isoformat(), PurchaseOrder.order_date != "")
    here = None if warehouse_codes is None else {normalize_code(c) for c in warehouse_codes}
    if here is not None:
        query = query.filter(delivers_to(here))
    newest = (PurchaseOrder.order_date.desc(), PurchaseOrder.id.desc(), POItem.id.desc())
    if recent_only:
        recent = {item.id for item, _, _ in query.order_by(*newest).limit(PO_ROWS)}
        query = query.filter(or_(open_po_line(), POItem.id.in_(recent or {0})))
    items = query.order_by(*newest).all()
    remaining_here = {item.id: Decimal(str(item.qty_remaining or 0)) if line_open else ZERO for item, _, line_open in items}
    elsewhere: dict[int, Decimal] = {}
    if here is not None and items:
        deliveries = load_deliveries(db, [item.id for item, _, _ in items])
        shown = []
        for item, po, line_open in items:
            planned = deliveries.get(item.id, [])
            total = remaining_here[item.id]
            parts = split_remaining(total, item.warehouse_code, planned)
            remaining_here[item.id] = sum((q for code, q in parts.items() if code in here), ZERO)
            elsewhere[item.id] = total - remaining_here[item.id]
            codes = {normalize_code(code) or normalize_code(item.warehouse_code) for code, _, _ in planned}
            #  Dòng ghi kho này nhưng mọi lần giao đều về kho khác thì không thuộc kho này.
            if remaining_here[item.id] or (codes or {normalize_code(item.warehouse_code)}) & here:
                shown.append((item, po, line_open))
        items = shown
    return [(item, po, remaining_here[item.id], elsewhere.get(item.id, ZERO)) for item, po, _ in items]


def _purchase_orders(viewer: Viewer, product: Product, money_visible: bool, company_id: int | None,
                     warehouse_codes: list[str] | None = None) -> list[dict] | None:
    """ĐMH của mã trong phạm vi `purchase_order.read` của người xem và đúng `company_id` gửi lên; YCTT chỉ những phiếu trong
    phạm vi `payment_request.read` (bản rà cụm a, C4). `warehouse_codes`: xem tại một kho vật lý, chỉ dòng có phần giao về các kho này;
    *Còn về* là phần của kho đó, phần về kho khác ở `remaining_elsewhere_qty` (Y5).
    Đơn đã đóng vẫn liệt kê để xem lịch sử nhưng *Còn về* là 0, nên cộng cột ra đúng thẻ *ĐMH đang về* (S-VE 22/12).
    Số theo đơn vị của dòng ĐMH; `remaining_stock_qty` đổi *Còn về* sang đơn vị tồn, trống khi mã chưa có quy cách với đơn vị đó."""
    if not can_see_orders(viewer, money_visible):
        return None
    return po_rows(viewer, product, po_lines(viewer, product, company_id, warehouse_codes))


def po_rows(viewer: Viewer, product: Product, lines: list[tuple]) -> list[dict]:
    """Dựng dòng bảng ĐMH (phiếu nhập, YCTT, phần đã trả, quy đổi đơn vị tồn) cho các dòng của `po_lines`, giữ thứ tự."""
    from app.core.scoping import apply_scope
    from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine
    from app.modules.purchase_order.model import POItem

    db, user = viewer.db, viewer.user
    if not lines:
        return []
    po_ids = {po.id for _, po, _, _ in lines}
    po_codes = {po.code for _, po, _, _ in lines}
    receipts = defaultdict(list)
    #  Chỉ phiếu có dòng của mã này: một ĐMH nhiều mã thì phiếu nhập của mã khác không thuộc bảng của mã (N12, demo 21/12).
    has_item = db.query(StockDocLine.id).filter(StockDocLine.doc_id == StockDoc.id,
                                                StockDocLine.product_id == product.id).exists()
    for doc in (db.query(StockDoc).filter(StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER),
                                          StockDoc.source_id.in_(po_ids), StockDoc.reverses_doc_id.is_(None), has_item)
                .order_by(StockDoc.id)):
        receipts[doc.source_id].append({"id": doc.id, "code": doc.doc_no or doc.code})
    requests, paid = defaultdict(list), defaultdict(lambda: ZERO)
    pr_query = (db.query(PaymentRequestLine, PaymentRequest)
                .join(PaymentRequest, PaymentRequest.id == PaymentRequestLine.request_id)
                .filter(PaymentRequestLine.po_code.in_(po_codes), PaymentRequest.status != "cancelled"))
    for line, req in apply_scope(pr_query, PaymentRequest, "payment_request", user, viewer.profile, "read"):
        if all(r["id"] != req.id for r in requests[line.po_code]):
            requests[line.po_code].append({"id": req.id, "code": req.code})
        if req.status == "paid":
            paid[line.po_code] += Decimal(str(line.amount or 0))
    po_totals = {pid: Decimal(str(t or 0)) for pid, t in db.query(POItem.po_id, func.sum(POItem.base_amount))
                 .filter(POItem.po_id.in_(po_ids)).group_by(POItem.po_id)}
    factors = stock_factors(db, {(product.code, item.unit, po.supplier_code) for item, po, _, _ in lines})
    out = []
    for item, po, remaining, elsewhere in lines:
        factor = factors[(normalize_code(product.code), normalize_code(item.unit), (po.supplier_code or "").strip())]
        total = po_totals.get(po.id, ZERO)
        #  Màn kho ghi tiền bằng đồng: dòng ngoại tệ quy theo tỷ giá của dòng (rỗng thì của đơn), như `opening_import`.
        rate = Decimal(str(item.exchange_rate or po.exchange_rate or 1)) or Decimal("1")
        share = (paid[po.code] / total * 100).quantize(Decimal("1")) if total > 0 else None
        out.append({"po_id": po.id, "po_item_id": item.id, "po_code": po.code, "supplier_name": po.supplier_name or "",
                    "order_date": date.fromisoformat(po.order_date) if po.order_date else None,
                    "ordered_qty": Decimal(str(item.qty_order or 0)), "received_qty": Decimal(str(item.qty_received or 0)),
                    "unit_name": (item.unit or "").strip(),
                    "remaining_stock_qty": remaining * factor if factor is not None else None,
                    "remaining_qty": remaining, "remaining_elsewhere_qty": elsewhere,
                    "closed_label": _closed_label(po, item), "unit_price": (Decimal(str(item.price or 0)) * rate).quantize(Decimal("0.0001")),
                    "amount": Decimal(str(item.base_amount or 0)) or (Decimal(str(item.amount or 0)) * rate).quantize(Decimal("0.01")), "receipts": receipts.get(po.id, []),
                    "payment_requests": requests.get(po.code, []),
                    "payment_label": "" if share is None else ("Chưa trả" if share == 0 else f"Đã trả {min(share, 100)}%")})
    return out


def _with_company_names(db: Session, rows: list[dict]) -> list[dict]:
    """Ô kho con của màn 7 tách theo công ty (tồn tính riêng từng công ty, A1 19/12): thêm `company_name`, giữ thứ tự kho như
    cũ, trong một kho con xếp theo tên công ty."""
    from app.modules.company.model import Company

    ids = {r["company_id"] for r in rows if r["company_id"]}
    names = dict(db.query(Company.id, Company.name).filter(Company.id.in_(ids)).all()) if ids else {}
    first: dict[tuple, int] = {}
    for i, r in enumerate(rows):
        first.setdefault((r["site_id"], r["sub_id"]), i)
    for r in rows:
        r["company_name"] = names.get(r["company_id"], "")
    return sorted(rows, key=lambda r: (first[(r["site_id"], r["sub_id"])], r["company_name"], r["brand_name"]))


def _add_serial_counts(viewer: Viewer, product: Product, site, tree, warehouse_ids, params: dict, kpi: dict, subs: list[dict],
                       serials: bool) -> None:
    """S2, S3 (plan 261223 bản 0.4, R5, R6): `kpi.serial_in_stock_qty` (seri đang Trong kho, cùng lọc kho, công ty, thương hiệu
    với ô số), `kpi.serial_left_qty` (đã ra, chỉ khi xem Kho tổng: seri đã ra không còn kho); mỗi dòng kho con có `serial_qty` và
    `serial_ranges` (dải gọn). Tử số chỉ đếm seri ở các ngăn ô tồn cộng; cột kho con đếm mọi seri của ngăn đó. Mã chưa từng có
    seri thì các khóa này là None."""
    for row in subs:
        row["serial_qty"] = row["serial_ranges"] = None
    kpi["serial_in_stock_qty"] = kpi["serial_left_qty"] = None
    if not serials:
        return
    company_id, brand_id = param_int(params, "company_id"), param_int(params, "brand_id")
    cells, counted = item_serials.in_stock_by_cell(viewer, tree, product.id, warehouse_ids, company_id, brand_id)
    for row in subs:
        found = cells.get((row["sub_id"], row["brand_id"], row["company_id"]), [])
        row["serial_qty"], row["serial_ranges"] = len(found), compact_ranges(found)
    kpi["serial_in_stock_qty"] = counted
    if site is None:
        kpi["serial_left_qty"] = item_serials.out_count(viewer, product.id, company_id, brand_id)


def build_item_detail(viewer: Viewer, product_code: str, params: dict) -> dict:
    db = viewer.db
    product = db.query(Product).filter(Product.code == product_code).first()
    if product is None:
        raise HTTPException(404, "Không thấy mã hàng")
    tree = load_tree(db)
    site_id = param_int(params, "site_id")
    site = load_site(db, site_id) if site_id is not None else None
    warehouse_ids = tree.sub_ids(site.id) if site is not None else None
    subs = sub_rows(viewer, params, product_ids={product.id}, site_id=site.id if site is not None else None, by_company=True)
    sub_out = _with_company_names(db, [
        {k: r[k] for k in ("site_id", "site_name", "sub_id", "sub_name", "sub_kind", "site_kind", "brand_id", "brand_name",
                           "company_id", "qty", "value", "last_in_date", "last_in_doc_id", "last_in_doc_code")}
        for r in subs])
    transit = transit_lines(viewer, tree, product.id, param_int(params, "brand_id"), param_int(params, "company_id"),
                            site.id if site is not None else None)
    serials = item_serials.has_serials(db, product.id)
    #  Màn Lô hàng đợt 1 (plan 261229 bản 0.3) đọc bảng phiếu và bảng ĐMH ở hai đường riêng có trang, lọc, xếp: gửi
    #  `with_moves=0`, `with_orders=0` thì không tính hai khối đó (khóa trả None). Không gửi thì như cũ (màn Quét mã, Trợ lý).
    with_moves = str(params.get("with_moves") or "1").strip() != "0"
    with_orders = str(params.get("with_orders") or "1").strip() != "0"
    period, moves, moves_total, moves_opening = _period_and_moves(viewer, product, tree, warehouse_ids, params, serials,
                                                                  with_moves)
    kpi = _kpi(viewer, product, site, params, tree)
    _add_serial_counts(viewer, product, site, tree, warehouse_ids, params, kpi, sub_out, serials)
    return {"product": {"id": product.id, "code": product.code, "name": product.name, "brand_name": "",   # tồn tách theo thương hiệu ở `subs`
                        "group_name": product.item_group or "", "item_role": int(product.item_role or 0), "unit_name": product.unit if product.stock_unit_id else ""},
            "site": {"id": site.id, "name": site.name} if site is not None else None,
            "sites": [{"id": s.id, "name": s.name} for s in tree.all_sites()],
            "has_serials": serials, "kpi": kpi, "subs": sub_out, "transit": transit, "period": period, "moves": moves, "moves_total": moves_total,
            "moves_opening_qty": moves_opening["qty"], "moves_opening_value": moves_opening["value"],
            "purchase_orders": _purchase_orders(viewer, product, period is not None, param_int(params, "company_id"),
                                                [w.code for w in [site, *tree.subs_of.get(site.id, [])]] if site is not None else None)
            if with_orders else None,
            "can_see_value": viewer.can_value, "can_see_incoming": viewer.can_incoming,
            "scope_message": viewer.scope_message}
