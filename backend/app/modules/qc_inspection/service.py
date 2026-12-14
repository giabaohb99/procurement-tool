"""Nghiệp vụ kiểm tra chất lượng và nhập kho thành phẩm gia công (kế hoạch 261207 P15; SX-DH-55…61). Hàm không commit.

- **Yêu cầu KTCL** lập từ một lần NCC báo có hàng: loại KCS (mặc định kiểm cả số báo) hoặc Lab (mặc định 2 mẫu).
  Trạng thái **tự chuyển** theo phiếu: có phiếu chưa xong → Đang thực hiện; có phiếu xong và không còn phiếu dở → Đã hoàn thành.
  Không bật *kiểm nhiều lần* thì một yêu cầu chỉ một phiếu.
- **Phiếu KCS** chốt: SL đạt + SL không đạt ≤ SL thực nhận; kết luận Đạt khi đủ phụ kiện, ngoại dạng đạt, chứng từ khớp và không
  có SL lỗi. *Đồng ý nhập kho* mặc định = có SL đạt. **Phiếu Lab**: Đạt khi số mẫu lỗi = 0 và mọi tiêu chí đạt; không chặn nhập
  kho (hàm lượng mất 14 ngày), Không đạt thì ghi vết để chuyển sự cố.
- **Nhập kho thành phẩm** (cổng chặn bật theo NCC, mặc định bật): phải có phiếu KCS xong và đồng ý nhập; nhập **phần đạt** vào tồn
  thực tế, **phần không đạt** vào tồn lỗi cùng kho; **không nhập vượt số đã kiểm**. Cổng tắt thì nhập cả số NCC báo. Mỗi lần
  báo chỉ nhập một lần. Xong thì cộng ngược lên lệnh → đơn sản xuất → đơn CRM, lệnh đủ số thì tự hoàn thành.
"""
from datetime import date, datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.decision_codes import DecisionAction
from app.core.production_codes import QcConclusion, QcKind, QcStatus, label_of
from app.core.stock_codes import StockBucket
from app.modules.decision_log.service import record_decision

from .model import QcInspection, QcRequest

ENTITY = "qc_inspection"
LAB_DEFAULT_SAMPLE = Decimal(2)


def _receipt(db: Session, receipt_id: int):
    from app.modules.outsource_order.model import OutsourceReceipt

    r = db.get(OutsourceReceipt, receipt_id) if receipt_id else None
    if r is None:
        raise HTTPException(404, "Không tìm thấy lần NCC báo có hàng")
    return r


def _order(db: Session, order_id: int):
    from app.modules.outsource_order.model import OutsourceOrder

    o = db.get(OutsourceOrder, order_id)
    if o is None or o.is_deleted:
        raise HTTPException(404, "Không tìm thấy lệnh gia công")
    return o


def create_request(db: Session, data, user) -> QcRequest:
    from app.core.utils import generate_code

    receipt = _receipt(db, data.receipt_id)
    order = _order(db, receipt.order_id)
    qty = data.qty_requested or (LAB_DEFAULT_SAMPLE if data.kind == QcKind.LAB else Decimal(receipt.qty))
    req = QcRequest(kind=int(data.kind), company_id=order.company_id, outsource_order_id=order.id, receipt_id=receipt.id,
                    product_code=order.product_code, product_name=order.product_name, qty_requested=qty,
                    due_date=data.due_date, assignee_user_id=data.assignee_user_id, priority=int(data.priority),
                    multi_inspection=data.multi_inspection, status=int(QcStatus.NOT_STARTED), note=data.note,
                    created_by=user.id, updated_by=user.id)
    req.code = generate_code(db, QcRequest, f"YCKT{date.today():%y%m}")
    db.add(req)
    db.flush()
    return req


def inspections_of(db: Session, request_id: int) -> list[QcInspection]:
    return db.query(QcInspection).filter(QcInspection.request_id == request_id).order_by(QcInspection.id).all()


def _apply(insp: QcInspection, data, kind: int) -> None:
    for k in ("qty_received", "qty_passed", "qty_failed", "accessories_ok", "appearance_ok", "documents_match", "lot_no",
              "mfg_date", "expiry_date", "sample_qty", "sample_failed", "defect_reason", "note"):
        if k in data.model_fields_set or insp.id is None:
            setattr(insp, k, getattr(data, k))
    if data.inspected_at:
        insp.inspected_at = data.inspected_at
    if "criteria" in data.model_fields_set or insp.id is None:
        insp.criteria = [c.model_dump() for c in data.criteria]
    if kind == QcKind.KCS and Decimal(insp.qty_passed) + Decimal(insp.qty_failed) > Decimal(insp.qty_received or 0):
        raise HTTPException(422, "SL đạt + SL không đạt vượt SL thực nhận")
    if kind == QcKind.LAB and Decimal(insp.sample_failed) > Decimal(insp.sample_qty or 0):
        raise HTTPException(422, "Số mẫu lỗi vượt số mẫu kiểm")


def _conclude(insp: QcInspection, kind: int, accept_stock: bool | None) -> None:
    if kind == QcKind.KCS:
        ok = insp.accessories_ok and insp.appearance_ok and insp.documents_match and Decimal(insp.qty_failed) == 0
        insp.accept_stock = bool(Decimal(insp.qty_passed) > 0) if accept_stock is None else bool(accept_stock)
    else:
        ok = Decimal(insp.sample_failed) == 0 and all(c.get("passed", True) for c in (insp.criteria or []))
        insp.accept_stock = False
    insp.conclusion = int(QcConclusion.PASS if ok else QcConclusion.FAIL)


def add_inspection(db: Session, req: QcRequest, data, user) -> QcInspection:
    from app.core.utils import generate_code

    if req.status == QcStatus.DONE and not req.multi_inspection:
        raise HTTPException(400, "Yêu cầu đã hoàn thành; bật kiểm nhiều lần nếu cần thêm phiếu")
    if inspections_of(db, req.id) and not req.multi_inspection:
        raise HTTPException(400, "Yêu cầu này chỉ một phiếu kiểm; bật kiểm nhiều lần để tách phiếu theo lô")
    insp = QcInspection(request_id=req.id, inspected_at=data.inspected_at, inspector_user_id=user.id,
                        status=int(QcStatus.IN_PROGRESS), created_by=user.id, updated_by=user.id)
    _apply(insp, data, req.kind)
    insp.code = generate_code(db, QcInspection, f"PKT{date.today():%y%m}")
    db.add(insp)
    db.flush()
    if data.complete:
        complete_inspection(db, req, insp, data.accept_stock, user)
    _refresh(db, req)
    return insp


def update_inspection(db: Session, req: QcRequest, insp: QcInspection, data, user) -> None:
    if insp.status == QcStatus.DONE:
        raise HTTPException(400, "Phiếu kiểm đã hoàn thành, không sửa được")
    _apply(insp, data, req.kind)
    insp.updated_by = user.id
    if data.complete:
        complete_inspection(db, req, insp, data.accept_stock, user)
    _refresh(db, req)


def complete_inspection(db: Session, req: QcRequest, insp: QcInspection, accept_stock: bool | None, user) -> None:
    from app.modules.outsource_order.model import OutsourceReceipt

    if req.kind == QcKind.KCS:
        receipt = db.get(OutsourceReceipt, req.receipt_id)
        if receipt is not None and receipt.stocked_at:
            raise HTTPException(400, "Lần báo này đã nhập kho, không chốt thêm phiếu KCS")
    _conclude(insp, req.kind, accept_stock)
    insp.status, insp.completed_at, insp.updated_by = int(QcStatus.DONE), datetime.now(), user.id
    record_decision(db, user.id, ENTITY, req.id, DecisionAction.CONFIRM, doc_code=req.code, evidence=[
        ("Phiếu", insp.code), ("Loại", label_of("qc_kind", req.kind)),
        ("Kết luận", label_of("qc_conclusion", insp.conclusion)),
        *([("SL đạt", f"{Decimal(insp.qty_passed).normalize():f}"), ("SL không đạt", f"{Decimal(insp.qty_failed).normalize():f}"),
           ("Đồng ý nhập kho", "Có" if insp.accept_stock else "Không")] if req.kind == QcKind.KCS else
          [("Mẫu lỗi", f"{Decimal(insp.sample_failed).normalize():f} / {Decimal(insp.sample_qty).normalize():f}")])])
    db.flush()


def _refresh(db: Session, req: QcRequest) -> None:
    """Trạng thái yêu cầu tự chuyển theo phiếu; số đạt / không đạt của lần báo cộng từ các phiếu KCS đã xong."""
    from app.modules.outsource_order.model import OutsourceReceipt

    rows = inspections_of(db, req.id)
    if not rows:
        req.status = int(QcStatus.NOT_STARTED)
    elif any(r.status != QcStatus.DONE for r in rows):
        req.status = int(QcStatus.IN_PROGRESS)
    else:
        req.status = int(QcStatus.DONE)
    receipt = db.get(OutsourceReceipt, req.receipt_id)
    if receipt is not None and req.kind == QcKind.KCS:
        kcs = (db.query(QcInspection).join(QcRequest, QcRequest.id == QcInspection.request_id)
               .filter(QcRequest.receipt_id == receipt.id, QcRequest.kind == int(QcKind.KCS),
                       QcRequest.is_deleted.is_(False), QcInspection.status == int(QcStatus.DONE)).all())
        receipt.qty_passed = sum((Decimal(r.qty_passed) for r in kcs if r.accept_stock), Decimal(0))
        receipt.qty_failed = sum((Decimal(r.qty_failed) for r in kcs), Decimal(0))
        receipt.qc_status = req.status
        last = kcs[-1] if kcs else None
        if last is not None:
            receipt.lot_no = last.lot_no or receipt.lot_no
            receipt.mfg_date = last.mfg_date or receipt.mfg_date
            receipt.expiry_date = last.expiry_date or receipt.expiry_date
    db.flush()


def stock_in(db: Session, receipt_id: int, warehouse_code: str, user) -> dict:
    """Nhập kho thành phẩm của một lần NCC báo có hàng."""
    from app.modules.catalog.model import Warehouse
    from app.modules.finished_stock.lots import create_from_receipt
    from app.modules.outsource_order import service as oo_service
    from app.modules.outsource_order.stock_posting import post_moves
    from app.modules.production_order.service import profile_of

    receipt = _receipt(db, receipt_id)
    order = _order(db, receipt.order_id)
    if receipt.stocked_at:
        raise HTTPException(400, f"Lần báo {receipt.code} đã nhập kho")
    wh = (warehouse_code or "").strip()
    if not db.query(Warehouse.id).filter(Warehouse.code == wh).first():
        raise HTTPException(422, f"Kho {wh} không có trong danh mục kho")
    prof = profile_of(db, order.supplier_id)
    gate = prof.qc_before_stock if prof is not None else True
    if gate:
        has_kcs = (db.query(QcInspection.id).join(QcRequest, QcRequest.id == QcInspection.request_id)
                   .filter(QcRequest.receipt_id == receipt.id, QcRequest.kind == int(QcKind.KCS),
                           QcRequest.is_deleted.is_(False), QcInspection.status == int(QcStatus.DONE)).first())
        if not has_kcs:
            raise HTTPException(409, "NCC này phải KCS trước khi nhập kho: chưa có phiếu KCS hoàn thành cho lần báo này")
        passed, failed = Decimal(receipt.qty_passed), Decimal(receipt.qty_failed)
    else:
        passed, failed = Decimal(receipt.qty), Decimal(0)
    if passed + failed <= 0:
        raise HTTPException(400, "Không có số lượng nào được đồng ý nhập kho")
    lot = f" · lô {receipt.lot_no}" if receipt.lot_no else ""
    hsd = f" · HSD {receipt.expiry_date:%d/%m/%Y}" if receipt.expiry_date else ""
    common = {"warehouse_code": wh, "product_code": order.product_code, "product_name": order.product_name,
              "unit": order.unit}
    note = f"{order.code} · {receipt.code}{lot}{hsd}"
    #  Mỗi lần nhập kho thành phẩm là một lô (14/12/2026): tồn kho theo lô đọc từ dòng sổ mang `lot_id` này.
    lot_id = create_from_receipt(db, receipt, order, passed, user.id).id
    if passed > 0:
        post_moves(db, company_id=order.company_id, moves=[{**common, "qty": passed, "bucket": StockBucket.ACTUAL, "lot_id": lot_id}],
                   txn_code="NHAP_THANH_PHAM", ref_type="outsource_receipt", ref_id=receipt.id, note=note, user_id=user.id)
    if failed > 0:
        post_moves(db, company_id=order.company_id, moves=[{**common, "qty": failed, "bucket": StockBucket.DEFECT, "lot_id": lot_id}],
                   txn_code="NHAP_LOI", ref_type="outsource_receipt", ref_id=receipt.id, note=note + " · KCS không đạt",
                   user_id=user.id)
    receipt.qty_stocked, receipt.stock_warehouse_code, receipt.stocked_at = passed, wh, datetime.now()
    if not gate:
        receipt.qty_passed = passed
    receipt.updated_by = user.id
    record_decision(db, user.id, "outsource_order", order.id, DecisionAction.POST, doc_code=order.code, evidence=[
        ("Nhập kho thành phẩm", receipt.code), ("Kho", wh), ("SL đạt nhập kho", f"{passed.normalize():f}"),
        ("SL lỗi vào tồn lỗi", f"{failed.normalize():f}"), ("Cổng KCS", "Bật" if gate else "Tắt")])
    db.flush()
    oo_service.after_stock_in(db, order)
    return {"receipt_id": receipt.id, "qty_stocked": float(passed), "qty_defect": float(failed), "order_status": order.status}


def serialize(db: Session, reqs: list[QcRequest], with_detail: bool = False) -> list[dict]:
    from app.core.audit import resolve_actor

    out = []
    for r in reqs:
        row = {c.name: getattr(r, c.name) for c in QcRequest.__table__.columns}
        row["qty_requested"] = float(r.qty_requested or 0)
        row.update(kind_label=label_of("qc_kind", r.kind), status_label=label_of("qc_status", r.status),
                   priority_label=label_of("priority", r.priority),
                   assignee_name=resolve_actor(db, r.assignee_user_id) if r.assignee_user_id else "")
        order = None
        try:
            order = _order(db, r.outsource_order_id)
        except HTTPException:
            pass
        row["outsource_order_code"] = order.code if order else ""
        rec = None
        if r.receipt_id:
            from app.modules.outsource_order.model import OutsourceReceipt

            rec = db.get(OutsourceReceipt, r.receipt_id)
        row["receipt_code"] = rec.code if rec else ""
        row["receipt_stocked"] = bool(rec and rec.stocked_at)
        if with_detail:
            row["inspections"] = [{**{c.name: getattr(i, c.name) for c in QcInspection.__table__.columns},
                                   **{k: float(getattr(i, k) or 0) for k in ("qty_received", "qty_passed", "qty_failed",
                                                                            "sample_qty", "sample_failed")},
                                   "status_label": label_of("qc_status", i.status),
                                   "conclusion_label": label_of("qc_conclusion", i.conclusion) if i.conclusion else "",
                                   "inspector_name": resolve_actor(db, i.inspector_user_id) if i.inspector_user_id else ""}
                                  for i in inspections_of(db, r.id)]
        out.append(row)
    return out
