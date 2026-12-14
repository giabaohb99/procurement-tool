"""Phiếu đề nghị tạm ứng thu mua (PĐNTU): lập cho một đơn mua hàng, duyệt, ghi nhận đã chi, rồi cấn trừ trên phiếu đề nghị
thanh toán (PĐNTT) của chính đơn đó.

Bất biến:
- Tổng phiếu = tổng các dòng chi phí; phiếu chỉ sửa / xóa khi còn Nháp.
- Chỉ phiếu ĐÃ THANH TOÁN (tiền đã tới tay người đề nghị) mới cấn trừ được.
- Tổng đã cấn trừ của một phiếu không bao giờ vượt tổng phiếu. Số còn cấn trừ được tính khi đọc (xem `settled_map`).
"""
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.advance_codes import (ADVANCE_PAYMENT_METHOD_LABELS, ADVANCE_STATUS_LABELS, AdvancePaymentMethod,
                                    AdvanceStatus)
from app.core.audit import record
from app.core.base_model import mark_deleted
from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine
from app.modules.purchase_order.model import POItem, PurchaseOrder

from .model import AdvanceRequest, AdvanceRequestLine, PaymentRequestAdvance
from .schema import AdvanceOffsetIn, AdvanceRequestCreate, AdvanceRequestUpdate

ENTITY = "advance_request"
FILTERABLE = ["code", "po_code", "supplier_code", "supplier_name", "status", "request_date", "payment_method"]
EPSILON = 0.01

#  Trạng thái NGUỒN hợp lệ cho từng bước — gọi thẳng API cũng không nhảy cóc được.
ALLOWED_FROM: dict[AdvanceStatus, tuple[AdvanceStatus, ...]] = {
    AdvanceStatus.SUBMITTED: (AdvanceStatus.DRAFT,),
    AdvanceStatus.APPROVED: (AdvanceStatus.SUBMITTED,),
    AdvanceStatus.DRAFT: (AdvanceStatus.SUBMITTED,),       # từ chối: trả về Nháp
    AdvanceStatus.PAID: (AdvanceStatus.APPROVED,),
}


def status_label(value: int) -> str:
    try:
        return ADVANCE_STATUS_LABELS[AdvanceStatus(int(value))]
    except (ValueError, KeyError):
        return ""


def method_label(value: int) -> str:
    try:
        return ADVANCE_PAYMENT_METHOD_LABELS[AdvancePaymentMethod(int(value))]
    except (ValueError, KeyError):
        return ""


def _norm_method(value) -> int:
    try:
        return int(AdvancePaymentMethod(int(value)))
    except (ValueError, TypeError) as exc:
        raise HTTPException(400, "Hình thức tạm ứng không hợp lệ") from exc


def get_live(db: Session, rid: int) -> AdvanceRequest:
    req = db.get(AdvanceRequest, rid)
    if not req or req.is_deleted:
        raise HTTPException(404, "Không tìm thấy phiếu đề nghị tạm ứng")
    return req


def lines_of(db: Session, rid: int) -> list[AdvanceRequestLine]:
    return (db.query(AdvanceRequestLine).filter(AdvanceRequestLine.request_id == rid)
            .order_by(AdvanceRequestLine.id).all())


def _build_lines(db: Session, po: PurchaseOrder, data_lines) -> list[dict]:
    """Soát và chụp tên hàng cho từng dòng chi phí; dòng 0 đồng bị loại, dòng trỏ sai đơn bị từ chối."""
    items = {it.id: it for it in db.query(POItem).filter(POItem.po_id == po.id).all()}
    rows: list[dict] = []
    for ln in data_lines or []:
        amount = round(float(ln.amount or 0), 2)
        if amount <= 0:
            continue
        item = None
        if ln.po_item_id:
            item = items.get(int(ln.po_item_id))
            if item is None:
                raise HTTPException(400, f"Dòng hàng không thuộc đơn {po.code}")
        rows.append({
            "po_item_id": item.id if item else 0,
            "product_code": item.product_code if item else "",
            "product_name": item.product_name if item else "",
            "description": (ln.description or "").strip(),
            "amount": amount,
            "note": (ln.note or "").strip(),
        })
    if not rows:
        raise HTTPException(400, "Phiếu phải có ít nhất một khoản chi phí tạm ứng lớn hơn 0")
    return rows


def _default_content(po: PurchaseOrder) -> str:
    supplier = po.supplier_name or po.supplier_code
    return f"Tạm ứng chi phí cho đơn mua hàng {po.code}" + (f" - {supplier}" if supplier else "")


def create_request(db: Session, data: AdvanceRequestCreate, po: PurchaseOrder, user_id: int) -> AdvanceRequest:
    """`po` phải do controller nạp qua `get_scoped` — service không tự kiểm phạm vi."""
    from app.modules.payment_request.service import resolve_creator_dept_id

    if po.status == "cancelled":
        raise HTTPException(400, f"Đơn {po.code} đã hủy, không lập đề nghị tạm ứng được")
    rows = _build_lines(db, po, data.lines)
    req = AdvanceRequest(
        po_id=po.id, po_code=po.code, supplier_code=po.supplier_code or "", supplier_name=po.supplier_name or "",
        company_id=int(po.company_id or 0), department_id=resolve_creator_dept_id(db, user_id),
        request_date=data.request_date or datetime.now().strftime("%Y-%m-%d"),
        content=(data.content or "").strip() or _default_content(po),
        payment_method=_norm_method(data.payment_method),
        bank_account_name=data.bank_account_name or "", bank_account_no=data.bank_account_no or "",
        bank_name=data.bank_name or "", note=data.note or "",
        total=round(sum(r["amount"] for r in rows), 2), status=int(AdvanceStatus.DRAFT),
        created_by=user_id, updated_by=user_id)
    db.add(req)
    db.flush()
    req.code = f"PDNTU{req.id:05d}"
    for r in rows:
        db.add(AdvanceRequestLine(request_id=req.id, created_by=user_id, updated_by=user_id, **r))
    db.commit()
    record(db, user_id, ENTITY, req.id, "create", doc_code=req.code)
    return req


def update_request(db: Session, rid: int, data: AdvanceRequestUpdate, user_id: int) -> AdvanceRequest:
    req = get_live(db, rid)
    if req.status != int(AdvanceStatus.DRAFT):
        raise HTTPException(400, "Chỉ sửa được phiếu đề nghị tạm ứng ở trạng thái Nháp")
    for field in ("request_date", "content", "bank_account_name", "bank_account_no", "bank_name", "note"):
        value = getattr(data, field)
        if value is not None:
            setattr(req, field, value)
    if data.payment_method is not None:
        req.payment_method = _norm_method(data.payment_method)
    if data.lines is not None:
        po = db.get(PurchaseOrder, req.po_id)
        if po is None:
            raise HTTPException(400, "Đơn mua hàng của phiếu không còn tồn tại")
        rows = _build_lines(db, po, data.lines)
        db.query(AdvanceRequestLine).filter(AdvanceRequestLine.request_id == rid).delete()
        for r in rows:
            db.add(AdvanceRequestLine(request_id=rid, created_by=user_id, updated_by=user_id, **r))
        req.total = round(sum(r["amount"] for r in rows), 2)
    req.updated_by = user_id
    db.commit()
    record(db, user_id, ENTITY, rid, "update", doc_code=req.code)
    db.refresh(req)
    return req


def delete_request(db: Session, rid: int, user_id: int) -> None:
    req = get_live(db, rid)
    if req.status != int(AdvanceStatus.DRAFT):
        raise HTTPException(400, "Chỉ xóa được phiếu đề nghị tạm ứng ở trạng thái Nháp")
    mark_deleted(req, user_id)
    db.commit()
    record(db, user_id, ENTITY, rid, "delete", f"Xóa mềm phiếu {req.code}", doc_code=req.code)


def _move(db: Session, rid: int, target: AdvanceStatus, user_id: int, action: str, reason: str = "") -> AdvanceRequest:
    #  Khóa dòng để hai người bấm cùng lúc không cùng qua được bước kiểm trạng thái (SQLite bỏ qua khóa, vô hại).
    req = (db.query(AdvanceRequest).filter(AdvanceRequest.id == rid, AdvanceRequest.is_deleted.is_(False))
           .with_for_update().first())
    if not req:
        raise HTTPException(404, "Không tìm thấy phiếu đề nghị tạm ứng")
    if AdvanceStatus(req.status) not in ALLOWED_FROM[target]:
        raise HTTPException(
            400, f"Phiếu đang ở trạng thái \"{status_label(req.status)}\", không thực hiện được thao tác này. "
                 "Tải lại trang để xem trạng thái mới nhất.")
    now = datetime.utcnow()
    if target == AdvanceStatus.SUBMITTED:
        if float(req.total or 0) <= 0:
            raise HTTPException(400, "Phiếu chưa có khoản chi phí tạm ứng nào")
        if req.payment_method == int(AdvancePaymentMethod.TRANSFER) and not (
                (req.bank_account_no or "").strip() and (req.bank_name or "").strip()):
            raise HTTPException(400, "Hình thức Chuyển khoản cần đủ số tài khoản và ngân hàng thụ hưởng")
        req.reject_reason = ""
    elif target == AdvanceStatus.APPROVED:
        req.approved_by, req.approved_at = user_id, now
    elif target == AdvanceStatus.DRAFT:
        if not reason:
            raise HTTPException(400, "Từ chối phải ghi lý do")
        req.reject_reason = reason
        req.approved_by, req.approved_at = 0, None
    elif target == AdvanceStatus.PAID:
        req.paid_by, req.paid_at = user_id, now
    req.status = int(target)
    req.updated_by = user_id
    db.commit()
    record(db, user_id, ENTITY, rid, action, reason, doc_code=req.code)
    db.refresh(req)
    return req


def submit(db: Session, rid: int, user_id: int) -> AdvanceRequest:
    return _move(db, rid, AdvanceStatus.SUBMITTED, user_id, "submitted")


def can_decide(db: Session, req: AdvanceRequest, user_id: int) -> bool:
    """Người này được duyệt / từ chối phiếu này không: người lập KHÔNG tự quyết phiếu của mình (người chủ chốt 10/12/2026).

    Ngoại lệ duy nhất là Quản trị hệ thống, để chạy trọn luồng khi kiểm thử (sổ /ui C-06)."""
    if int(req.created_by or 0) != int(user_id or 0):
        return True
    from app.core.privilege_escalation import is_system_admin
    return is_system_admin(db, user_id)


def _block_self_decision(db: Session, rid: int, user_id: int) -> None:
    if not can_decide(db, get_live(db, rid), user_id):
        raise HTTPException(403, "Người lập không tự duyệt hay từ chối phiếu đề nghị tạm ứng của chính mình")


def approve(db: Session, rid: int, user_id: int) -> AdvanceRequest:
    _block_self_decision(db, rid, user_id)
    return _move(db, rid, AdvanceStatus.APPROVED, user_id, "approved")


def reject(db: Session, rid: int, user_id: int, reason: str) -> AdvanceRequest:
    _block_self_decision(db, rid, user_id)
    return _move(db, rid, AdvanceStatus.DRAFT, user_id, "reject", (reason or "").strip())


def mark_paid(db: Session, rid: int, user_id: int) -> AdvanceRequest:
    return _move(db, rid, AdvanceStatus.PAID, user_id, "paid")


# ============================== CẤN TRỪ VÀO PHIẾU ĐỀ NGHỊ THANH TOÁN ==============================

def _live_link_query(db: Session):
    """Các dòng cấn trừ còn hiệu lực: phiếu đề nghị thanh toán chưa xóa và chưa bị từ chối."""
    return (db.query(PaymentRequestAdvance)
            .join(PaymentRequest, PaymentRequest.id == PaymentRequestAdvance.payment_request_id)
            .filter(PaymentRequest.is_deleted.is_(False), PaymentRequest.status != "cancelled"))


def settled_map(db: Session, advance_ids: list[int], exclude_payment_request_id: int = 0) -> dict[int, float]:
    """advance_id → tổng đã cấn trừ trên các phiếu đề nghị thanh toán còn hiệu lực."""
    if not advance_ids:
        return {}
    q = (_live_link_query(db).with_entities(PaymentRequestAdvance.advance_id, func.sum(PaymentRequestAdvance.amount))
         .filter(PaymentRequestAdvance.advance_id.in_(advance_ids)))
    if exclude_payment_request_id:
        q = q.filter(PaymentRequestAdvance.payment_request_id != exclude_payment_request_id)
    return {int(aid): round(float(total or 0), 2) for aid, total in q.group_by(PaymentRequestAdvance.advance_id).all()}


def available_of(req: AdvanceRequest, settled: float) -> float:
    """Số còn cấn trừ được: chỉ phiếu Đã thanh toán mới có."""
    if req.status != int(AdvanceStatus.PAID):
        return 0.0
    return max(0.0, round(float(req.total or 0) - settled, 2))


def replace_settlement(db: Session, payment_request: PaymentRequest, offsets: list[AdvanceOffsetIn], user_id: int,
                       *, commit: bool = True) -> float:
    """Ghi lại TOÀN BỘ phần cấn trừ tạm ứng của một phiếu đề nghị thanh toán (thay bộ cũ). Trả tổng cấn trừ.

    Soát cứng: phiếu thanh toán còn Nháp; mỗi phiếu tạm ứng đã thanh toán, cùng đơn với một dòng của phiếu thanh toán, và
    số cấn trừ không vượt số còn lại (không tính phần chính phiếu này đang giữ).
    """
    if payment_request.status != "draft":
        raise HTTPException(400, "Chỉ sửa phần cấn trừ tạm ứng khi phiếu đề nghị thanh toán còn Nháp")
    wanted: dict[int, float] = {}
    for off in offsets or []:
        amount = round(float(off.amount or 0), 2)
        if amount > EPSILON:
            wanted[int(off.advance_id)] = round(wanted.get(int(off.advance_id), 0) + amount, 2)
    po_codes = {(ln.po_code or "").strip() for ln in db.query(PaymentRequestLine)
                .filter(PaymentRequestLine.request_id == payment_request.id).all()}
    po_codes.discard("")
    settled = settled_map(db, list(wanted), exclude_payment_request_id=payment_request.id)
    #  Khóa các phiếu tạm ứng đang cấn trừ: hai phiếu thanh toán lập cùng lúc không cùng ăn một khoản tạm ứng.
    advances = {a.id: a for a in db.query(AdvanceRequest)
                .filter(AdvanceRequest.id.in_(list(wanted) or [0]), AdvanceRequest.is_deleted.is_(False))
                .with_for_update().all()}
    for advance_id, amount in wanted.items():
        adv = advances.get(advance_id)
        if adv is None:
            raise HTTPException(400, "Phiếu đề nghị tạm ứng cấn trừ không tồn tại")
        if adv.status != int(AdvanceStatus.PAID):
            raise HTTPException(400, f"Phiếu {adv.code} chưa ở trạng thái Đã thanh toán nên chưa cấn trừ được")
        if adv.po_code not in po_codes:
            raise HTTPException(400, f"Phiếu {adv.code} tạm ứng cho đơn {adv.po_code}, không thuộc đơn nào trên phiếu "
                                     "đề nghị thanh toán này")
        left = available_of(adv, settled.get(advance_id, 0))
        if amount > left + EPSILON:
            raise HTTPException(400, f"Phiếu {adv.code} chỉ còn {left:,.0f} đ chưa cấn trừ, không cấn trừ {amount:,.0f} đ được")
    db.query(PaymentRequestAdvance).filter(PaymentRequestAdvance.payment_request_id == payment_request.id).delete()
    for advance_id, amount in wanted.items():
        db.add(PaymentRequestAdvance(payment_request_id=payment_request.id, advance_id=advance_id, amount=amount,
                                     created_by=user_id, updated_by=user_id))
    total = round(sum(wanted.values()), 2)
    if commit:
        db.commit()
        record(db, user_id, "payment_request", payment_request.id, "update",
               f"Cấn trừ tạm ứng {total:,.0f} đ" if total else "Bỏ cấn trừ tạm ứng", doc_code=payment_request.code)
    return total


def attach_on_create(db: Session, created: list[PaymentRequest], offsets: list[AdvanceOffsetIn], user_id: int) -> None:
    """Gắn phần cấn trừ gửi kèm lúc TẠO phiếu đề nghị thanh toán.

    Một lần tạo có thể tách nhiều phiếu (mỗi NCC một phiếu): mỗi phiếu tạm ứng gắn vào phiếu ĐẦU TIÊN có dòng thuộc đúng
    đơn của nó. Không tìm ra phiếu nào thì từ chối, không lặng lẽ bỏ qua.
    """
    if not offsets:
        return
    po_codes_by_req: dict[int, set[str]] = {}
    for req in created:
        po_codes_by_req[req.id] = {(ln.po_code or "").strip() for ln in db.query(PaymentRequestLine)
                                   .filter(PaymentRequestLine.request_id == req.id).all()}
    grouped: dict[int, list[AdvanceOffsetIn]] = {}
    for off in offsets:
        adv = db.get(AdvanceRequest, int(off.advance_id))
        target = next((req for req in created if adv and adv.po_code in po_codes_by_req[req.id]), None)
        if target is None:
            raise HTTPException(400, "Phiếu tạm ứng cấn trừ không thuộc đơn nào trong các khoản đề nghị thanh toán đã chọn")
        grouped.setdefault(target.id, []).append(off)
    by_id = {req.id: req for req in created}
    for req_id, offs in grouped.items():
        replace_settlement(db, by_id[req_id], offs, user_id)


def settlement_of_payment_request(db: Session, payment_request: PaymentRequest) -> dict:
    """Khối "Đã tạm ứng" của một phiếu đề nghị thanh toán: các phiếu tạm ứng được cấn trừ, tổng, và số chênh.

    `net_amount` = tổng đề nghị thanh toán - tổng cấn trừ: dương là công ty còn phải chi thêm, âm là người đề nghị phải
    hoàn lại cho công ty.
    """
    links = (db.query(PaymentRequestAdvance).filter(PaymentRequestAdvance.payment_request_id == payment_request.id)
             .order_by(PaymentRequestAdvance.id).all())
    advances = {a.id: a for a in db.query(AdvanceRequest)
                .filter(AdvanceRequest.id.in_([ln.advance_id for ln in links] or [0])).all()}
    items = []
    for link in links:
        adv = advances.get(link.advance_id)
        items.append({"advance_id": link.advance_id, "code": adv.code if adv else "",
                      "request_date": adv.request_date if adv else "", "content": adv.content if adv else "",
                      "po_code": adv.po_code if adv else "", "advance_total": float(adv.total or 0) if adv else 0.0,
                      "amount": float(link.amount or 0)})
    total = round(sum(it["amount"] for it in items), 2)
    net = round(float(payment_request.total or 0) - total, 2)
    return {"items": items, "advance_total": total, "net_amount": net,
            "remaining_to_pay": max(0.0, net), "refund_to_company": max(0.0, -net)}
