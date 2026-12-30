"""Công nợ nơi gia công (plan mục 10, điều 23, 25, 49; thiết kế dữ liệu mục 14; hợp đồng API 8.1).

Mỗi lần nhập loại 1, 2, 3 (thành phẩm, mẫu, dư) của dòng có đơn giá là một khoản trong sổ phải trả của Thu mua
(`payable.upsert`, chạy lại không nhân đôi theo `source_type`, `ref_type`, `ref_id`). Chỉ THÊM nguồn `production`; không đổi
hành vi của `goods`, `shipping`, `import_cost`.

- Tiền trước thuế = `posted_qty` × đơn giá; thuế theo thuế suất của NƠI GIA CÔNG (điều 49, tạm): mọi chỗ lấy thuế suất đi qua
  `vat_rate_of`. Khoản đã có thì giữ thuế suất lúc sinh khoản (tỉ lệ thuế / tiền đã ghi), để đổi thuế suất trên hồ sơ nơi gia
  công không làm đổi khoản cũ.
- Lần nhập gỡ khỏi sổ (`posted_qty` 0) hoặc dòng xóa đơn giá thì GỠ khoản (như `payable.remove` của luồng goods); khoản đã có
  tiền trả hoặc đã có yêu cầu thanh toán thì giữ nguyên số và nhắc (cảnh báo trả về cả luồng nhập kho lẫn sửa đơn giá).
- Khoản thuộc công ty của đơn và phòng của người phụ trách đơn (điều 49).
"""
from decimal import Decimal

from sqlalchemy.orm import Session

from .model import ProductionOrder, ProductionOrderLine, ProductionReceipt

SOURCE = "production"
REF_TYPE = "production_receipt"
PRODUCED_KINDS = (1, 2, 3)
ZERO = Decimal("0")


def vat_rate_of(db: Session, order: ProductionOrder) -> Decimal:
    """Thuế suất gia công của đơn (tỉ lệ, ví dụ 0.08). Plan điều 49: lấy cột `vat` của nơi gia công; số lớn hơn 1 coi là phần
    trăm (8 -> 0.08). Trống hoặc 0 là không tính thuế. CHỖ DUY NHẤT lấy thuế suất: đổi nguồn chỉ sửa ở đây."""
    from app.modules.supplier.model import Supplier

    return vat_rate_from(db.query(Supplier.vat).filter(Supplier.id == order.processor_id).scalar())


def vat_rate_from(raw) -> Decimal:
    """Đổi cột `vat` của nơi gia công ra tỉ lệ (dùng chung với gói đơn, hợp đồng 0.9 điều 72, để không thêm câu đọc)."""
    rate = Decimal(str(raw or 0))
    if rate > 1:
        rate = rate / 100
    return rate if rate > 0 else ZERO


def _money(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.01")))


def sync_payables(db: Session, order_line_ids) -> list[dict]:
    """Ghi lại khoản phải trả cho mọi lần nhập loại 1, 2, 3 của các dòng. Không commit. Trả cảnh báo (khoản đã có tiền trả hoặc
    đã có yêu cầu thanh toán mà số đổi)."""
    from app.modules.employee.model import Employee
    from app.modules.payable import service as pay_service
    from app.modules.payable.model import Payable
    from app.modules.supplier.model import Supplier

    ids = sorted({int(i) for i in order_line_ids if i})
    if not ids:
        return []
    db.flush()
    lines = {ln.id: ln for ln in db.query(ProductionOrderLine).filter(ProductionOrderLine.id.in_(ids))}
    receipts = (db.query(ProductionReceipt)
                .filter(ProductionReceipt.order_line_id.in_(ids), ProductionReceipt.kind.in_(PRODUCED_KINDS)).all())
    existing = {p.ref_id: p for p in db.query(Payable).filter(
        Payable.source_type == SOURCE, Payable.ref_type == REF_TYPE,
        Payable.ref_id.in_([r.id for r in receipts] or [0]))}
    orders = {o.id: o for o in db.query(ProductionOrder).filter(
        ProductionOrder.id.in_({ln.order_id for ln in lines.values()}))}
    warnings: list[dict] = []
    touched_orders = set()
    heads: dict[int, tuple] = {}
    for receipt in receipts:
        line = lines.get(receipt.order_line_id)
        order = orders.get(line.order_id) if line else None
        if line is None or order is None:
            continue
        current = existing.get(receipt.id)
        price = line.unit_price
        posted = receipt.posted_qty or ZERO
        #  Theo `posted_qty`, kể cả lần đã bỏ mà phiếu chưa gỡ được (hàng còn trong sổ kho); gỡ xong thì `posted_qty` 0
        #  (rà chéo của Agent 3, cùng luật với `apply_receipt_totals`).
        amount = (posted * price) if price is not None else ZERO
        if current is None and amount <= 0:
            continue   # chưa có đơn giá hoặc chưa vào sổ: chưa sinh khoản
        #  Chỉ hỏi tiền trả / yêu cầu thanh toán khi số thật sự đổi (`and` dừng sớm): dòng có trăm lần nhập không đọc trăm lần
        #  `tab_payment_request_line` mỗi lượt (đo H15 của Agent 3).
        if (current is not None and abs(float(current.amount or 0) - _money(amount)) > 0.005
                and (float(current.paid_amount or 0) > 0 or _has_request(db, current))):
            #  Thiết kế dữ liệu mục 14: khoản đã có tiền trả hoặc yêu cầu thanh toán thì GIỮ NGUYÊN số và nhắc (không để
            #  công nợ âm, không đổi số Tài chính đang chi); Tài chính xử lý rồi tính lại bằng sửa đơn giá hoặc lần nhập.
            warnings.append({"code": "payable_has_payment", "field": "",
                             "message": f"Khoản của lần nhập {receipt.receipt_no} ({line.product_code}) đã có thanh "
                                        "toán hoặc yêu cầu thanh toán nên giữ nguyên số; kiểm lại với Tài chính"})
            touched_orders.add(order.id)
            continue
        if current is not None and amount <= 0:
            #  Lần nhập gỡ khỏi sổ hoặc dòng xóa đơn giá, khoản chưa có gì: gỡ hẳn như luồng goods (`payable.remove`).
            db.delete(current)
            db.flush()
            touched_orders.add(order.id)
            continue
        if current is not None and float(current.amount or 0) > 0:
            rate = Decimal(str(current.vat or 0)) / Decimal(str(current.amount))
        else:
            rate = vat_rate_of(db, order)
        if order.id not in heads:   # một đơn một nơi gia công, một người phụ trách: đọc một lần (rà của Agent 3)
            supplier = db.get(Supplier, order.processor_id)
            owner = db.get(Employee, order.owner_id) if order.owner_id else None
            heads[order.id] = (supplier, (owner.department_id if owner else 0) or 0)
        supplier, department_id = heads[order.id]
        values = {"company_id": order.company_id, "supplier_code": supplier.code if supplier else "",
                  "supplier_name": supplier.name if supplier else "", "po_code": order.code or "",
                  "invoice_no": (receipt.invoice_no or "")[:50],
                  "incur_date": receipt.doc_date.isoformat() if receipt.doc_date else "",
                  "amount": _money(amount), "vat": _money(amount * rate), "department_id": department_id}
        if current is not None and _same(current, values):
            continue   # không đổi gì: bỏ qua, khỏi đọc lại khoản (dòng có trăm lần nhập, rà đo H15 của Agent 3)
        pay_service.upsert(
            db, source_type=SOURCE, ref_type=REF_TYPE, ref_id=receipt.id, po_id=0,
            due_days=pay_service.debt_days(supplier.payment_terms if supplier else ""), user_id=0, **values)
        touched_orders.add(order.id)
    for oid in touched_orders:
        _order_totals(db, orders[oid])
    return warnings


def _has_request(db: Session, p) -> bool:
    """Khoản đã nằm trong yêu cầu thanh toán còn hiệu lực chưa, theo ĐÚNG luật lúc chi (`payables_of_line`, gác công ty theo
    dòng như BM-039). `payable.payment_block_reason` chỉ đếm `payable_id` nên bỏ sót khoản thứ hai của một hóa đơn gom (ca DH63
    của Agent 3); hàm chung đó giữ nguyên cho luồng goods. Lọc trước các dòng có thể chạm khoản, rồi hỏi đúng hàm chung."""
    from sqlalchemy import and_, or_

    from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine
    from app.modules.payment_request.service import payables_of_line

    near = PaymentRequestLine.payable_id == p.id
    if (p.invoice_no or "").strip():
        near = or_(near, and_(PaymentRequestLine.po_code == (p.po_code or ""), PaymentRequestLine.invoice_no == p.invoice_no))
    rows = (db.query(PaymentRequest, PaymentRequestLine)
            .join(PaymentRequestLine, PaymentRequestLine.request_id == PaymentRequest.id)
            .filter(PaymentRequest.is_deleted.is_(False), PaymentRequest.source_type == SOURCE,
                    PaymentRequest.status.in_(ACTIVE_REQUEST_STATUSES), near).all())
    return any(p.id in {x.id for x in payables_of_line(db, req, ln)} for req, ln in rows)


def _same(current, values: dict) -> bool:
    for key, value in values.items():
        old = getattr(current, key)
        if isinstance(value, float):
            if abs(float(old or 0) - value) > 0.005:
                return False
        elif (old or type(value)()) != value:
            return False
    return True


def _order_totals(db: Session, order: ProductionOrder) -> None:
    """Hai cột cộng sẵn của đơn (lọc *còn nợ* ở danh sách): phải trả, đã trả.

    Nhiều người ghi sổ trên HAI dòng của cùng một đơn (rà chéo của Agent 3): khóa đơn trước rồi cộng bằng câu đọc có khóa
    (FOR SHARE) để thấy khoản lượt kia vừa commit, không lấy ảnh chụp cũ của giao dịch. Thứ tự khóa: dòng đơn, lần nhập, phiếu
    kho, rồi đơn (như `refresh_order` vốn ghi đơn), cuối cùng khoản phải trả."""
    from sqlalchemy import func

    from app.modules.payable.model import Payable

    db.flush()
    db.query(ProductionOrder.id).filter(ProductionOrder.id == order.id).with_for_update().all()
    receipt_ids = db.query(ProductionReceipt.id).filter(ProductionReceipt.order_id == order.id)
    total, paid = (db.query(func.coalesce(func.sum(Payable.total), 0), func.coalesce(func.sum(Payable.paid_amount), 0))
                   .filter(Payable.source_type == SOURCE, Payable.ref_type == REF_TYPE,
                           Payable.ref_id.in_(receipt_ids)).with_for_update(read=True).one())
    order.amount_payable = Decimal(str(total))
    order.amount_paid = Decimal(str(paid))


# ── đọc cho thẻ Công nợ nơi gia công (8.1) ───────────────────────────────────


ACTIVE_REQUEST_STATUSES = ("draft", "submitted", "approved", "paid")


def card(db: Session, order: ProductionOrder) -> dict:
    """Gói thẻ Công nợ nơi gia công (hợp đồng 8.1; điều 64 thêm `split`, trường mới của `entries`, `unpriced_lines`,
    `has_content`). Không đổi cách tính tiền."""
    from sqlalchemy import func

    from app.modules.catalog.model import Unit
    from app.modules.employee.model import Employee
    from app.modules.payable.model import Payable
    from app.modules.stock.model import StockDoc
    from app.modules.user.model import User

    from .common import dec

    line_rows = (db.query(ProductionOrderLine, Unit.name).outerjoin(Unit, Unit.id == ProductionOrderLine.unit_id)
                 .filter(ProductionOrderLine.order_id == order.id).order_by(ProductionOrderLine.line_no).all())
    lines = [ln for ln, _ in line_rows]
    units = {ln.id: name or "" for ln, name in line_rows}
    line_by_id = {ln.id: ln for ln in lines}
    rows = (db.query(Payable, ProductionReceipt, StockDoc.code, func.coalesce(Employee.full_name, User.email))
            .join(ProductionReceipt, ProductionReceipt.id == Payable.ref_id)
            .outerjoin(StockDoc, StockDoc.id == ProductionReceipt.stock_doc_id)
            .outerjoin(User, User.id == ProductionReceipt.created_by)
            .outerjoin(Employee, Employee.id == User.employee_id)
            .filter(Payable.source_type == SOURCE, Payable.ref_type == REF_TYPE,
                    ProductionReceipt.order_id == order.id)
            .order_by(ProductionReceipt.doc_date, ProductionReceipt.id).all())
    totals = {p.id: _cents(p.total) for p, _, _, _ in rows}
    requests, requested_ids, requested, per_payable, pending_of = _requests_of(db, order, totals)
    entries = []
    kept_any = False
    split = {"paid": ZERO, "pending": ZERO, "unrequested": ZERO}
    for p, receipt, doc_code, creator in rows:
        line = line_by_id.get(receipt.order_line_id)
        remaining = float(p.total or 0) - float(p.paid_amount or 0)
        #  Plan điều 50: khoản đã có đề nghị hoặc đã trả thì giữ số khi lần nhập bị bỏ hoặc đơn giá đổi; cờ báo số đang ghi
        #  khác số tính theo lần nhập để người dùng xử lý với Tài chính.
        price = line.unit_price if line is not None else None
        expected = _money((receipt.posted_qty or ZERO) * price) if price is not None else 0.0
        kept = abs(float(p.amount or 0) - expected) > 0.005
        kept_any = kept_any or kept
        #  Điều 64: ba phần không chồng nhau của khoản, cộng lại đúng `total`.
        total = totals[p.id]
        paid_part = min(max(_cents(p.paid_amount), ZERO), total)
        pending_part = min(pending_of.get(p.id, ZERO), total - paid_part)
        parts = {"paid": paid_part, "pending": pending_part, "unrequested": total - paid_part - pending_part}
        for key, value in parts.items():
            split[key] += value
        entries.append({
            "payable_id": p.id, "date": receipt.doc_date, "stock_doc_code": doc_code or "",
            #  Agent 6, A1 30/12: bấm dòng mở được phiếu nhập (phiếu kho ở phân hệ Kho) và lần nhập (popup dòng đơn).
            "stock_doc_id": receipt.stock_doc_id, "receipt_id": receipt.id, "order_line_id": receipt.order_line_id,
            "product_code": line.product_code if line else "", "qty": dec(receipt.posted_qty),
            "unit_price": dec(line.unit_price) if line and line.unit_price is not None else None,
            "amount": dec(Decimal(str(p.amount or 0))), "vat": dec(Decimal(str(p.vat or 0))),
            "total": dec(Decimal(str(p.total or 0))),
            "not_requested": remaining > 0.005 and p.id not in requested_ids,
            "kept": kept, "expected_amount": dec(Decimal(str(expected))),
            "invoice_no": receipt.invoice_no or "", "receipt_creator_name": creator or "",
            **{key: dec(value) for key, value in parts.items()},
            "payment_requests": per_payable.get(p.id, []),
        })
    payable = sum(float(p.total or 0) for p, _, _, _ in rows)
    paid = sum(float(p.paid_amount or 0) for p, _, _, _ in rows)
    unpriced = [{"order_line_id": ln.id, "product_code": ln.product_code, "qty": dec(ln.qty_produced),
                 "unit_name": units[ln.id]}
                for ln in lines if ln.unit_price is None and (ln.qty_produced or ZERO) > 0]
    return {
        "vat_rate": dec(vat_rate_of(db, order)),
        "payable": dec(Decimal(str(round(payable, 2)))), "requested": dec(Decimal(str(round(requested, 2)))),
        "paid": dec(Decimal(str(round(paid, 2)))), "remaining": dec(Decimal(str(round(payable - paid, 2)))),
        "split": {key: dec(value) for key, value in split.items()},
        "lines": [{"order_line_id": ln.id, "product_code": ln.product_code,
                   "unit_price": dec(ln.unit_price) if ln.unit_price is not None else None} for ln in lines],
        "entries": entries, "entries_total": dec(Decimal(str(round(payable, 2)))),
        "payment_requests": requests,
        "unpriced_lines": unpriced,
        "has_content": bool(rows or requests or unpriced),
        "warnings": ([{"code": "payable_kept",
                       "message": "Có khoản đã đề nghị hoặc đã trả vượt số phải trả theo lần nhập; xử lý với Tài chính"}]
                     if kept_any else []),
    }


def _cents(value) -> Decimal:
    return Decimal(str(value or 0)).quantize(Decimal("0.01"))


#  Yêu cầu thanh toán còn sống mà chưa chi: phần của khoản trong đó là *đang đề nghị* (điều 64).
PENDING_REQUEST_STATUSES = ("draft", "submitted", "approved")


def _requests_of(db: Session, order: ProductionOrder, totals: dict[int, Decimal]):
    """Yêu cầu thanh toán của đơn, các khoản đã được đề nghị, tổng đã đề nghị; thêm (điều 64) danh sách yêu cầu theo khoản
    kèm phần tiền của khoản, và phần *đang đề nghị* của từng khoản. Một dòng yêu cầu gom NHIỀU khoản cùng (số đơn, số hóa
    đơn) mà chỉ mang `payable_id` của khoản đầu (`payment_request.create_requests`), nên khoản nào được dòng phủ tính theo
    đúng luật lúc chi (`payables_of_line`). Rà của Agent 4: không vậy thì thẻ mời lập yêu cầu lần hai cho cùng hóa đơn. Số
    tiền của dòng chia lần lượt cho các khoản theo id, mỗi khoản tối đa bằng tổng phải trả của nó."""
    from sqlalchemy import func, or_

    from app.modules.employee.model import Employee
    from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine
    from app.modules.payment_request.service import STATUS_LABELS, payables_of_line
    from app.modules.user.model import User

    from .common import dec

    payable_ids = list(totals)
    if not payable_ids:
        return [], set(), 0.0, {}, {}
    #  Họ tên người lập (rà của Agent 2), không có hồ sơ nhân sự thì lùi về email.
    rows = (db.query(PaymentRequest, PaymentRequestLine, func.coalesce(Employee.full_name, User.email))
            .join(PaymentRequestLine, PaymentRequestLine.request_id == PaymentRequest.id)
            .outerjoin(User, User.id == PaymentRequest.created_by)
            .outerjoin(Employee, Employee.id == User.employee_id)
            .filter(PaymentRequest.is_deleted.is_(False), PaymentRequest.source_type == SOURCE,
                    or_(PaymentRequestLine.po_code == (order.code or ""), PaymentRequestLine.payable_id.in_(payable_ids)))
            .order_by(PaymentRequest.id, PaymentRequestLine.id).all())
    mine = set(payable_ids)
    seen: dict[int, dict] = {}
    requested_ids: set[int] = set()
    requested = 0.0
    per_payable: dict[int, dict[int, dict]] = {}
    pending: dict[int, Decimal] = {}
    for req, ln, creator in rows:
        covered = sorted({p.id for p in payables_of_line(db, req, ln)} & mine)
        if not covered:
            continue
        if req.status in ACTIVE_REQUEST_STATUSES:
            requested_ids |= set(covered)
            requested += float(ln.amount or 0)
        left = _cents(ln.amount)
        for pid in covered:
            part = min(left, totals[pid]) if left > 0 else ZERO
            left -= part
            item = per_payable.setdefault(pid, {}).setdefault(req.id, {
                "id": req.id, "code": req.code, "status": req.status,
                "status_label": STATUS_LABELS.get(req.status, req.status), "creator_name": creator or "",
                "amount": ZERO})
            item["amount"] += part
            if req.status in PENDING_REQUEST_STATUSES and not req.prepay:
                pending[pid] = pending.get(pid, ZERO) + part
        if req.id not in seen:
            seen[req.id] = {"id": req.id, "code": req.code, "date": req.request_date,
                            "amount": dec(Decimal(str(req.total or 0))), "status": req.status,
                            "status_label": STATUS_LABELS.get(req.status, req.status),
                            "creator_name": creator or "", "note": req.note or ""}
    by_payable = {pid: [{**item, "amount": dec(item["amount"])} for item in reqs.values()]
                  for pid, reqs in per_payable.items()}
    return list(seen.values()), requested_ids, requested, by_payable, pending


def refresh_orders_of_payables(db: Session, payable_ids) -> None:
    """Cộng lại hai cột tiền của các đơn có khoản trong `payable_ids` (gọi khi Tài chính chi tiền, rà của Agent 4)."""
    from app.modules.payable.model import Payable

    ids = [int(i) for i in payable_ids if i]
    if not ids:
        return
    receipt_ids = [r[0] for r in db.query(Payable.ref_id).filter(
        Payable.id.in_(ids), Payable.source_type == SOURCE, Payable.ref_type == REF_TYPE)]
    order_ids = {r[0] for r in db.query(ProductionReceipt.order_id).filter(ProductionReceipt.id.in_(receipt_ids or [0]))}
    for order in db.query(ProductionOrder).filter(ProductionOrder.id.in_(order_ids or [0])):
        _order_totals(db, order)


def resync_order(db: Session, order: ProductionOrder) -> list[dict]:
    """Đổi người phụ trách hoặc công ty của đơn thì các khoản đã sinh đi theo (phòng, công ty). Không commit."""
    line_ids = [r[0] for r in db.query(ProductionOrderLine.id).filter(ProductionOrderLine.order_id == order.id)]
    return sync_payables(db, line_ids)


def prefill(db: Session, order: ProductionOrder) -> dict:
    """Điền sẵn yêu cầu thanh toán: nơi gia công, công ty, các khoản còn nợ chưa lập yêu cầu."""
    from app.modules.supplier.model import Supplier

    data = card(db, order)
    supplier = db.get(Supplier, order.processor_id)
    return {"source_type": SOURCE, "source_ref_id": order.id, "company_id": order.company_id,
            "supplier_code": supplier.code if supplier else "", "supplier_name": supplier.name if supplier else "",
            "payable_ids": [e["payable_id"] for e in data["entries"] if e["not_requested"]]}


def set_price(db: Session, order: ProductionOrder, line: ProductionOrderLine, unit_price, user) -> list[dict]:
    """Sửa đơn giá gia công của dòng (quyền `production_price.write`), tính lại khoản của các lần nhập đã có (điều 49)."""
    from app.core.audit import record

    from .order_service import _num

    actor = getattr(user, "id", 0) or 0
    old = line.unit_price
    line.unit_price = unit_price
    line.updated_by = actor
    warnings = sync_payables(db, [line.id])
    record(db, actor, "production_order", order.id, "update",
           f"Đơn giá gia công dòng {line.line_no} ({line.product_code}): {_num(old) if old is not None else '(trống)'} -> "
           f"{_num(Decimal(str(unit_price))) if unit_price is not None else '(trống)'}", doc_code=order.code or "",
           commit=False)
    db.commit()
    return warnings


def can_create_request(db: Session, order: ProductionOrder, user) -> bool:
    """Plan điều 51: nút *Tạo yêu cầu thanh toán* chỉ cho người có `payment_request.create` và phạm vi công nợ phủ ít nhất một
    khoản của đơn. Một câu."""
    from app.core.auth import get_perm_profile, user_has_permission
    from app.core.scoping import scope_condition
    from app.modules.payable.model import Payable

    if not user_has_permission(db, user, "payment_request", "create"):
        return False
    receipt_ids = db.query(ProductionReceipt.id).filter(ProductionReceipt.order_id == order.id)
    query = db.query(Payable.id).filter(Payable.source_type == SOURCE, Payable.ref_type == REF_TYPE,
                                        Payable.ref_id.in_(receipt_ids))
    cond = scope_condition(Payable, "payable", user, get_perm_profile(db, user), "read")
    if cond is not None:
        query = query.filter(cond)
    return query.first() is not None
