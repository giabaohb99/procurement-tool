"""Công nợ nơi gia công (plan mục 10, điều 23, 25, 49; thiết kế dữ liệu mục 14; hợp đồng API 8.1).

Mỗi lần nhập loại 1, 2, 3 (thành phẩm, mẫu, dư) của dòng có đơn giá là một khoản trong sổ phải trả của Thu mua
(`payable.upsert`, chạy lại không nhân đôi theo `source_type`, `ref_type`, `ref_id`). Chỉ THÊM nguồn `production`; không đổi
hành vi của `goods`, `shipping`, `import_cost`.

- Tiền trước thuế = `posted_qty` × đơn giá; thuế theo thuế suất của NƠI GIA CÔNG (điều 49, tạm): mọi chỗ lấy thuế suất đi qua
  `vat_rate_of`. Khoản đã có thì giữ thuế suất lúc sinh khoản (tỉ lệ thuế / tiền đã ghi), để đổi thuế suất trên hồ sơ nơi gia
  công không làm đổi khoản cũ.
- Lần nhập gỡ khỏi sổ (`posted_qty` 0) hoặc dòng xóa đơn giá thì khoản về 0; khoản đã có tiền trả hoặc đã có yêu cầu thanh toán
  thì vẫn về 0 nhưng nhắc.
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

    raw = db.query(Supplier.vat).filter(Supplier.id == order.processor_id).scalar()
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
    for receipt in receipts:
        line = lines.get(receipt.order_line_id)
        order = orders.get(line.order_id) if line else None
        if line is None or order is None:
            continue
        current = existing.get(receipt.id)
        price = line.unit_price
        posted = receipt.posted_qty or ZERO
        amount = (posted * price) if (price is not None and not receipt.is_cancelled) else ZERO
        if current is None and amount <= 0:
            continue   # chưa có đơn giá hoặc chưa vào sổ: chưa sinh khoản
        if current is not None and float(current.amount or 0) > 0:
            rate = Decimal(str(current.vat or 0)) / Decimal(str(current.amount))
        else:
            rate = vat_rate_of(db, order)
        if current is not None and abs(float(current.amount or 0) - _money(amount)) > 0.005 and (
                float(current.paid_amount or 0) > 0 or pay_service.payment_block_reason(db, current)):
            warnings.append({"code": "payable_has_payment",
                             "message": f"Khoản của lần nhập {receipt.receipt_no} ({line.product_code}) đã có thanh "
                                        "toán hoặc yêu cầu thanh toán; số tiền đã đổi, kiểm lại với Tài chính"})
        supplier = db.get(Supplier, order.processor_id)
        owner = db.get(Employee, order.owner_id) if order.owner_id else None
        pay_service.upsert(
            db, source_type=SOURCE, ref_type=REF_TYPE, ref_id=receipt.id, company_id=order.company_id,
            supplier_code=supplier.code if supplier else "", supplier_name=supplier.name if supplier else "",
            po_id=0, po_code=order.code or "", invoice_no=(receipt.invoice_no or "")[:50],
            incur_date=receipt.doc_date.isoformat() if receipt.doc_date else "",
            amount=_money(amount), vat=_money(amount * rate),
            due_days=pay_service.debt_days(supplier.payment_terms if supplier else ""), user_id=0,
            department_id=(owner.department_id if owner else 0) or 0)
        touched_orders.add(order.id)
    for oid in touched_orders:
        _order_totals(db, orders[oid])
    return warnings


def _order_totals(db: Session, order: ProductionOrder) -> None:
    """Hai cột cộng sẵn của đơn (lọc *còn nợ* ở danh sách): phải trả, đã trả."""
    from sqlalchemy import func

    from app.modules.payable.model import Payable

    db.flush()
    receipt_ids = db.query(ProductionReceipt.id).filter(ProductionReceipt.order_id == order.id)
    total, paid = (db.query(func.coalesce(func.sum(Payable.total), 0), func.coalesce(func.sum(Payable.paid_amount), 0))
                   .filter(Payable.source_type == SOURCE, Payable.ref_type == REF_TYPE,
                           Payable.ref_id.in_(receipt_ids)).one())
    order.amount_payable = Decimal(str(total))
    order.amount_paid = Decimal(str(paid))


# ── đọc cho thẻ Công nợ nơi gia công (8.1) ───────────────────────────────────


ACTIVE_REQUEST_STATUSES = ("draft", "submitted", "approved", "paid")


def card(db: Session, order: ProductionOrder) -> dict:
    from app.modules.payable.model import Payable
    from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine
    from app.modules.payment_request.service import STATUS_LABELS
    from app.modules.stock.model import StockDoc
    from app.modules.user.model import User

    from .common import dec

    lines = (db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id)
             .order_by(ProductionOrderLine.line_no).all())
    line_by_id = {ln.id: ln for ln in lines}
    rows = (db.query(Payable, ProductionReceipt, StockDoc.code)
            .join(ProductionReceipt, ProductionReceipt.id == Payable.ref_id)
            .outerjoin(StockDoc, StockDoc.id == ProductionReceipt.stock_doc_id)
            .filter(Payable.source_type == SOURCE, Payable.ref_type == REF_TYPE,
                    ProductionReceipt.order_id == order.id)
            .order_by(ProductionReceipt.doc_date, ProductionReceipt.id).all())
    payable_ids = [p.id for p, _, _ in rows]
    requests = []
    requested_by_payable: dict[int, float] = {}
    if payable_ids:
        pr_rows = (db.query(PaymentRequest, PaymentRequestLine.payable_id, PaymentRequestLine.amount, User.email)
                   .join(PaymentRequestLine, PaymentRequestLine.request_id == PaymentRequest.id)
                   .outerjoin(User, User.id == PaymentRequest.created_by)
                   .filter(PaymentRequestLine.payable_id.in_(payable_ids), PaymentRequest.is_deleted.is_(False))
                   .order_by(PaymentRequest.id).all())
        seen = {}
        for req, payable_id, amount, creator in pr_rows:
            if req.status in ACTIVE_REQUEST_STATUSES:
                requested_by_payable[payable_id] = requested_by_payable.get(payable_id, 0) + float(amount or 0)
            if req.id not in seen:
                seen[req.id] = {"id": req.id, "code": req.code, "date": req.request_date,
                                "amount": dec(Decimal(str(req.total or 0))), "status": req.status,
                                "status_label": STATUS_LABELS.get(req.status, req.status),
                                "creator_name": creator or "", "note": req.note or ""}
        requests = list(seen.values())
    entries = []
    for p, receipt, doc_code in rows:
        line = line_by_id.get(receipt.order_line_id)
        remaining = float(p.total or 0) - float(p.paid_amount or 0)
        entries.append({
            "payable_id": p.id, "date": receipt.doc_date, "stock_doc_code": doc_code or "",
            "product_code": line.product_code if line else "", "qty": dec(receipt.posted_qty),
            "unit_price": dec(line.unit_price) if line and line.unit_price is not None else None,
            "amount": dec(Decimal(str(p.amount or 0))), "vat": dec(Decimal(str(p.vat or 0))),
            "total": dec(Decimal(str(p.total or 0))),
            "not_requested": remaining > 0.005 and requested_by_payable.get(p.id, 0) <= 0.005,
        })
    payable = sum(float(p.total or 0) for p, _, _ in rows)
    paid = sum(float(p.paid_amount or 0) for p, _, _ in rows)
    requested = sum(requested_by_payable.values())
    return {
        "vat_rate": dec(vat_rate_of(db, order)),
        "payable": dec(Decimal(str(round(payable, 2)))), "requested": dec(Decimal(str(round(requested, 2)))),
        "paid": dec(Decimal(str(round(paid, 2)))), "remaining": dec(Decimal(str(round(payable - paid, 2)))),
        "lines": [{"order_line_id": ln.id, "product_code": ln.product_code,
                   "unit_price": dec(ln.unit_price) if ln.unit_price is not None else None} for ln in lines],
        "entries": entries, "entries_total": dec(Decimal(str(round(payable, 2)))),
        "payment_requests": requests,
    }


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

    actor = getattr(user, "id", 0) or 0
    old = line.unit_price
    line.unit_price = unit_price
    line.updated_by = actor
    warnings = sync_payables(db, [line.id])
    record(db, actor, "production_order", order.id, "update",
           f"Đơn giá gia công dòng {line.line_no} ({line.product_code}): {old if old is not None else '(trống)'} -> "
           f"{unit_price if unit_price is not None else '(trống)'}", doc_code=order.code or "", commit=False)
    db.commit()
    return warnings
